from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QLineEdit, QPushButton, QStackedWidget, QFormLayout
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont
import hashlib

from core.crypto import Crypto
from core.database import Database
from core.session import SessionManager
from ui.components import PasswordLineEdit, show_warning, show_error, show_info


class LoginWindow(QMainWindow):
    """登录/注册窗口"""
    
    login_success = pyqtSignal()
    
    def __init__(self):
        super().__init__()
        self._db = Database()
        self._crypto = Crypto()
        self._session = SessionManager()
        self._init_ui()
    
    def _init_ui(self):
        self.setWindowTitle('Secure Vault - 密码管理器')
        self.setMinimumSize(450, 500)
        
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(50, 50, 50, 50)
        main_layout.setSpacing(20)
        
        # 标题
        title_label = QLabel('Secure Vault')
        title_label.setFont(QFont('Arial', 28, QFont.Weight.Bold))
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(title_label)
        
        subtitle_label = QLabel('安全的密码管理器')
        subtitle_label.setFont(QFont('Arial', 12))
        subtitle_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        subtitle_label.setStyleSheet('color: #666;')
        main_layout.addWidget(subtitle_label)
        
        main_layout.addSpacing(30)
        
        # 页面切换
        self._stacked_widget = QStackedWidget()
        main_layout.addWidget(self._stacked_widget)
        
        # 登录页面
        self._login_page = self._create_login_page()
        self._stacked_widget.addWidget(self._login_page)
        
        # 注册页面
        self._register_page = self._create_register_page()
        self._stacked_widget.addWidget(self._register_page)
    
    def _create_login_page(self) -> QWidget:
        """创建登录页面"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setSpacing(15)
        
        # 表单
        form_layout = QFormLayout()
        form_layout.setSpacing(15)
        
        self._login_username = QLineEdit()
        self._login_username.setPlaceholderText('请输入用户名')
        self._login_username.setFont(QFont('Arial', 11))
        form_layout.addRow('用户名:', self._login_username)
        
        self._login_password = PasswordLineEdit()
        self._login_password.line_edit.setPlaceholderText('请输入密码')
        self._login_password.line_edit.setFont(QFont('Arial', 11))
        form_layout.addRow('密码:', self._login_password)
        
        layout.addLayout(form_layout)
        
        layout.addSpacing(20)
        
        # 登录按钮
        login_button = QPushButton('登录')
        login_button.setFont(QFont('Arial', 12, QFont.Weight.Bold))
        login_button.setStyleSheet('''
            QPushButton {
                background-color: #007bff;
                color: white;
                padding: 12px;
                border-radius: 8px;
            }
            QPushButton:hover {
                background-color: #0056b3;
            }
        ''')
        login_button.clicked.connect(self._on_login)
        layout.addWidget(login_button)
        
        layout.addSpacing(10)
        
        # 切换到注册
        switch_layout = QHBoxLayout()
        switch_layout.addStretch()
        switch_label = QLabel('还没有账号？')
        switch_label.setStyleSheet('color: #666;')
        switch_layout.addWidget(switch_label)
        
        switch_button = QPushButton('立即注册')
        switch_button.setStyleSheet('''
            QPushButton {
                color: #007bff;
                border: none;
                font-weight: bold;
            }
            QPushButton:hover {
                text-decoration: underline;
            }
        ''')
        switch_button.clicked.connect(lambda: self._stacked_widget.setCurrentIndex(1))
        switch_layout.addWidget(switch_button)
        switch_layout.addStretch()
        layout.addLayout(switch_layout)
        
        return widget
    
    def _create_register_page(self) -> QWidget:
        """创建注册页面"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setSpacing(15)
        
        # 表单
        form_layout = QFormLayout()
        form_layout.setSpacing(15)
        
        self._reg_username = QLineEdit()
        self._reg_username.setPlaceholderText('请输入用户名')
        self._reg_username.setFont(QFont('Arial', 11))
        form_layout.addRow('用户名:', self._reg_username)
        
        self._reg_password = PasswordLineEdit()
        self._reg_password.line_edit.setPlaceholderText('请输入密码')
        self._reg_password.line_edit.setFont(QFont('Arial', 11))
        form_layout.addRow('密码:', self._reg_password)
        
        self._reg_password_confirm = PasswordLineEdit()
        self._reg_password_confirm.line_edit.setPlaceholderText('请再次输入密码')
        self._reg_password_confirm.line_edit.setFont(QFont('Arial', 11))
        form_layout.addRow('确认密码:', self._reg_password_confirm)
        
        layout.addLayout(form_layout)
        
        layout.addSpacing(20)
        
        # 注册按钮
        register_button = QPushButton('注册')
        register_button.setFont(QFont('Arial', 12, QFont.Weight.Bold))
        register_button.setStyleSheet('''
            QPushButton {
                background-color: #28a745;
                color: white;
                padding: 12px;
                border-radius: 8px;
            }
            QPushButton:hover {
                background-color: #218838;
            }
        ''')
        register_button.clicked.connect(self._on_register)
        layout.addWidget(register_button)
        
        layout.addSpacing(10)
        
        # 切换到登录
        switch_layout = QHBoxLayout()
        switch_layout.addStretch()
        switch_label = QLabel('已有账号？')
        switch_label.setStyleSheet('color: #666;')
        switch_layout.addWidget(switch_label)
        
        switch_button = QPushButton('立即登录')
        switch_button.setStyleSheet('''
            QPushButton {
                color: #007bff;
                border: none;
                font-weight: bold;
            }
            QPushButton:hover {
                text-decoration: underline;
            }
        ''')
        switch_button.clicked.connect(lambda: self._stacked_widget.setCurrentIndex(0))
        switch_layout.addWidget(switch_button)
        switch_layout.addStretch()
        layout.addLayout(switch_layout)
        
        return widget
    
    def _on_login(self):
        """处理登录"""
        username = self._login_username.text().strip()
        password = self._login_password.text()
        
        if not username or not password:
            show_warning(self, '提示', '请输入用户名和密码')
            return
        
        # 查找用户
        user = self._db.get_user_by_username(username)
        if not user:
            show_error(self, '错误', '用户名或密码错误')
            return
        
        # 验证密码
        salt = user['salt']
        master_key = self._crypto.derive_key(password, salt)
        password_hash = hashlib.sha256(master_key).digest()
        
        if password_hash != user['password_hash']:
            show_error(self, '错误', '用户名或密码错误')
            return
        
        # 获取 ECC 公钥
        ecc_public_key = None
        if user['ecc_public_key_x'] is not None and user['ecc_public_key_y'] is not None:
            ecc_public_key = (user['ecc_public_key_x'], user['ecc_public_key_y'])
        
        # 登录成功
        self._session.login(
            user_id=user['id'],
            username=username,
            master_key=master_key,
            ecc_private_key=None,  # 私钥不在数据库中，实际应用中应安全存储
            ecc_public_key=ecc_public_key
        )
        
        show_info(self, '成功', '登录成功！')
        self.login_success.emit()
    
    def _on_register(self):
        """处理注册"""
        try:
            username = self._reg_username.text().strip()
            password = self._reg_password.text()
            password_confirm = self._reg_password_confirm.text()
            
            if not username or not password:
                show_warning(self, '提示', '请输入用户名和密码')
                return
            
            if password != password_confirm:
                show_warning(self, '提示', '两次输入的密码不一致')
                return
            
            if len(password) < 6:
                show_warning(self, '提示', '密码长度至少为 6 位')
                return
            
            if self._db.user_exists(username):
                show_warning(self, '提示', '用户名已存在')
                return
            
            # 生成盐和密钥
            salt = self._crypto.generate_salt()
            master_key = self._crypto.derive_key(password, salt)
            password_hash = hashlib.sha256(master_key).digest()
            
            # 生成 ECC 密钥对
            ecc_private_key, ecc_public_key = self._crypto.generate_key_pair()
            
            # 创建用户
            self._db.create_user(
                username=username,
                salt=salt,
                password_hash=password_hash,
                ecc_public_key=ecc_public_key
            )
            
            # 先显示成功信息
            show_info(self, '成功', '注册成功！请登录')
            
            # 清空表单并切换到登录页面 - 分步操作防止崩溃
            self._reg_username.clear()
            self._reg_password.setText('')  # 使用setText代替clear
            self._reg_password_confirm.setText('')  # 使用setText代替clear
            self._login_username.setText(username)
            self._stacked_widget.setCurrentIndex(0)
            
        except Exception as e:
            import traceback
            print(f"注册时出错: {e}")
            traceback.print_exc()
            show_error(self, '错误', f'注册失败: {str(e)}')
    
    def closeEvent(self, event):
        """关闭事件"""
        self._db.close()
        super().closeEvent(event)
