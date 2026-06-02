import sys
from pathlib import Path

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent))

from PyQt6.QtWidgets import QApplication
from ui.login_window import LoginWindow

def main():
    app = QApplication(sys.argv)
    
    # 重定向异常处理
    def excepthook(exc_type, exc_value, exc_tb):
        import traceback
        print("未捕获的异常:")
        traceback.print_exception(exc_type, exc_value, exc_tb)
        sys.__excepthook__(exc_type, exc_value, exc_tb)
    
    sys.excepthook = excepthook
    
    window = LoginWindow()
    window.show()
    
    return app.exec()

if __name__ == '__main__':
    exit_code = main()
    print(f"程序退出代码: {exit_code}")
    sys.exit(exit_code)
