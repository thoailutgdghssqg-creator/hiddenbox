import hashlib
import os
from Crypto.Cipher import AES
from typing import Tuple
from utils.config import Config


class Crypto:
    """密码学核心算法类"""
    
    def __init__(self):
        self._toy_ecc = ToyECC()
    
    @staticmethod
    def generate_salt(length: int = 16) -> bytes:
        """生成随机盐值"""
        return os.urandom(length)
    
    @staticmethod
    def derive_key(master_password: str, salt: bytes) -> bytes:
        """
        使用 PBKDF2 派生密钥
        
        Args:
            master_password: 主密码
            salt: 盐值
            
        Returns:
            256位密钥
        """
        return hashlib.pbkdf2_hmac(
            'sha256',
            master_password.encode('utf-8'),
            salt,
            Config.PBKDF2_ITERATIONS,
            dklen=Config.AES_KEY_SIZE
        )
    
    @staticmethod
    def encrypt_data(plaintext: str, key: bytes) -> Tuple[str, str, str]:
        """
        使用 AES-256-GCM 加密数据
        
        Args:
            plaintext: 明文
            key: 加密密钥
            
        Returns:
            (密文十六进制, IV十六进制, Tag十六进制)
        """
        nonce = os.urandom(Config.AES_GCM_NONCE_SIZE)
        cipher = AES.new(key, AES.MODE_GCM, nonce=nonce)
        ciphertext, tag = cipher.encrypt_and_digest(plaintext.encode('utf-8'))
        
        return (
            ciphertext.hex(),
            nonce.hex(),
            tag.hex()
        )
    
    @staticmethod
    def decrypt_data(ciphertext_hex: str, iv_hex: str, tag_hex: str, key: bytes) -> str:
        """
        使用 AES-256-GCM 解密数据
        
        Args:
            ciphertext_hex: 密文十六进制
            iv_hex: IV十六进制
            tag_hex: Tag十六进制
            key: 解密密钥
            
        Returns:
            解密后的明文
            
        Raises:
            ValueError: 数据被篡改或密钥错误
        """
        try:
            ciphertext = bytes.fromhex(ciphertext_hex)
            nonce = bytes.fromhex(iv_hex)
            tag = bytes.fromhex(tag_hex)
            
            cipher = AES.new(key, AES.MODE_GCM, nonce=nonce)
            plaintext = cipher.decrypt_and_verify(ciphertext, tag)
            
            return plaintext.decode('utf-8')
        except Exception as e:
            raise ValueError("解密失败：数据可能被篡改或密钥错误")
    
    def generate_key_pair(self):
        """生成 ECC 密钥对"""
        return self._toy_ecc.generate_key_pair()
    
    def ecdsa_sign(self, private_key, message):
        """ECDSA 签名"""
        return self._toy_ecc.ecdsa_sign(private_key, message)
    
    def ecdsa_verify(self, public_key, message, signature):
        """ECDSA 验签"""
        return self._toy_ecc.ecdsa_verify(public_key, message, signature)


class ToyECC:
    """玩具 ECC 实现 - 在小素数有限域上"""
    
    def __init__(self):
        # 使用小素数有限域
        self.p = 23  # 素数模数
        self.a = 1   # 椭圆曲线参数 a
        self.b = 1   # 椭圆曲线参数 b
        self.G = (3, 10)  # 基点 G
        self.n = 29  # 阶
        
    def is_on_curve(self, point: Tuple[int, int]) -> bool:
        """检查点是否在椭圆曲线上"""
        if point is None:
            return True
        x, y = point
        return (y * y - x * x * x - self.a * x - self.b) % self.p == 0
    
    def point_add(self, P: Tuple[int, int], Q: Tuple[int, int]) -> Tuple[int, int]:
        """椭圆曲线点加法"""
        if P is None:
            return Q
        if Q is None:
            return P
        
        x1, y1 = P
        x2, y2 = Q
        
        if x1 == x2 and y1 != y2:
            return None
        
        if P != Q:
            m = ((y2 - y1) * pow(x2 - x1, -1, self.p)) % self.p
        else:
            m = ((3 * x1 * x1 + self.a) * pow(2 * y1, -1, self.p)) % self.p
        
        x3 = (m * m - x1 - x2) % self.p
        y3 = (m * (x1 - x3) - y1) % self.p
        
        return (x3, y3)
    
    def scalar_mult(self, k: int, P: Tuple[int, int]) -> Tuple[int, int]:
        """标量乘法（快速幂算法）"""
        result = None
        addend = P
        
        while k > 0:
            if k & 1:
                result = self.point_add(result, addend)
            addend = self.point_add(addend, addend)
            k >>= 1
            
        return result
    
    def generate_key_pair(self) -> Tuple[int, Tuple[int, int]]:
        """生成 ECC 密钥对"""
        d = os.urandom(4)[0] % (self.n - 1) + 1  # 私钥
        Q = self.scalar_mult(d, self.G)  # 公钥
        return d, Q
    
    def ecdsa_sign(self, private_key: int, message: str) -> Tuple[int, int]:
        """ECDSA 签名"""
        import hashlib
        
        # 简化的消息哈希
        h = int(hashlib.sha256(message.encode()).hexdigest(), 16) % self.n
        
        while True:
            k = os.urandom(4)[0] % (self.n - 1) + 1
            R = self.scalar_mult(k, self.G)
            if R is None:
                continue
                
            r = R[0] % self.n
            if r == 0:
                continue
                
            k_inv = pow(k, -1, self.n)
            s = (k_inv * (h + private_key * r)) % self.n
            if s != 0:
                break
                
        return (r, s)
    
    def ecdsa_verify(self, public_key: Tuple[int, int], message: str, signature: Tuple[int, int]) -> bool:
        """ECDSA 验签"""
        import hashlib
        
        r, s = signature
        if r < 1 or r >= self.n or s < 1 or s >= self.n:
            return False
            
        # 简化的消息哈希
        h = int(hashlib.sha256(message.encode()).hexdigest(), 16) % self.n
        
        s_inv = pow(s, -1, self.n)
        u1 = (h * s_inv) % self.n
        u2 = (r * s_inv) % self.n
        
        point = self.point_add(
            self.scalar_mult(u1, self.G),
            self.scalar_mult(u2, public_key)
        )
        
        if point is None:
            return False
            
        return point[0] % self.n == r
