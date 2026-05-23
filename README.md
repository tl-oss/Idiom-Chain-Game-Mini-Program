# 成语接龙游戏（微信小程序 + Django）

一个完整的成语接龙游戏项目，包含微信小程序前端和 Django 后端。

## 项目结构

```
成语接龙小程序/
├── backend/                    # Django 后端
│   ├── data/                   # 数据文件
│   │   └── idioms.json         # 成语数据（300+条）
│   ├── game/                   # 游戏应用
│   │   ├── management/         # 自定义命令
│   │   ├── migrations/         # 数据库迁移
│   │   ├── models.py           # 数据模型
│   │   ├── views.py            # API 视图
│   │   ├── serializers.py      # 序列化器
│   │   ├── urls.py             # 路由
│   │   └── admin.py            # 后台管理
│   ├── idiom_game/             # Django 项目配置
│   │   ├── settings.py         # 配置文件
│   │   ├── urls.py             # 主路由
│   │   └── wsgi.py             # WSGI 入口
│   ├── manage.py               # Django 管理脚本
│   ├── requirements.txt        # Python 依赖
│   └── .env.example            # 环境变量示例
└── miniprogram/                # 微信小程序前端
    ├── pages/
    │   ├── index/              # 首页（开始游戏）
    │   └── game/               # 游戏页面
    ├── utils/
    │   └── api.js              # API 封装
    ├── app.js                  # 小程序入口
    ├── app.json                # 小程序配置
    ├── app.wxss                # 全局样式
    ├── sitemap.json            # 站点地图
    └── project.config.json     # 项目配置
```

## 数据库表设计

### idiom 表（成语表）

| 字段 | 类型 | 说明 | 索引 |
|------|------|------|------|
| id | BigInt | 主键 | PK |
| word | VARCHAR(20) | 成语 | Unique |
| pinyin | VARCHAR(100) | 拼音 | - |
| first_char | VARCHAR(5) | 首字 | Index |
| last_char | VARCHAR(5) | 尾字 | Index |
| first_pinyin | VARCHAR(50) | 首字拼音 | Index |
| last_pinyin | VARCHAR(50) | 尾字拼音 | Index |
| meaning | TEXT | 释义 | - |
| example | TEXT | 示例 | - |

### game_session 表（游戏会话表）

| 字段 | 类型 | 说明 |
|------|------|------|
| id | BigInt | 主键 |
| session_id | VARCHAR(64) | 会话ID | Unique |
| current_idiom_id | BigInt | 当前成语ID | FK |
| history | JSON | 历史记录 | - |
| score | Int | 得分 | - |
| created_at | DateTime | 创建时间 | - |
| updated_at | DateTime | 更新时间 | - |

## 后端启动步骤

### 1. 环境准备

- Python 3.8+
- MySQL 5.7+ 或 8.0+

### 2. 创建数据库

```sql
CREATE DATABASE idiom_game DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

### 3. 配置环境变量

复制 `.env.example` 为 `.env` 并修改配置：

```bash
cd backend
copy .env.example .env
```

编辑 `.env` 文件：

```
DB_NAME=idiom_game
DB_USER=root
DB_PASSWORD=你的MySQL密码
DB_HOST=127.0.0.1
DB_PORT=3306
DEBUG=True
ALLOWED_HOSTS=*
SECRET_KEY=自定义一个随机字符串
```

### 4. 安装 Python 依赖

**注意：Windows 安装 mysqlclient 可能会遇到问题，参考以下方案：**

方案一（推荐）：先安装预编译版本
```bash
pip install pipwin
pipwin install mysqlclient
```

方案二：使用 conda
```bash
conda install mysqlclient
```

方案三：下载对应版本的 whl 文件手动安装
从 https://www.lfd.uci.edu/~gohlke/pythonlibs/#mysqlclient 下载对应 Python 版本和系统架构的 whl 文件，然后：
```bash
pip install mysqlclient-xxx.whl
```

安装其他依赖：
```bash
pip install -r requirements.txt
```

### 5. 数据库迁移

```bash
python manage.py makemigrations
python manage.py migrate
```

### 6. 导入成语数据

```bash
python manage.py import_idioms
```

或者指定文件路径：
```bash
python manage.py import_idioms --file data/idioms.json
```

### 7. 创建超级用户（可选，用于后台管理）

```bash
python manage.py createsuperuser
```

### 8. 启动后端服务

```bash
python manage.py runserver 0.0.0.0:8000
```

后端服务将在 `http://127.0.0.1:8000` 启动。

