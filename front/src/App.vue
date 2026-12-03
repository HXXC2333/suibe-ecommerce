<template>
  <div id="app">
    <!-- 路由占位符 -->
    <router-view></router-view>
  </div>
</template>

<script>
import { onMounted } from 'vue'
import { auth, loadMe } from '@/auth'
import { refreshCart } from '@/store/cart'

export default {
  name: 'App',
  setup() {
    // 页面刷新后向后端确认一次登录状态（cookie 有效则恢复用户名）
    onMounted(async () => {
      await loadMe()
      // 登录态确认后再拉购物车，避免未登录时白白发一次 401 请求
      if (auth.user) refreshCart()
    })
  }
}
</script>

<style>
@import "/src/components/css/style.css";
@import "/src/components/css/my-bulma-project.css";
@import "/src/components/css/viewport.css";
@import "/src/components/css/search_box.css";
@import "/src/components/css/pages.css";

#app {
  font-family: Avenir, Helvetica, Arial, sans-serif;
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
  text-align: center;
  color: #2c3e50;
  min-height: 100vh; /* 内容多时让 body 正常滚动，而不是在 #app 内部滚 */
}
</style>
