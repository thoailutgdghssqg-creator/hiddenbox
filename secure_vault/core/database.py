import sqlite3
from pathlib import Path
from typing import Optional, List, Dict, Any, Tuple
from utils.config import Config


class Database:
    """SQLite 数据库操作类"""
    
    def __init__(self, db_path: Optional[Path] = None):
        self.db_path = db_path or Config.get_db_path()
        self._conn: Optional[sqlite3.Connection] = None
        self._initialize_database()
    
    def _get_connection(self) -> sqlite3.Connection:
        """获取数据库连接"""
        if self._conn is None:
            self._conn = sqlite3.connect(self.db_path)
            self._conn.row_factory = sqlite3.Row
        return self._conn
    
    def close(self):
        """关闭数据库连接"""
        if self._conn:
            self._conn.close()
            self._conn = None
    
    def _initialize_database(self):
        """初始化数据库表结构"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        # 创建用户表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                salt BLOB NOT NULL,
                password_hash BLOB NOT NULL,
                ecc_public_key_x INTEGER,
                ecc_public_key_y INTEGER,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # 创建凭据表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS credentials (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                title_cipher TEXT NOT NULL,
                title_iv TEXT NOT NULL,
                title_tag TEXT NOT NULL,
                account_cipher TEXT NOT NULL,
                account_iv TEXT NOT NULL,
                account_tag TEXT NOT NULL,
                password_cipher TEXT NOT NULL,
                password_iv TEXT NOT NULL,
                password_tag TEXT NOT NULL,
                notes_cipher TEXT,
                notes_iv TEXT,
                notes_tag TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        ''')
        
        conn.commit()
    
    def create_user(
        self,
        username: str,
        salt: bytes,
        password_hash: bytes,
        ecc_public_key: Optional[Tuple[int, int]] = None
    ) -> int:
        """
        创建新用户
        
        Args:
            username: 用户名
            salt: 盐值
            password_hash: 密码哈希
            ecc_public_key: ECC 公钥 (x, y)
            
        Returns:
            用户 ID
        """
        conn = self._get_connection()
        cursor = conn.cursor()
        
        pub_key_x = ecc_public_key[0] if ecc_public_key else None
        pub_key_y = ecc_public_key[1] if ecc_public_key else None
        
        cursor.execute('''
            INSERT INTO users (username, salt, password_hash, ecc_public_key_x, ecc_public_key_y)
            VALUES (?, ?, ?, ?, ?)
        ''', (username, salt, password_hash, pub_key_x, pub_key_y))
        
        conn.commit()
        return cursor.lastrowid
    
    def get_user_by_username(self, username: str) -> Optional[Dict[str, Any]]:
        """
        根据用户名获取用户信息
        
        Args:
            username: 用户名
            
        Returns:
            用户信息字典或 None
        """
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM users WHERE username = ?', (username,))
        row = cursor.fetchone()
        
        if row:
            return dict(row)
        return None
    
    def get_user_by_id(self, user_id: int) -> Optional[Dict[str, Any]]:
        """
        根据用户 ID 获取用户信息
        
        Args:
            user_id: 用户 ID
            
        Returns:
            用户信息字典或 None
        """
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM users WHERE id = ?', (user_id,))
        row = cursor.fetchone()
        
        if row:
            return dict(row)
        return None
    
    def create_credential(
        self,
        user_id: int,
        title: Tuple[str, str, str],
        account: Tuple[str, str, str],
        password: Tuple[str, str, str],
        notes: Optional[Tuple[str, str, str]] = None
    ) -> int:
        """
        创建凭据记录
        
        Args:
            user_id: 用户 ID
            title: (密文, iv, tag)
            account: (密文, iv, tag)
            password: (密文, iv, tag)
            notes: (密文, iv, tag) 或 None
            
        Returns:
            凭据 ID
        """
        conn = self._get_connection()
        cursor = conn.cursor()
        
        notes_cipher = notes[0] if notes else None
        notes_iv = notes[1] if notes else None
        notes_tag = notes[2] if notes else None
        
        cursor.execute('''
            INSERT INTO credentials (
                user_id,
                title_cipher, title_iv, title_tag,
                account_cipher, account_iv, account_tag,
                password_cipher, password_iv, password_tag,
                notes_cipher, notes_iv, notes_tag
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            user_id,
            title[0], title[1], title[2],
            account[0], account[1], account[2],
            password[0], password[1], password[2],
            notes_cipher, notes_iv, notes_tag
        ))
        
        conn.commit()
        return cursor.lastrowid
    
    def get_credentials_by_user_id(self, user_id: int) -> List[Dict[str, Any]]:
        """
        获取用户的所有凭据
        
        Args:
            user_id: 用户 ID
            
        Returns:
            凭据列表
        """
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id, title_cipher, title_iv, title_tag, created_at
            FROM credentials
            WHERE user_id = ?
            ORDER BY created_at DESC
        ''', (user_id,))
        
        rows = cursor.fetchall()
        return [dict(row) for row in rows]
    
    def get_credential_by_id(self, credential_id: int, user_id: int) -> Optional[Dict[str, Any]]:
        """
        根据 ID 获取凭据详情
        
        Args:
            credential_id: 凭据 ID
            user_id: 用户 ID
            
        Returns:
            凭据详情或 None
        """
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM credentials
            WHERE id = ? AND user_id = ?
        ''', (credential_id, user_id))
        
        row = cursor.fetchone()
        if row:
            return dict(row)
        return None
    
    def update_credential(
        self,
        credential_id: int,
        user_id: int,
        title: Optional[Tuple[str, str, str]] = None,
        account: Optional[Tuple[str, str, str]] = None,
        password: Optional[Tuple[str, str, str]] = None,
        notes: Optional[Tuple[str, str, str]] = None
    ) -> bool:
        """
        更新凭据信息
        
        Args:
            credential_id: 凭据 ID
            user_id: 用户 ID
            title: (密文, iv, tag) 或 None
            account: (密文, iv, tag) 或 None
            password: (密文, iv, tag) 或 None
            notes: (密文, iv, tag) 或 None
            
        Returns:
            是否更新成功
        """
        conn = self._get_connection()
        cursor = conn.cursor()
        
        updates = []
        params = []
        
        if title:
            updates.extend(['title_cipher = ?', 'title_iv = ?', 'title_tag = ?'])
            params.extend(title)
        if account:
            updates.extend(['account_cipher = ?', 'account_iv = ?', 'account_tag = ?'])
            params.extend(account)
        if password:
            updates.extend(['password_cipher = ?', 'password_iv = ?', 'password_tag = ?'])
            params.extend(password)
        if notes:
            updates.extend(['notes_cipher = ?', 'notes_iv = ?', 'notes_tag = ?'])
            params.extend(notes)
        
        if not updates:
            return False
        
        updates.append('updated_at = CURRENT_TIMESTAMP')
        params.extend([credential_id, user_id])
        
        query = f"UPDATE credentials SET {', '.join(updates)} WHERE id = ? AND user_id = ?"
        cursor.execute(query, params)
        
        conn.commit()
        return cursor.rowcount > 0
    
    def delete_credential(self, credential_id: int, user_id: int) -> bool:
        """
        删除凭据
        
        Args:
            credential_id: 凭据 ID
            user_id: 用户 ID
            
        Returns:
            是否删除成功
        """
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            DELETE FROM credentials WHERE id = ? AND user_id = ?
        ''', (credential_id, user_id))
        
        conn.commit()
        return cursor.rowcount > 0
    
    def user_exists(self, username: str) -> bool:
        """
        检查用户名是否已存在
        
        Args:
            username: 用户名
            
        Returns:
            是否存在
        """
        return self.get_user_by_username(username) is not None
