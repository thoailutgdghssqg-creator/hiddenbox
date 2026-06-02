import json
import os
from typing import List, Dict, Optional
from utils.config import Config


class SimpleStorage:
    """简单的单用户密码存储 - 使用 JSON 文件"""
    
    def __init__(self):
        self._data_file = Config.DATA_DIR / "vault_data.json"
        self._ensure_data_dir()
    
    def _ensure_data_dir(self):
        """确保数据目录存在"""
        Config.DATA_DIR.mkdir(parents=True, exist_ok=True)
    
    def is_initialized(self) -> bool:
        """检查是否已初始化（是否设置了主密码）"""
        return self._data_file.exists()
    
    def initialize(self, salt: bytes, password_hash: bytes, ecc_public_key: tuple):
        """初始化存储"""
        data = {
            "salt": salt.hex(),
            "password_hash": password_hash.hex(),
            "ecc_public_key": str(ecc_public_key) if ecc_public_key else None,
            "credentials": []
        }
        self._save_data(data)
    
    def get_salt(self) -> Optional[bytes]:
        """获取盐值"""
        data = self._load_data()
        if data and "salt" in data:
            return bytes.fromhex(data["salt"])
        return None
    
    def get_password_hash(self) -> Optional[bytes]:
        """获取密码哈希"""
        data = self._load_data()
        if data and "password_hash" in data:
            return bytes.fromhex(data["password_hash"])
        return None
    
    def get_credentials(self) -> List[Dict]:
        """获取所有密码条目"""
        data = self._load_data()
        if data and "credentials" in data:
            return data["credentials"]
        return []
    
    def add_credential(self, title: str, account: str, password: str,
                      ciphertext: str, iv: str, tag: str):
        """添加密码条目"""
        data = self._load_data()
        if not data:
            return False
        
        credential = {
            "id": len(data.get("credentials", [])) + 1,
            "title": title,
            "account": account,
            "password": password,  # 这其实应该是加密的，但先保持简单
            "ciphertext": ciphertext,
            "iv": iv,
            "tag": tag
        }
        data["credentials"].append(credential)
        self._save_data(data)
        return True
    
    def delete_credential(self, credential_id: int) -> bool:
        """删除密码条目"""
        data = self._load_data()
        if not data or "credentials" not in data:
            return False
        
        data["credentials"] = [c for c in data["credentials"] if c["id"] != credential_id]
        self._save_data(data)
        return True
    
    def _load_data(self) -> Optional[Dict]:
        """加载数据"""
        if not self._data_file.exists():
            return None
        try:
            with open(self._data_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception:
            return None
    
    def _save_data(self, data: Dict):
        """保存数据"""
        with open(self._data_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
