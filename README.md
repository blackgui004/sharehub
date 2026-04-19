# ShareHub - 轻量级资源分享社区

一个开箱即用的轻量级资源分享 + 交流社区网站，采用 Python Flask + SQLite + Bootstrap 开发，新手也能直接运行。

##  功能特点

- 用户注册 / 登录
- 资源上传 / 下载 / 管理
- 交流社区（发帖、评论、浏览帖子）
- 响应式界面（手机 / 电脑都能用）

##  快速开始

### 环境要求
- Python 3.8+

### 安装步骤

```bash
# 1. 进入项目目录
cd sharehub

# 2. 安装依赖
pip install -r requirements.txt

# 3. 初始化数据库（只需执行一次）
python init_db.py

# 4. 运行应用
python app.py

# 5. 访问 http://localhost:5000
```

##  默认测试账号

- 用户名: `admin`
- 密码: `admin123`

##  项目结构

```
sharehub/
├── app.py              # Flask 应用入口
├── config.py           # 配置文件
├── models.py           # 数据库模型
├── forms.py            # 表单验证
├── init_db.py          # 数据库初始化
├── requirements.txt    # 依赖
├── README.md           # 说明文档
├── static/uploads/     # 上传文件存储
└── templates/         # HTML 模板
```

##  路由说明

| URL | 功能 |
|-----|------|
| `/` | 首页/资源列表 |
| `/auth/login` | 登录 |
| `/auth/register` | 注册 |
| `/auth/logout` | 退出 |
| `/resources/upload` | 上传资源 |
| `/resources/<id>` | 资源详情 |
| `/resources/<id>/download` | 下载资源 |
| `/resources/manage` | 管理我的资源 |
| `/community/` | 帖子列表 |
| `/community/create` | 发布帖子 |
| `/community/<id>` | 帖子详情 |

##  技术栈

- Flask 3.0
- Flask-SQLAlchemy
- Flask-Login
- Flask-WTF
- Bootstrap 5
- SQLite (无需安装数据库)

##  注意事项

1. 上传文件存储在 `static/uploads/` 目录
2. 支持的文件格式: txt, pdf, zip, rar, doc, docx, xls, xlsx, png, jpg, jpeg, gif
3. 最大文件大小: 50MB
4. 生产环境请修改 `config.py` 中的 `SECRET_KEY`
