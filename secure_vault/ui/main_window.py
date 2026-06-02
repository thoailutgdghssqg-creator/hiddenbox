from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QListWidget, QListWidgetItem, QSplitter,
    QLineEdit, QTextEdit, QMessageBox, QInputDialog, QFormLayout
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont

from core.crypto import Crypto
from core.database import Database
from core.session import SessionManager
from ui.components import (
    PasswordLineEdit, ConfirmDialog, ECCSignDialog,
    show_warning, show_error, show_info
)


class MainWindow(QMainWindow):
    """主工作区窗口"""
    
    logout_signal = pyqtSignal()
    
    def __init__(self):
        super().__init__()
        self._db = Database()
        self._crypto = Crypto()
        self._session = SessionManager()
        self._current_credential_id = None
        self._init_ui()
        self._load_credentials()
        
        # 设置超时回调
        self._session.set_timeout_callback(self._on_session_timeout)
    
    def _init_ui(self):
        self.setWindowTitle('Secure Vault - 密码管理器')
        self.setMinimumSize(900, 600)
        
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(15)
        
        # 顶部栏
        top_bar = self._create_top_bar()
        main_layout.addWidget(top_bar)
        
        # 分割器
        splitter = QSplitter(Qt.Orientation.Horizontal)
        
        # 左侧列表
        left_widget = self._create_left_panel()
        splitter.addWidget(left_widget)
        
        # 右侧详情
        right_widget = self._create_right_panel()
        splitter.addWidget(right_widget)
        
        splitter.setStretchFactor(0, 1)
        splitter.setStretchFactor(1, 2)
        
        main_layout.addWidget(splitter)
    
    def _create_top_bar(self) -> QWidget:
        """创建顶部栏"""
        widget = QWidget()
        layout = QHBoxLayout(widget)
        layout.setContentsMargins(0, 0, 0, 0)
        
        username = self._session.get_username()
        welcome_label = QLabel(f'欢迎, {username}!')
        welcome_label.setFont(QFont('Arial', 14, QFont.Weight.Bold))
        layout.addWidget(welcome_label)
        
        layout.addStretch()
        
        add_button = QPushButton('➕ 添加密码')
        add_button.clicked.connect(self._on_add_credential)
        layout.addWidget(add_button)
        
        lock_button = QPushButton('🔒 锁定')
        lock_button.clicked.connect(self._on_lock)
        layout.addWidget(lock_button)
        
        logout_button = QPushButton('退出登录')
        logout_button.clicked.connect(self._on_logout)
        layout.addWidget(logout_button)
        
        return widget
    
    def _create_left_panel(self) -> QWidget:
        """创建左侧列表面板"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(0, 0, 0, 0)
        
        title_label = QLabel('已保存的密码')
        title_label.setFont(QFont('Arial', 12, QFont.Weight.Bold))
        layout.addWidget(title_label)
        
        self._credential_list = QListWidget()
        self._credential_list.itemClicked.connect(self._on_credential_selected)
        layout.addWidget(self._credential_list)
        
        return widget
    
    def _create_right_panel(self) -> QWidget:
        """创建右侧详情面板"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(0, 0, 0, 0)
        
        title_label = QLabel('密码详情')
        title_label.setFont(QFont('Arial', 12, QFont.Weight.Bold))
        layout.addWidget(title_label)
        
        # 详情表单
        form_layout = QFormLayout()
        form_layout.setSpacing(15)
        
        self._title_edit = QLineEdit()
        self._title_edit.setPlaceholderText('标题')
        form_layout.addRow('标题:', self._title_edit)
        
        self._account_edit = QLineEdit()
        self._account_edit.setPlaceholderText('账号/邮箱')
        form_layout.addRow('账号:', self._account_edit)
        
        self._password_edit = PasswordLineEdit()
        self._password_edit.line_edit.setPlaceholderText('密码')
        form_layout.addRow('密码:', self._password_edit)
        
        self._notes_edit = QTextEdit()
        self._notes_edit.setPlaceholderText('备注信息（可选）')
        self._notes_edit.setMaximumHeight(150)
        form_layout.addRow('备注:', self._notes_edit)
        
        layout.addLayout(form_layout)
        
        layout.addStretch()
        
        # 按钮栏
        button_layout = QHBoxLayout()
        button_layout.addStretch()
        
        self._save_button = QPushButton('💾 保存')
        self._save_button.clicked.connect(self._on_save_credential)
        self._save_button.setEnabled(False)
        button_layout.addWidget(self._save_button)
        
        self._delete_button = QPushButton('🗑 删除')
        self._delete_button.clicked.connect(self._on_delete_credential)
        self._delete_button.setEnabled(False)
        button_layout.addWidget(self._delete_button)
        
        layout.addLayout(button_layout)
        
        return widget
    
    def _load_credentials(self):
        """加载密码列表"""
        self._credential_list.clear()
        user_id = self._session.get_user_id()
        master_key = self._session.get_master_key()
        
        if not user_id or not master_key:
            return
        
        credentials = self._db.get_credentials_by_user_id(user_id)
        
        for cred in credentials:
            try:
                # 解密标题
                title = self._crypto.decrypt_data(
                    cred['title_cipher'],
                    cred['title_iv'],
                    cred['title_tag'],
                    master_key
                )
                
                item = QListWidgetItem(title)
                item.setData(Qt.ItemDataRole.UserRole, cred['id'])
                self._credential_list.addItem(item)
            except Exception:
                # 解密失败，跳过
                item = QListWidgetItem('[解密失败]')
                item.setData(Qt.ItemDataRole.UserRole, cred['id'])
                self._credential_list.addItem(item)
    
    def _on_credential_selected(self, item: QListWidgetItem):
        """选中密码项"""
        cred_id = item.data(Qt.ItemDataRole.UserRole)
        self._current_credential_id = cred_id
        
        user_id = self._session.get_user_id()
        master_key = self._session.get_master_key()
        
        if not user_id or not master_key:
            return
        
        # 获取详情
        cred = self._db.get_credential_by_id(cred_id, user_id)
        if not cred:
            return
        
        try:
            # 解密
            title = self._crypto.decrypt_data(
                cred['title_cipher'], cred['title_iv'], cred['title_tag'], master_key
            )
            account = self._crypto.decrypt_data(
                cred['account_cipher'], cred['account_iv'], cred['account_tag'], master_key
            )
            password = self._crypto.decrypt_data(
                cred['password_cipher'], cred['password_iv'], cred['password_tag'], master_key
            )
            notes = ''
            if cred['notes_cipher']:
                notes = self._crypto.decrypt_data(
                    cred['notes_cipher'], cred['notes_iv'], cred['notes_tag'], master_key
                )
            
            self._title_edit.setText(title)
            self._account_edit.setText(account)
            self._password_edit.setText(password)
            self._notes_edit.setText(notes)
            
            self._save_button.setEnabled(True)
            self._delete_button.setEnabled(True)
        except Exception as e:
            show_error(self, '错误', f'解密失败: {str(e)}')
    
    def _on_add_credential(self):
        """添加新密码"""
        self._current_credential_id = None
        self._title_edit.clear()
        self._account_edit.clear()
        self._password_edit.clear()
        self._notes_edit.clear()
        self._save_button.setEnabled(True)
        self._delete_button.setEnabled(False)
        self._credential_list.clearSelection()
    
    def _on_save_credential(self):
        """保存密码"""
        title = self._title_edit.text().strip()
        account = self._account_edit.text().strip()
        password = self._password_edit.text()
        notes = self._notes_edit.toPlainText().strip()
        
        if not title or not account or not password:
            show_warning(self, '提示', '请填写标题、账号和密码')
            return
        
        user_id = self._session.get_user_id()
        master_key = self._session.get_master_key()
        
        if not user_id or not master_key:
            return
        
        try:
            # 加密
            title_enc = self._crypto.encrypt_data(title, master_key)
            account_enc = self._crypto.encrypt_data(account, master_key)
            password_enc = self._crypto.encrypt_data(password, master_key)
            notes_enc = None
            if notes:
                notes_enc = self._crypto.encrypt_data(notes, master_key)
            
            if self._current_credential_id:
                # 更新
                self._db.update_credential(
                    self._current_credential_id,
                    user_id,
                    title=title_enc,
                    account=account_enc,
                    password=password_enc,
                    notes=notes_enc
                )
                show_info(self, '成功', '密码已更新')
            else:
                # 新建
                self._db.create_credential(
                    user_id,
                    title=title_enc,
                    account=account_enc,
                    password=password_enc,
                    notes=notes_enc
                )
                show_info(self, '成功', '密码已保存')
            
            self._load_credentials()
        except Exception as e:
            show_error(self, '错误', f'保存失败: {str(e)}')
    
    def _on_delete_credential(self):
        """删除密码"""
        if not self._current_credential_id:
            return
        
        # 确认对话框
        dialog = ConfirmDialog(
            '确认删除',
            '确定要删除这条密码记录吗？此操作不可恢复。',
            self
        )
        
        def on_confirmed():
            user_id = self._session.get_user_id()
            if user_id:
                self._db.delete_credential(self._current_credential_id, user_id)
                show_info(self, '成功', '密码已删除')
                self._on_add_credential()  # 清空表单
                self._load_credentials()
        
        dialog.confirmed.connect(on_confirmed)
        dialog.exec()
    
    def _on_lock(self):
        """锁定应用"""
        self._session.logout()
        self.logout_signal.emit()
    
    def _on_logout(self):
        """退出登录"""
        dialog = ConfirmDialog('确认退出', '确定要退出登录吗？', self)
        dialog.confirmed.connect(self._on_lock)
        dialog.exec()
    
    def _on_session_timeout(self):
        """会话超时"""
        show_warning(self, '会话超时', '长时间未操作，会话已锁定，请重新登录')
        self.logout_signal.emit()
    
    def closeEvent(self, event):
        """关闭事件"""
        self._db.close()
        self._session.logout()
        super().closeEvent(event)
