import os
from pathlib import Path


class Config:
    """全局配置管理类"""
    
    # 项目根目录
    BASE_DIR = Path(__file__).parent.parent
    
    # 数据目录
    DATA_DIR = BASE_DIR / "data"
    
    # 数据库文件路径
    DB_PATH = BASE_DIR / "secure_vault.db"
    
    # 密码学配置
    PBKDF2_ITERATIONS = 100000
    AES_KEY_SIZE = 32  # 256位
    AES_GCM_NONCE_SIZE = 12  # GCM推荐的nonce大小
    
    # 会话配置
    SESSION_TIMEOUT = 300  # 5分钟无操作自动锁定
    
    @classmethod
    def get_db_path(cls) -> Path:
        """获取数据库文件路径"""
        return cls.DB_PATH
    
    @classmethod
    def ensure_data_dir(cls):
        """确保数据目录存在"""
        cls.DATA_DIR.mkdir(exist_ok=True)
