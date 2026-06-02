import sys
import traceback
from PyQt6.QtWidgets import QApplication

from ui.simple_login import SimpleLoginWindow
from ui.simple_main import SimpleMainWindow


class App:
    """应用主控制器 - 简化单用户版"""
    
    def __init__(self):
        self._app = QApplication(sys.argv)
        self._login_window = None
        self._main_window = None
        self._setup_excepthook()
        self._show_login()
    
    def _setup_excepthook(self):
        """设置全局异常钩子"""
        original_excepthook = sys.excepthook
        
        def excepthook(exc_type, exc_value, exc_tb):
            print("未捕获的异常:")
            traceback.print_exception(exc_type, exc_value, exc_tb)
            original_excepthook(exc_type, exc_value, exc_tb)
        
        sys.excepthook = excepthook
    
    def _show_login(self):
        """显示登录窗口"""
        if self._main_window:
            self._main_window.close()
            self._main_window = None
        
        self._login_window = SimpleLoginWindow()
        self._login_window.login_success.connect(self._on_login_success)
        self._login_window.show()
    
    def _show_main(self):
        """显示主窗口"""
        if self._login_window:
            self._login_window.close()
            self._login_window = None
        
        self._main_window = SimpleMainWindow()
        self._main_window.logout_signal.connect(self._on_logout)
        self._main_window.show()
    
    def _on_login_success(self):
        """登录成功回调"""
        self._show_main()
    
    def _on_logout(self):
        """登出回调"""
        self._show_login()
    
    def run(self):
        """运行应用"""
        return self._app.exec()


def main():
    try:
        app = App()
        exit_code = app.run()
        print(f"程序正常退出，代码: {exit_code}")
        sys.exit(exit_code)
    except Exception as e:
        print(f"程序异常退出: {e}")
        traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    main()
