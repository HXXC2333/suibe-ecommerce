// router/index.js
import { createRouter, createWebHistory } from 'vue-router'
import MainPage from '@/components/MyIndex.vue'
import MyLogin from '@/components/MyLogin.vue'
import MyReg from '@/components/MyReg.vue'
import ProductList from '@/components/ProductList.vue'
import CartPage from '@/components/Cart.vue'

const routes = [{
    path: '/', redirect: '/index'
}, {
    path: '/index', component: MainPage, meta: {
        title: "主页"
    }
}, {
    path: '/products', component: ProductList, meta: {
        title: "商品"
    }
}, {
    path: '/cart', component: CartPage, meta: {
        title: "购物车"
    }
}, {
    path: '/login', component: MyLogin, meta: {
        title: "登录"
    }
}, {
    path: '/register', component: MyReg, meta: {
        title: "注册"
    }
}, {
    path: '/:pathMatch(.*)*', redirect: '/index'
}]

const router = createRouter({
    // BASE_URL 由 vue.config.js 的 publicPath 决定：本地是 /，部署到 GitHub Pages 子路径时是 /suibe-ecommerce/
    history: createWebHistory(process.env.BASE_URL), routes
})

router.afterEach((to) => {
    document.title = to.meta?.title ? `${to.meta.title} - SUIBE 电商平台` : 'SUIBE 电商平台'
})

export default router
