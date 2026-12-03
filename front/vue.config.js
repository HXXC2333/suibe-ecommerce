const { defineConfig } = require('@vue/cli-service')

module.exports = defineConfig({
  transpileDependencies: true,
  // 部署到 GitHub Pages 这类子路径时，用 VUE_APP_PUBLIC_PATH 指定前缀（例如 /suibe-ecommerce/）
  publicPath: process.env.VUE_APP_PUBLIC_PATH || '/',
  // 打包后的页面标题（路由切换后由 router.afterEach 覆盖）
  chainWebpack: (config) => {
    config.plugin('html').tap((args) => {
      args[0].title = 'SUIBE 电商平台'
      return args
    })
  },
  devServer: {
    // 监听 0.0.0.0：手机 / 同一局域网的电脑用 http://<你的IP>:8080 也能打开
    host: '0.0.0.0',
    port: 8080,
    // Vue Router 使用 history 模式，刷新 /login 这类地址时回退到 index.html
    historyApiFallback: true,
    // 前端只请求 /api/...，由开发服务器转发到 Flask，避免写死 127.0.0.1:5000
    proxy: {
      '/api': {
        target: 'http://127.0.0.1:5000',
        changeOrigin: true
      }
    },
    client: {
      overlay: { errors: true, warnings: false }
    }
  }
})
