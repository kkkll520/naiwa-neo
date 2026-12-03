# Flask 后端使用说明

## 启动

```bash
./venv/bin/python -m pip install -r requirements.txt
./venv/bin/python app.py
```

后端默认运行在 `http://127.0.0.1:5001`。Vite 已把 `/api` 代理到这个端口。

## 数据库

默认使用 SQLite，数据保存在 `instance/site.db`，启动时自动建表并写入现有卡片数据。

需要切换 MySQL 时：

1. 在 MySQL 中创建一个使用 `utf8mb4` 字符集的数据库。
2. 复制 `.env.example` 为 `.env`。
3. 修改 `.env` 中的 `DATABASE_URL`：

```text
DATABASE_URL=mysql+pymysql://用户名:密码@127.0.0.1:3306/数据库名?charset=utf8mb4
```

4. 设置一段新的随机 `SECRET_KEY`，然后重启 Flask。

用户名或密码包含 `@`、`:`、`/`、`#` 等特殊字符时，需要先进行 URL 编码。不要把 `.env` 或真实数据库密码提交到代码仓库。

## 接口

- `POST /api/Register`：注册，参数为 `username`、`password`。
- `POST /api/Login`：登录，参数为 `username`、`password`。
- `GET /api/auth/status`：读取当前登录状态。
- `POST /api/logout`：退出登录。
- `POST /api/search`：搜索卡片标题和简介，参数为 `keyword`，最多返回 20 条。

登录使用 HttpOnly 会话 Cookie，前端请求已配置 `credentials: 'include'`。生产环境使用 HTTPS 时，应将 `COOKIE_SECURE` 设置为 `1`。

当前使用 `db.create_all()` 初始化表，适合本地开发和全新 MySQL 数据库。后续需要修改已有表结构时，建议再引入数据库迁移工具。
