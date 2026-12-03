# SUIBE 电商平台

> HTML 与 JavaScript 程序设计课程项目（2025 年 6 月）——一个用 **Vue 3 + Flask + MySQL** 写出来的电商网站原型：注册 / 登录 / 首页商品展示。
>
> 原始版本只能在 `localhost:5000` 一个端口打开，且注册登录存在 SQL 注入、密码明文 `print`、跨域写死 IP 等问题。本仓库是整理后的可运行版本，问题清单与修复说明见 [docs/项目说明书.md](docs/项目说明书.md)。

![登录后的首页](docs/screenshots/home-logged-in.jpg)

| 登录 | 注册 |
| --- | --- |
| ![登录](docs/screenshots/login.jpg) | ![注册](docs/screenshots/register.jpg) |

> 演示账号：`demo` / `demo123456`（需先按「三、首次运行」建好数据库并启动后端）

---

## 一、技术栈

| 层 | 技术 |
| --- | --- |
| 前端 | Vue 3（Composition API）、Vue Router 4（history 模式）、Element Plus、Bulma、Axios |
| 后端 | Python 3.12、Flask 3.1、Flask-Cors、mysql-connector-python（连接池） |
| 数据库 | MySQL 8（库 `user_acc`，表 `users`） |
| 工具链 | Vue CLI 5 / webpack、npm、python-dotenv |

## 二、目录结构

```
HTML&JS/
├─ back/                    后端
│  ├─ main.py               启动入口（默认 0.0.0.0:5000）
│  ├─ app.py                Flask 应用工厂：蓝图、CORS、安全响应头、托管前端
│  ├─ config.py             配置（优先读 .env / 环境变量）
│  ├─ db.py                 MySQL 连接池封装
│  ├─ api/auth.py           注册 / 登录 / 退出 / 当前用户 接口
│  ├─ schema.sql            建库建表脚本
│  ├─ requirements.txt      Python 依赖
│  └─ .env.example          配置样例（复制成 .env 再改）
├─ front/                   前端（Vue 3 + Vue CLI）
│  ├─ vue.config.js         开发服务器 + /api 代理
│  └─ src/
│     ├─ components/        MyIndex.vue（首页）/ MyLogin.vue / MyReg.vue
│     ├─ api/index.js       Axios 实例（相对路径 + 带 Cookie）
│     ├─ auth.js            登录态（当前用户）
│     └─ router/index.js    路由 + 页面标题
├─ docs/                    项目说明书、简历素材、界面截图
└─ _archive/                历史版本与原始素材（不参与运行）
```

## 三、首次运行

### 1. 准备环境

- Node.js ≥ 18（本项目在 24 上验证）
- Python ≥ 3.10（本项目在 3.12 上验证）
- MySQL 8，且已启动

### 2. 装依赖

```powershell
# 后端
cd back
pip install -r requirements.txt

# 前端
cd ..\front
npm install
```

### 3. 配置数据库

```powershell
# 建库建表（会创建 user_acc 库和 users 表）
mysql -u root -p < back\schema.sql
```

然后把 `back\.env.example` 复制为 `back\.env`，按自己机器改：

```ini
SECRET_KEY=换成随机字符串
DB_HOST=127.0.0.1
DB_PORT=3306
DB_USER=root
DB_PASSWORD=你的 MySQL 密码
DB_NAME=user_acc
```

> `.env` 已在 `.gitignore` 里，不会提交到仓库。

## 四、两种启动方式

### 方式 A：开发模式（两个端口，改代码热更新）

```powershell
# 终端 1：后端 → http://localhost:5000
cd back
python main.py

# 终端 2：前端 → http://localhost:8080
cd front
npm run serve
```

浏览器打开 **http://localhost:8080**。前端把 `/api/*` 代理到后端 5000，所以不存在跨域问题。

### 方式 B：单端口（先打包，再由 Flask 托管整个网站）

```powershell
cd front
npm run build          # 产物在 front/dist

cd ..\back
python main.py
```

浏览器打开 **http://localhost:5000**，整个网站（页面 + 接口）都在这一个端口上。

## 五、接口一览

| 方法 | 路径 | 说明 | 成功 |
| --- | --- | --- | --- |
| GET | `/api/health` | 健康检查（含数据库连通性） | 200 |
| POST | `/api/register` | 注册，body `{username, password}` | 201 |
| POST | `/api/login` | 登录，写 Session Cookie | 200 |
| POST | `/api/logout` | 退出登录 | 200 |
| GET | `/api/me` | 当前登录用户（未登录返回 401） | 200 |

约定：业务错误统一返回 `{code, msg}` 且 HTTP 状态码同步（400 参数不合法 / 401 未登录 / 409 用户名已存在 / 500 服务器错误）。

## 六、常见问题

**Q1：为什么以前只能在 `localhost:5000` 打开？**
两处原因叠加：① 前端把接口地址写死成 `http://127.0.0.1:5000`、页面跳转写死成 `http://localhost:8080`；② Vue CLI 开发服务器默认只监听 `localhost`、Flask 默认也只绑 `127.0.0.1`。换成局域网 IP 或换台设备访问就会失败。现在前端改用相对路径 `/api`（由代理或同源转发），两端都监听 `0.0.0.0`，因此 `http://本机IP:8080`（开发）或 `http://本机IP:5000`（生产）都能打开。

**Q2：`/login` 直接打开 404？**
Vue Router 用了 history 模式，需要服务端把所有未知路径回退到 `index.html`。开发模式由 `vue.config.js` 的 `historyApiFallback` 负责，生产模式由 `back/app.py` 负责，两边都已配置。

**Q3：启动报数据库连接失败？**
先确认 MySQL 服务在跑（`Get-Service MySQL80`），再检查 `back\.env` 里的账号密码；`http://localhost:5000/api/health` 会告诉你数据库是 up 还是 down。

**Q4：端口被占用？**
`netstat -ano | findstr :5000` 找到 PID 后 `taskkill /PID <pid> /F`；或临时改端口 `$env:PORT=5001; python main.py`。

**Q5：`npm run build` 之后打开 5000 还是旧页面？**
浏览器缓存，强制刷新（Ctrl+F5）。

## 七、账号说明

数据库里原有的测试账号（aaa / bbb / qqq / www / eeeee）是早期留下的，密码不可知。可以直接用现成账号：

- 用户名 `demo`，密码 `demo123456`

也可以自己注册：用户名 3–32 位（字母、数字、下划线、中文），密码至少 6 位。

## 八、开发说明

- 后端按 `config / db / api / app` 分层，`create_app()` 工厂便于测试与切换配置。
- 所有 SQL 均为参数化查询；密码使用 Werkzeug 的 `generate_password_hash`（scrypt）存储。
- 登录态用 Flask Session（HttpOnly Cookie），前端不存 token。
- 生产模式由 Flask 直接托管 `front/dist`，因此单端口即可演示给面试官或同学。
