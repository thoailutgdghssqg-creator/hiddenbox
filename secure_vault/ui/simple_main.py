from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QListWidget, 
    QLabel, QLineEdit, QPushButton, QSplitter, 
    QMessageBox, QInputDialog, QTextEdit, QDialog
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont

from core.crypto import Crypto
from core.simple_storage import SimpleStorage
from core.session import SessionManager
from ui.components import PasswordLineEdit, show_confirm, show_info, show_warning, show_error


class SimpleMainWindow(QWidget):
    """简化的主窗口 - 单用户模式"""
    
    logout_signal = pyqtSignal()
    
    def __init__(self):
        super().__init__()
        self._crypto = Crypto()
        self._storage = SimpleStorage()
        self._session = SessionManager()
        self._init_ui()
        self._load_credentials()
    
    def _init_ui(self):
        self.setWindowTitle('HiddenBox - 密码管理器')
        self.setMinimumSize(900, 650)
        
        layout = QVBoxLayout(self)
        
        # 顶部栏
        top_layout = QHBoxLayout()
        
        title = QLabel('📦 HiddenBox - 密码管理器 (密码已加密保存)')
        title.setFont(QFont('Arial', 16, QFont.Weight.Bold))
        top_layout.addWidget(title)
        
        top_layout.addStretch()
        
        view_encrypted_btn = QPushButton('🔍 查看加密数据')
        view_encrypted_btn.clicked.connect(self._on_view_encrypted_data)
        top_layout.addWidget(view_encrypted_btn)
        
        logout_btn = QPushButton('退出登录')
        logout_btn.clicked.connect(self._on_logout)
        top_layout.addWidget(logout_btn)
        
        layout.addLayout(top_layout)
        
        # 分隔器
        splitter = QSplitter(Qt.Orientation.Horizontal)
        
        # 左侧 - 密码列表
        left_widget = QWidget()
        left_layout = QVBoxLayout(left_widget)
        
        list_title = QLabel('已保存的密码')
        list_title.setFont(QFont('Arial', 12))
        left_layout.addWidget(list_title)
        
        self._list_widget = QListWidget()
        self._list_widget.itemSelectionChanged.connect(self._on_selection_changed)
        left_layout.addWidget(self._list_widget)
        
        add_btn = QPushButton('+ 添加密码')
        add_btn.clicked.connect(self._on_add_credential)
        left_layout.addWidget(add_btn)
        
        splitter.addWidget(left_widget)
        
        # 右侧 - 详情面板
        right_widget = QWidget()
        right_layout = QVBoxLayout(right_widget)
        
        detail_title = QLabel('密码详情')
        detail_title.setFont(QFont('Arial', 12))
        right_layout.addWidget(detail_title)
        
        # 标题
        title_layout = QHBoxLayout()
        title_layout.addWidget(QLabel('标题:'))
        self._title_label = QLabel('-')
        self._title_label.setFont(QFont('Arial', 10, QFont.Weight.Bold))
        title_layout.addWidget(self._title_label)
        right_layout.addLayout(title_layout)
        
        # 账号
        account_layout = QHBoxLayout()
        account_layout.addWidget(QLabel('账号:'))
        self._account_label = QLabel('-')
        account_layout.addWidget(self._account_label)
        right_layout.addLayout(account_layout)
        
        # 密码
        password_layout = QHBoxLayout()
        password_layout.addWidget(QLabel('密码:'))
        self._password_widget = PasswordLineEdit()
        self._password_widget.line_edit.setReadOnly(True)
        self._password_widget.line_edit.setPlaceholderText('选择密码项查看')
        password_layout.addWidget(self._password_widget)
        right_layout.addLayout(password_layout)
        
        right_layout.addStretch()
        
        # 操作按钮
        btn_layout = QHBoxLayout()
        
        self._delete_btn = QPushButton('删除')
        self._delete_btn.clicked.connect(self._on_delete_credential)
        self._delete_btn.setEnabled(False)
        btn_layout.addWidget(self._delete_btn)
        
        btn_layout.addStretch()
        
        right_layout.addLayout(btn_layout)
        
        splitter.addWidget(right_widget)
        splitter.setStretchFactor(0, 1)
        splitter.setStretchFactor(1, 1)
        
        layout.addWidget(splitter)
    
    def _load_credentials(self):
        """加载密码列表"""
        self._list_widget.clear()
        self._credentials = self._storage.get_credentials()
        
        for cred in self._credentials:
            self._list_widget.addItem(cred.get('title', '未命名'))
        
        self._clear_detail()
    
    def _on_selection_changed(self):
        """选择项改变时"""
        selected_items = self._list_widget.selectedItems()
        if not selected_items:
            self._clear_detail()
            self._delete_btn.setEnabled(False)
            return
        
        index = self._list_widget.row(selected_items[0])
        if 0 <= index < len(self._credentials):
            self._show_credential(self._credentials[index])
            self._delete_btn.setEnabled(True)
    
    def _show_credential(self, credential: dict):
        """显示密码详情"""
        self._title_label.setText(credential.get('title', '-'))
        self._account_label.setText(credential.get('account', '-'))
        
        # 解密密码
        try:
            master_key = self._session.get_master_key()
            if master_key:
                ciphertext = credential.get('ciphertext', '')
                iv = credential.get('iv', '')
                tag = credential.get('tag', '')
                
                if ciphertext and iv and tag:
                    decrypted = self._crypto.decrypt_data(ciphertext, iv, tag, master_key)
                    self._password_widget.setText(decrypted)
                else:
                    # 向后兼容，直接显示
                    self._password_widget.setText(credential.get('password', ''))
            else:
                self._password_widget.setText('')
        except Exception:
            self._password_widget.setText('解密失败')
    
    def _clear_detail(self):
        """清空详情面板"""
        self._title_label.setText('-')
        self._account_label.setText('-')
        self._password_widget.setText('')
    
    def _on_add_credential(self):
        """添加密码"""
        # 创建简单的对话框
        dialog = QWidget()
        dialog.setWindowTitle('添加密码')
        dialog.setFixedSize(400, 300)
        
        layout = QVBoxLayout(dialog)
        
        # 标题
        layout.addWidget(QLabel('标题:'))
        title_input = QLineEdit()
        layout.addWidget(title_input)
        
        # 账号
        layout.addWidget(QLabel('账号:'))
        account_input = QLineEdit()
        layout.addWidget(account_input)
        
        # 密码
        layout.addWidget(QLabel('密码:'))
        password_input = PasswordLineEdit()
        layout.addWidget(password_input)
        
        # 按钮
        btn_layout = QHBoxLayout()
        ok_btn = QPushButton('确定')
        cancel_btn = QPushButton('取消')
        btn_layout.addStretch()
        btn_layout.addWidget(ok_btn)
        btn_layout.addWidget(cancel_btn)
        layout.addLayout(btn_layout)
        
        # 显示对话框
        dialog.setWindowModality(Qt.WindowModality.ApplicationModal)
        dialog.show()
        
        def on_ok():
            title = title_input.text().strip()
            account = account_input.text().strip()
            password = password_input.text()
            
            if not title or not password:
                show_warning(self, '提示', '请填写标题和密码')
                return
            
            try:
                # 加密密码
                master_key = self._session.get_master_key()
                if master_key:
                    ciphertext, iv, tag = self._crypto.encrypt_data(password, master_key)
                else:
                    ciphertext, iv, tag = '', '', ''
                
                self._storage.add_credential(title, account, password, ciphertext, iv, tag)
                self._load_credentials()
                dialog.close()
                show_info(self, '成功', '密码已保存！')
            except Exception as e:
                show_error(self, '错误', f'保存失败: {str(e)}')
        
        ok_btn.clicked.connect(on_ok)
        cancel_btn.clicked.connect(dialog.close)
        
        # 保存对话框引用避免被垃圾回收
        self._add_dialog = dialog
    
    def _on_delete_credential(self):
        """删除密码"""
        selected_items = self._list_widget.selectedItems()
        if not selected_items:
            return
        
        index = self._list_widget.row(selected_items[0])
        if 0 <= index < len(self._credentials):
            cred = self._credentials[index]
            
            if not show_confirm(self, '确认', f'确定要删除密码 "{cred.get("title", "")}" 吗？'):
                return
            
            try:
                self._storage.delete_credential(cred['id'])
                self._load_credentials()
                show_info(self, '成功', '密码已删除！')
            except Exception as e:
                show_error(self, '错误', f'删除失败: {str(e)}')
    
    def _on_view_encrypted_data(self):
        """查看加密数据"""
        dialog = QDialog(self)
        dialog.setWindowTitle('HiddenBox - 🔐 加密数据查看')
        dialog.setMinimumSize(700, 500)
        
        layout = QVBoxLayout(dialog)
        
        info_label = QLabel('下面是实际存储在 JSON 文件中的加密数据：')
        info_label.setFont(QFont('Arial', 11))
        layout.addWidget(info_label)
        
        text_edit = QTextEdit()
        text_edit.setReadOnly(True)
        text_edit.setFont(QFont('Courier New', 9))
        
        # 读取并显示数据
        import json
        data_file = self._storage._data_file
        if data_file.exists():
            with open(data_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                display_text = f"{'='*60}\n"
                display_text += f"  📁 数据文件: {data_file}\n"
                display_text += f"{'='*60}\n\n"
                display_text += f"🔑 安全信息:\n"
                display_text += f"  • Salt: {data.get('salt', 'N/A')[:50]}...\n"
                display_text += f"  • 密码哈希: {data.get('password_hash', 'N/A')[:50]}...\n\n"
                display_text += f"📋 保存的密码 ({len(data.get('credentials', []))} 条):\n"
                display_text += f"{'-'*60}\n"
                
                for i, cred in enumerate(data.get('credentials', []), 1):
                    display_text += f"\n🔒 密码 #{i}: {cred.get('title', '未命名')}\n"
                    display_text += f"   ├─ 账号: {cred.get('account', '-')}\n"
                    display_text += f"   ├─ 密码(加密): {cred.get('ciphertext', 'N/A')[:60]}...\n"
                    display_text += f"   ├─ IV: {cred.get('iv', 'N/A')[:40]}...\n"
                    display_text += f"   └─ Tag: {cred.get('tag', 'N/A')[:40]}...\n"
                
                display_text += f"\n{'='*60}\n"
                display_text += f"  ⚠️  注意: 只有拥有正确的主密码才能解密这些数据\n"
                display_text += f"{'='*60}"
                
                text_edit.setText(display_text)
        else:
            text_edit.setText('暂无数据')
        
        layout.addWidget(text_edit)
        
        close_btn = QPushButton('关闭')
        close_btn.clicked.connect(dialog.accept)
        layout.addWidget(close_btn)
        
        dialog.exec()
    
    def _on_logout(self):
        """退出登录"""
        if not show_confirm(self, '确认', '确定要退出登录吗？'):
            return
        
        self._session.clear()
        self.logout_signal.emit()
