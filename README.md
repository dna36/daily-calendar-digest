# 每日日程邮件简报 (Daily Schedule Email Digest)

一个帮助每天有 5+ 会议的人自动获取日程摘要的 MVP 产品。

## 技术栈

- **后端**: Flask (Python)
- **数据库**: SQLite (MVP), 可升级到 PostgreSQL
- **日历 API**: Google Calendar API v3
- **邮件服务**: Resend
- **定时任务**: APScheduler

## 快速开始

```bash
# 1. 克隆并进入项目
cd daily-email-digest

# 2. 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Linux/Mac
# 或: venv\Scripts\activate  # Windows

# 3. 安装依赖
pip install -r requirements.txt

# 4. 配置环境变量
cp .env.example .env
# 编辑 .env 填入你的配置

# 5. 初始化数据库
flask db init
flask db migrate
flask db upgrade

# 6. 运行开发服务器
flask run
```

## 环境变量

| 变量 | 说明 | 示例 |
|------|------|------|
| `GOOGLE_CLIENT_ID` | Google OAuth 客户端 ID | - |
| `GOOGLE_CLIENT_SECRET` | Google OAuth 客户端密钥 | - |
| `RESEND_API_KEY` | Resend API Key | re_123456789 |
| `SECRET_KEY` | Flask 密钥 | random-string |
| `DATABASE_URL` | 数据库连接 | sqlite:///app.db |

## 功能

- [ ] Google OAuth 登录
- [ ] 日历同步（获取今日会议）
- [ ] 每日定时发送邮件
- [ ] 邮件模板（时间、地点、参与人、链接）

## 开发

```bash
# 运行测试
pytest

# 运行特定测试
pytest tests/test_calendar.py -v
```

## 部署

推荐使用 Railway 或 Render：

1. 推送代码到 GitHub
2. 连接 GitHub 到 Railway/Render
3. 设置环境变量
4. 部署完成