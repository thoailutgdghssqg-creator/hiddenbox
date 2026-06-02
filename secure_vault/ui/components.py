from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QLineEdit, QMessageBox, QWidget
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont


class PasswordLineEdit(QWidget):
    """带显示/隐藏功能的密码输入框"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self._init_ui()
    
    def _init_ui(self):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        
        self.line_edit = QLineEdit()
        self.line_edit.setEchoMode(QLineEdit.EchoMode.Password)
        
        self.toggle_button = QPushButton('Show')
        self.toggle_button.setCheckable(True)
        self.toggle_button.setFixedWidth(50)
        self.toggle_button.clicked.connect(self._toggle_visibility)
        
        layout.addWidget(self.line_edit)
        layout.addWidget(self.toggle_button)
    
    def _toggle_visibility(self, checked):
        if checked:
            self.line_edit.setEchoMode(QLineEdit.EchoMode.Normal)
            self.toggle_button.setText('Hide')
        else:
            self.line_edit.setEchoMode(QLineEdit.EchoMode.Password)
            self.toggle_button.setText('Show')
    
    def text(self):
        return self.line_edit.text()
    
    def setText(self, text):
        self.line_edit.setText(text)
    
    def clear(self):
        try:
            self.line_edit.clear()
        except Exception as e:
            print(f"清除密码框时出错: {e}")


class ConfirmDialog(QDialog):
    """确认对话框"""
    
    confirmed = pyqtSignal()
    cancelled = pyqtSignal()
    
    def __init__(self, title: str, message: str, parent=None):
        super().__init__(parent)
        self._init_ui(title, message)
    
    def _init_ui(self, title: str, message: str):
        self.setWindowTitle(title)
        self.setModal(True)
        self.setFixedWidth(400)
        
        layout = QVBoxLayout(self)
        
        message_label = QLabel(message)
        message_label.setWordWrap(True)
        message_label.setFont(QFont('Arial', 10))
        layout.addWidget(message_label)
        
        button_layout = QHBoxLayout()
        
        cancel_button = QPushButton('取消')
        cancel_button.clicked.connect(self._on_cancel)
        button_layout.addWidget(cancel_button)
        
        confirm_button = QPushButton('确认')
        confirm_button.setStyleSheet('background-color: #dc3545; color: white; font-weight: bold;')
        confirm_button.clicked.connect(self._on_confirm)
        button_layout.addWidget(confirm_button)
        
        layout.addLayout(button_layout)
    
    def _on_confirm(self):
        self.confirmed.emit()
        self.accept()
    
    def _on_cancel(self):
        self.cancelled.emit()
        self.reject()


class ECCSignDialog(QDialog):
    """ECC 签名确认对话框"""
    
    signed = pyqtSignal(object)  # 发送签名 (r, s)
    cancelled = pyqtSignal()
    
    def __init__(self, message: str, parent=None):
        super().__init__(parent)
        self._message = message
        self._init_ui()
    
    def _init_ui(self):
        self.setWindowTitle('高危操作确认')
        self.setModal(True)
        self.setFixedWidth(500)
        
        layout = QVBoxLayout(self)
        
        info_label = QLabel('此操作需要 ECC 签名验证：')
        info_label.setFont(QFont('Arial', 10, QFont.Weight.Bold))
        layout.addWidget(info_label)
        
        message_label = QLabel(f'"{self._message}"')
        message_label.setStyleSheet('background-color: #f8f9fa; padding: 10px; border-radius: 5px;')
        message_label.setWordWrap(True)
        layout.addWidget(message_label)
        
        layout.addSpacing(20)
        
        button_layout = QHBoxLayout()
        
        cancel_button = QPushButton('取消')
        cancel_button.clicked.connect(self._on_cancel)
        button_layout.addWidget(cancel_button)
        
        sign_button = QPushButton('签名并确认')
        sign_button.setStyleSheet('background-color: #28a745; color: white; font-weight: bold;')
        sign_button.clicked.connect(self._on_sign)
        button_layout.addWidget(sign_button)
        
        layout.addLayout(button_layout)
    
    def _on_sign(self):
        from core.session import SessionManager
        session = SessionManager()
        
        signature = session.sign_message(self._message)
        if signature:
            self.signed.emit(signature)
            self.accept()
        else:
            QMessageBox.warning(self, '错误', '无法获取 ECC 私钥进行签名')
    
    def _on_cancel(self):
        self.cancelled.emit()
        self.reject()


def show_warning(parent, title: str, message: str):
    """显示警告消息框"""
    QMessageBox.warning(parent, title, message)


def show_info(parent, title: str, message: str):
    """显示信息消息框"""
    QMessageBox.information(parent, title, message)


def show_error(parent, title: str, message: str):
    """显示错误消息框"""
    QMessageBox.critical(parent, title, message)


def show_confirm(parent, title: str, message: str) -> bool:
    """显示确认对话框，返回用户是否确认"""
    reply = QMessageBox.question(
        parent,
        title,
        message,
        QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        QMessageBox.StandardButton.No
    )
    return reply == QMessageBox.StandardButton.Yes
