<template>
  <!--导航栏1 start-->
  <nav aria-label="main navigation" class="navbar is-link" role="navigation">
    <div id="navbarBasicExample1" class="navbar-menu">
      <div class="navbar-start">
        <router-link class="navbar-item" to="/index">Home</router-link>

        <router-link class="navbar-item" to="/products">商品</router-link>

        <router-link class="navbar-item cart-link" to="/cart">
          购物车
          <span v-if="cart.totalQuantity" class="cart-badge">{{ cart.totalQuantity }}</span>
        </router-link>

        <div class="navbar-item has-dropdown is-hoverable">
          <a class="navbar-link">我</a>
          <div class="navbar-dropdown">
            <a class="navbar-item">个人信息</a>
            <a class="navbar-item is-selected">我的收藏</a>
            <router-link class="navbar-item" to="/cart">我的购物车</router-link>
            <a class="navbar-item">我的订单</a>
            <hr class="navbar-divider">
            <a class="navbar-item">Report an issue</a>
          </div>
        </div>

        <!-- 居中搜索框 -->
        <div class="navbar-center">
          <div class="search-container">
            <div class="control is-expanded">
              <input
                  v-model="keyword"
                  class="input"
                  placeholder="搜索商品..."
                  type="text"
                  @keyup.enter="submitSearch"
              />
            </div>
            <button class="button is-light search-btn" @click="submitSearch">搜索</button>
          </div>
        </div>
      </div>

      <div class="navbar-end">
        <div class="navbar-item">
          <div class="buttons">
            <!-- 登录后显示用户名和退出，未登录显示注册/登入 -->
            <template v-if="auth.user">
              <span class="navbar-item">你好，{{ auth.user.username }}</span>
              <button class="button is-light" @click="handleLogout">退出</button>
            </template>
            <template v-else>
              <router-link class="button is-primary" to="/register">
                <strong>注册</strong>
              </router-link>
              <router-link class="button is-light" to="/login">登入</router-link>
            </template>
          </div>
        </div>
      </div>
    </div>
  </nav>
  <!--导航栏1 end-->

  <!--导航栏2：分类 start-->
  <nav id="navbar2" aria-label="categories" class="navbar is-dark" role="navigation">
    <div id="navbarBasicExample2" class="navbar-menu">
      <div class="navbar-start">
        <a
            v-for="item in categories"
            :key="item"
            class="navbar-item"
            :class="{ 'is-active': item === activeCategory }"
            @click="goCategory(item)"
        >
          {{ item }}
        </a>
      </div>
    </div>
  </nav>
  <!--导航栏2 end-->
</template>

<script>
import { onMounted, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { auth, logout } from '@/auth'
import { cart, refreshCart, resetCart } from '@/store/cart'

const CATEGORIES = ['学习用品', '日用品', '衣服', '食品', '家具', '家电', '电脑', '鞋子', '手机']

export default {
  name: 'NavBar',
  setup() {
    const router = useRouter()
    const route = useRoute()
    const keyword = ref('')
    const categories = CATEGORIES
    const activeCategory = ref('')

    // 搜索框与地址栏保持同步：直接访问 /products?q=xx 时也能看到关键词
    watch(
      () => route.query,
      (query) => {
        keyword.value = query.q || ''
        activeCategory.value = query.category || ''
      },
      { immediate: true }
    )

    const submitSearch = () => {
      const q = keyword.value.trim()
      router.push({ path: '/products', query: q ? { q } : {} })
    }

    const goCategory = (category) => {
      router.push({ path: '/products', query: { category } })
    }

    const handleLogout = async () => {
      await logout()
      resetCart()
      router.push('/index')
    }

    onMounted(() => {
      if (auth.user) refreshCart()
    })

    return { auth, cart, keyword, categories, activeCategory, submitSearch, goCategory, handleLogout }
  }
}
</script>