### 9. 验证 API

访问以下地址测试：
- 成语列表：http://127.0.0.1:8000/api/idioms/
- 后台管理：http://127.0.0.1:8000/admin/

## API 接口说明

### 1. 开始游戏

- **URL**: `POST /api/game/start/`
- **请求体**:
```json
{
  "session_id": "用户会话ID"
}
```
- **响应**:
```json
{
  "success": true,
  "message": "游戏开始",
  "session_id": "xxx",
  "current_idiom": {
    "id": 1,
    "word": "一心一意",
    "pinyin": "yi xin yi yi",
    "first_char": "一",
    "last_char": "意",
    "meaning": "..."
  },
  "score": 0,
  "history": [...]
}
```

### 2. 提交成语

- **URL**: `POST /api/game/submit/`
- **请求体**:
```json
{
  "session_id": "用户会话ID",
  "user_idiom": "意气风发"
}
```
- **响应（成功）**:
```json
{
  "success": true,
  "message": "回答正确！",
  "current_idiom": {...},
  "score": 10,
  "history": [...]
}
```
- **响应（失败）**:
```json
{
  "success": false,
  "message": "「xxx」不是标准成语，请换一个",
  "current_idiom": {...},
  "score": 0,
  "history": [...]
}
```

### 3. 获取提示

- **URL**: `POST /api/game/hint/`
- **请求体**:
```json
{
  "session_id": "用户会话ID"
}
```

### 4. 检查成语

- **URL**: `GET /api/idioms/check/?word=成语`

## 微信小程序配置

### 1. 导入项目

1. 打开微信开发者工具
2. 选择「导入项目」
3. 选择 `miniprogram` 目录作为项目目录
4. AppID 可以选择「测试号」（开发阶段）
5. 项目名称随意填写

### 2. 修改 API 地址

打开 `miniprogram/utils/api.js` 或 `miniprogram/app.js`，修改 `baseUrl`：

```javascript
// 如果是真机调试，需要改成电脑的局域网IP
baseUrl: 'http://127.0.0.1:8000/api'
```

**重要提示**：
- 开发阶段：在 `project.config.json` 中设置了 `"urlCheck": false`，可以跳过域名校验
- 真机调试：确保手机和电脑在同一局域网，使用电脑的局域网 IP
- 上线时需要在微信公众平台配置合法域名（必须使用 HTTPS）

### 3. 局域网 IP 查看方法

Windows:
```bash
ipconfig
# 找到无线局域网适配器的 IPv4 地址，例如 192.168.1.100
```

然后修改 `baseUrl` 为 `http://192.168.1.100:8000/api`

## 常见问题

### 1. Django 启动报错 mysqlclient 找不到

参考上面的「安装 Python 依赖」部分，使用 pipwin 或 conda 安装。

### 2. 小程序无法连接后端

- 确认后端服务已启动
- 确认防火墙允许 8000 端口
- 真机调试时确认使用的是局域网 IP
- 确认微信开发者工具中「不校验合法域名」已勾选（详情→本地设置）

### 3. 数据库迁移报错

确保 MySQL 服务已启动，并且 `.env` 中的配置正确。

### 4. 成语数据导入失败

检查 `data/idioms.json` 文件是否存在，格式是否正确。

### 5. Django 4.x 版本注意事项

- `url()` 已被弃用，使用 `path()` 和 `re_path()`
- 配置中需要显式声明 `DEFAULT_AUTO_FIELD`
- CSRF 保护默认开启，开发阶段可以使用 `@csrf_exempt` 或配置 `CSRF_TRUSTED_ORIGINS`

## 游戏规则

1. 系统随机出一个成语
2. 玩家需要输入一个以上一个成语尾字（或同音）开头的成语
3. 系统会自动判断：
   - 是否是标准成语（数据库中存在）
   - 首字是否匹配（支持同音字）
   - 是否已经使用过
4. 答对加 10 分，系统自动接龙
5. 如果系统找不到可接的成语，玩家获胜

## 技术栈

**后端**:
- Django 4.2.11
- Django REST Framework 3.15.1
- MySQL
- pypinyin（拼音处理）

**前端**:
- 微信小程序原生开发
- 无第三方依赖

## 许可证

MIT
