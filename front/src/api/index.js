import axios from "axios"

// baseURL 留空：请求 /api/... 会命中当前页面的域名/端口。
// 开发时由 vue.config.js 的 proxy 转发到 5000，生产时前端由 Flask 同一端口托管。
// 需要前后端分开部署时，设置环境变量 VUE_APP_API_BASE=http://后端地址:5000 即可。
const api = axios.create({
  baseURL: process.env.VUE_APP_API_BASE || "",
  timeout: 8000,
  withCredentials: true
})

export default api
