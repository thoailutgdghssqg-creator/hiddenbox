import time
import threading
from typing import Optional, Callable, Tuple
from core.crypto import ToyECC


class SessionManager:
    """会话管理类 - 单例模式"""
    
    _instance: Optional['SessionManager'] = None
    _lock: threading.Lock = threading.Lock()
    
    def __new__(cls):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if not hasattr(self, '_initialized'):
            self._master_key: Optional[bytes] = None
            self._user_id: Optional[int] = None
            self._username: Optional[str] = None
            self._ecc_private_key: Optional[int] = None
            self._ecc_public_key: Optional[Tuple[int, int]] = None
            self._last_activity: float = 0
            self._timeout_callback: Optional[Callable] = None
            self._timeout_timer: Optional[threading.Timer] = None
            self._ecc = ToyECC()
            self._initialized = True
    
    def set_master_key(self, master_key: bytes):
        """设置主密钥（单用户模式）"""
        self._master_key = master_key
    
    def login(
        self,
        user_id: int,
        username: str,
        master_key: bytes,
        ecc_private_key: Optional[int] = None,
        ecc_public_key: Optional[Tuple[int, int]] = None
    ):
        """
        用户登录，创建会话
        
        Args:
            user_id: 用户 ID
            username: 用户名
            master_key: 主密钥
            ecc_private_key: ECC 私钥
            ecc_public_key: ECC 公钥
        """
        self._user_id = user_id
        self._username = username
        self._master_key = master_key
        self._ecc_private_key = ecc_private_key
        self._ecc_public_key = ecc_public_key
        self._update_activity()
        self._start_timeout_timer()
    
    def clear(self):
        """清除会话（单用户模式）"""
        self._clear_key_memory()
        self._user_id = None
        self._username = None
        self._ecc_private_key = None
        self._ecc_public_key = None
        self._cancel_timeout_timer()
    
    def logout(self):
        """用户登出，销毁会话"""
        self.clear()
    
    def _clear_key_memory(self):
        """安全清除内存中的密钥"""
        self._master_key = None
        self._ecc_private_key = None
    
    def _update_activity(self):
        """更新最后活动时间"""
        self._last_activity = time.time()
    
    def _start_timeout_timer(self):
        """启动超时定时器"""
        from utils.config import Config
        self._cancel_timeout_timer()
        self._timeout_timer = threading.Timer(Config.SESSION_TIMEOUT, self._on_timeout)
        self._timeout_timer.daemon = True
        self._timeout_timer.start()
    
    def _cancel_timeout_timer(self):
        """取消超时定时器"""
        if self._timeout_timer:
            self._timeout_timer.cancel()
            self._timeout_timer = None
    
    def _on_timeout(self):
        """会话超时回调"""
        if self.is_logged_in():
            self.logout()
            if self._timeout_callback:
                self._timeout_callback()
    
    def set_timeout_callback(self, callback: Optional[Callable]):
        """
        设置超时回调函数
        
        Args:
            callback: 超时回调函数
        """
        self._timeout_callback = callback
    
    def refresh_session(self):
        """刷新会话（用户活动时调用）"""
        if self.is_logged_in():
            self._update_activity()
            self._start_timeout_timer()
    
    def is_logged_in(self) -> bool:
        """检查是否已登录"""
        return self._master_key is not None
    
    def get_user_id(self) -> Optional[int]:
        """获取当前用户 ID"""
        self.refresh_session()
        return self._user_id
    
    def get_username(self) -> Optional[str]:
        """获取当前用户名"""
        self.refresh_session()
        return self._username
    
    def get_master_key(self) -> Optional[bytes]:
        """获取主密钥"""
        self.refresh_session()
        return self._master_key
    
    def get_ecc_private_key(self) -> Optional[int]:
        """获取 ECC 私钥"""
        self.refresh_session()
        return self._ecc_private_key
    
    def get_ecc_public_key(self) -> Optional[Tuple[int, int]]:
        """获取 ECC 公钥"""
        self.refresh_session()
        return self._ecc_public_key
    
    def sign_message(self, message: str) -> Optional[Tuple[int, int]]:
        """
        使用 ECC 私钥签名消息
        
        Args:
            message: 消息
            
        Returns:
            签名 (r, s) 或 None
        """
        if not self._ecc_private_key:
            return None
        self.refresh_session()
        return self._ecc.ecdsa_sign(self._ecc_private_key, message)
    
    def verify_signature(self, message: str, signature: Tuple[int, int]) -> bool:
        """
        验证 ECC 签名
        
        Args:
            message: 消息
            signature: 签名 (r, s)
            
        Returns:
            是否验证通过
        """
        if not self._ecc_public_key:
            return False
        self.refresh_session()
        return self._ecc.ecdsa_verify(self._ecc_public_key, message, signature)
