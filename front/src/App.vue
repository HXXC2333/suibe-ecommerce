<template>
  <div id="app">
    <!-- 路由占位符 -->
    <router-view></router-view>
  </div>
</template>

<script>
import { onMounted } from 'vue'
import { loadMe } from '@/auth'

export default {
  name: 'App',
  setup() {
    // 页面刷新后向后端确认一次登录状态（cookie 有效则恢复用户名）
    onMounted(loadMe)
  }
}
</script>

<style>
#app {
  font-family: Avenir, Helvetica, Arial, sans-serif;
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
  text-align: center;
  color: #2c3e50;
  min-height: 100vh; /* 内容多时让 body 正常滚动，而不是在 #app 内部滚 */
}
</style>
