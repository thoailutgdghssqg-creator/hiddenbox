# 📦 HiddenBox - 密码管理器

一个简单但安全的密码管理器，使用 AES-256-GCM 加密存储密码。

---

## 🛠️ 技术栈

### 🐍 编程语言
- **Python 3.x** - 主要开发语言

### 📦 第三方库
- **PyCryptodome** - 密码学库，提供 AES、PBKDF2 等算法
- **PyQt6** - 跨平台 GUI 框架，构建用户界面

### 🏗️ 核心技术

#### 1. 🔐 密码学
- **PBKDF2-HMAC-SHA256** - 密钥派生算法，100,000 次迭代
- **AES-256-GCM** - 高级加密标准，GCM 模式提供认证加密
- **随机 Salt** - 每个安装生成唯一的盐值，防止彩虹表攻击

#### 2. 📊 数据存储
- **JSON** - 结构化数据格式，存储加密的密码信息
- **文件系统** - 本地文件存储，无外部数据库依赖

#### 3. 🎨 GUI 框架
- **PyQt6** - 基于 Qt 的 Python 绑定
  - `QWidget` - 基础窗口组件
  - `QVBoxLayout` / `QHBoxLayout` - 布局管理器
  - `QListWidget` - 列表组件
  - `QLineEdit` - 输入框组件
  - `QPushButton` - 按钮组件
  - `QDialog` - 对话框组件
  - `QStackedWidget` - 多页面切换组件

#### 4. 🏛️ 设计模式
- **单例模式** - [`SessionManager`](file:///d:/HiddenBox/secure_vault/core/session.py) 确保全局唯一会话
- **MVC 思想** - 分离数据层、业务逻辑层和表现层

### 📁 项目结构

```
HiddenBox/
├── main.py                    # 应用程序入口
├── requirements.txt           # 依赖项
├── data/                      # 数据目录（自动创建）
│   └── vault_data.json       # 加密的数据文件
├── core/                      # 核心功能模块
│   ├── crypto.py            # 密码学算法（加密/解密）
│   ├── simple_storage.py    # 数据存储（JSON文件）
│   └── session.py           # 会话管理（内存中的密钥）
├── ui/                        # 用户界面模块
│   ├── simple_login.py      # 登录/设置密码界面
│   ├── simple_main.py       # 主界面（密码列表）
│   └── components.py        # 可复用UI组件
└── utils/
    └── config.py            # 全局配置
```

---

## 🤔 为什么代码看起来这么多？

虽然功能简单（保存密码、查看密码），但为了**安全性**和**良好的用户体验**，我们需要：

### 1. 🔒 安全性（最重要！）
- **`core/crypto.py`** - 实现专业的加密算法
  - PBKDF2 密钥派生（10万次迭代）
  - AES-256-GCM 加密/解密
  - ECC 椭圆曲线加密（学习用途）

- **`core/session.py`** - 安全管理内存中的密钥
  - 单例模式确保只有一个会话
  - 安全清除内存中的密钥

### 2. 🎨 用户体验
- **`ui/simple_login.py`** - 登录/设置密码界面
- **`ui/simple_main.py`** - 主界面，带密码列表和详情
- **`ui/components.py`** - 可复用的密码输入框组件

### 3. 🛠️ 项目结构
- 分离关注点：核心逻辑、UI、配置分离
- 便于维护和扩展

## 🚀 快速开始

1. 安装依赖：
```bash
pip install pycryptodome PyQt6
```

2. 运行程序：
```bash
python main.py
```

3. 设置主密码（首次使用）

4. 开始保存密码！

## 🔍 如何查看加密效果？

1. 运行程序，添加几个密码
2. 点击顶部的 **"🔍 查看加密数据"** 按钮
3. 你会看到：
   - 密码以加密的十六进制字符串存储
   - 还有 IV（初始化向量）和 Tag（认证标签）
   - 只有拥有正确的主密码才能解密！

## 🔐 安全特性

- ✅ **AES-256-GCM** - 军用级加密
- ✅ **PBKDF2** - 10万次迭代派生密钥
- ✅ **随机 Salt** - 每个安装都有唯一盐值
- ✅ **内存安全** - 会话结束时清除密钥
- ✅ **完整性校验** - GCM 模式防止数据被篡改

## 💡 核心流程

1. **设置密码** → 生成 Salt → 派生 Master Key → 保存验证哈希
2. **登录** → 输入主密码 → 派生密钥 → 验证哈希
3. **保存密码** → 使用 Master Key 加密 → 存储密文、IV、Tag
4. **查看密码** → 从内存获取 Master Key → 解密显示

---

虽然代码看起来多，但每一行都是为了安全和易用！🛡️
