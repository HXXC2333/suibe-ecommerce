# front — SUIBE 电商平台前端

Vue 3 + Vue CLI 5 + Element Plus + Bulma。

完整说明（环境准备、后端启动、接口约定、常见问题）见仓库根目录的 [README.md](../README.md)。

## 常用命令

```powershell
npm install          # 首次安装依赖
npm run serve        # 开发模式，http://localhost:8080（/api 代理到 5000）
npm run build        # 生产构建，产物在 dist/，由 Flask 单端口托管
```

开发时需要同时启动后端：

```powershell
cd ..\back
python main.py
```
