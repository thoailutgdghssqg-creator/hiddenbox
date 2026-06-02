import hashlib
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, 
    QPushButton, QStackedWidget, QMessageBox
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont

from core.crypto import Crypto
from core.simple_storage import SimpleStorage
from core.session import SessionManager
from ui.components import PasswordLineEdit, show_info, show_warning, show_error


class SimpleLoginWindow(QWidget):
    """简化的登录窗口 - 单用户模式"""
    
    login_success = pyqtSignal()
    
    def __init__(self):
        super().__init__()
        self._crypto = Crypto()
        self._storage = SimpleStorage()
        self._session = SessionManager()
        self._init_ui()
    
    def _init_ui(self):
        self.setWindowTitle('HiddenBox')
        self.setFixedSize(400, 350)
        
        layout = QVBoxLayout(self)
        layout.setSpacing(20)
        layout.setContentsMargins(40, 40, 40, 40)
        
        # 标题
        title = QLabel('📦 HiddenBox')
        title.setFont(QFont('Arial', 20, QFont.Weight.Bold))
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)
        
        # 堆叠窗口
        self._stacked_widget = QStackedWidget()
        
        # 初始化页面（设置主密码）
        self._init_widget = self._create_init_widget()
        
        # 登录页面
        self._login_widget = self._create_login_widget()
        
        self._stacked_widget.addWidget(self._login_widget)
        self._stacked_widget.addWidget(self._init_widget)
        
        # 根据是否已初始化显示对应的页面
        if self._storage.is_initialized():
            self._stacked_widget.setCurrentIndex(0)  # 登录页面
        else:
            self._stacked_widget.setCurrentIndex(1)  # 初始化页面
        
        layout.addWidget(self._stacked_widget)
    
    def _create_login_widget(self) -> QWidget:
        """创建登录页面"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setSpacing(15)
        
        # 标题
        label = QLabel('请输入主密码')
        label.setFont(QFont('Arial', 12))
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(label)
        
        # 密码输入
        self._login_password = PasswordLineEdit()
        self._login_password.line_edit.setPlaceholderText('主密码')
        self._login_password.line_edit.returnPressed.connect(self._on_login)
        layout.addWidget(self._login_password)
        
        # 登录按钮
        login_btn = QPushButton('登录')
        login_btn.clicked.connect(self._on_login)
        layout.addWidget(login_btn)
        
        layout.addStretch()
        return widget
    
    def _create_init_widget(self) -> QWidget:
        """创建初始化页面（设置主密码）"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setSpacing(15)
        
        # 标题
        label = QLabel('设置主密码')
        label.setFont(QFont('Arial', 12))
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(label)
        
        # 密码输入
        self._init_password = PasswordLineEdit()
        self._init_password.line_edit.setPlaceholderText('主密码')
        layout.addWidget(self._init_password)
        
        # 确认密码
        self._init_password_confirm = PasswordLineEdit()
        self._init_password_confirm.line_edit.setPlaceholderText('确认密码')
        self._init_password_confirm.line_edit.returnPressed.connect(self._on_initialize)
        layout.addWidget(self._init_password_confirm)
        
        # 初始化按钮
        init_btn = QPushButton('设置密码')
        init_btn.clicked.connect(self._on_initialize)
        layout.addWidget(init_btn)
        
        layout.addStretch()
        return widget
    
    def _on_login(self):
        """处理登录"""
        password = self._login_password.text()
        
        if not password:
            show_warning(self, '提示', '请输入主密码')
            return
        
        try:
            # 获取盐值
            salt = self._storage.get_salt()
            if not salt:
                show_error(self, '错误', '数据损坏，请重新初始化')
                return
            
            # 派生密钥
            master_key = self._crypto.derive_key(password, salt)
            password_hash = hashlib.sha256(master_key).digest()
            
            # 验证密码
            stored_hash = self._storage.get_password_hash()
            if not stored_hash or stored_hash != password_hash:
                show_warning(self, '提示', '密码错误')
                return
            
            # 保存会话
            self._session.set_master_key(master_key)
            
            # 清空输入框
            self._login_password.setText('')
            
            show_info(self, '成功', '登录成功！')
            self.login_success.emit()
            
        except Exception as e:
            import traceback
            print(f"登录时出错: {e}")
            traceback.print_exc()
            show_error(self, '错误', f'登录失败: {str(e)}')
    
    def _on_initialize(self):
        """处理初始化（设置主密码）"""
        try:
            password = self._init_password.text()
            password_confirm = self._init_password_confirm.text()
            
            if not password or not password_confirm:
                show_warning(self, '提示', '请输入密码')
                return
            
            if password != password_confirm:
                show_warning(self, '提示', '两次输入的密码不一致')
                return
            
            if len(password) < 6:
                show_warning(self, '提示', '密码长度至少为 6 位')
                return
            
            # 生成盐和密钥
            salt = self._crypto.generate_salt()
            master_key = self._crypto.derive_key(password, salt)
            password_hash = hashlib.sha256(master_key).digest()
            
            # 生成 ECC 密钥对
            ecc_private_key, ecc_public_key = self._crypto.generate_key_pair()
            
            # 初始化存储
            self._storage.initialize(salt, password_hash, ecc_public_key)
            
            # 保存会话
            self._session.set_master_key(master_key)
            
            show_info(self, '成功', '密码设置成功！')
            self.login_success.emit()
            
        except Exception as e:
            import traceback
            print(f"初始化时出错: {e}")
            traceback.print_exc()
            show_error(self, '错误', f'设置密码失败: {str(e)}')
