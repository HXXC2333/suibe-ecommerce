<template>
  <div id="app">
    <!-- 路由占位符 -->
    <router-view></router-view>

    <!-- 演示模式提示：GitHub Pages 上跑的是纯前端假数据版 -->
    <div v-if="isDemo" class="demo-flag">演示模式 · 数据只保存在本机浏览器，刷新会重置</div>
  </div>
</template>

<script>
import { onMounted } from 'vue'
import { auth, loadMe } from '@/auth'
import { refreshCart } from '@/store/cart'
import { isDemo } from '@/api/demo'

export default {
  name: 'App',
  setup() {
    // 页面刷新后向后端确认一次登录状态（cookie 有效则恢复用户名）
    onMounted(async () => {
      await loadMe()
      // 登录态确认后再拉购物车，避免未登录时白白发一次 401 请求
      if (auth.user) refreshCart()
    })
    return { isDemo }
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

.demo-flag {
  position: fixed;
  left: 16px;
  bottom: 16px;
  z-index: 9999;
  padding: 8px 14px;
  border-radius: 999px;
  background: rgba(15, 23, 42, 0.88);
  color: #fff;
  font-size: 12px;
  letter-spacing: 0.02em;
  box-shadow: 0 6px 18px rgba(15, 23, 42, 0.25);
  pointer-events: none;
}
</style>
