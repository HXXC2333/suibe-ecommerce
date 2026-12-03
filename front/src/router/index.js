// router/index.js
import { createRouter, createWebHistory } from 'vue-router'
import MainPage from '@/components/MyIndex.vue'
import MyLogin from '@/components/MyLogin.vue'
import MyReg from '@/components/MyReg.vue'

const routes = [{
    path: '/', redirect: '/index'
}, {
    path: '/index', component: MainPage, meta: {
        title: "主页"
    }
}, {
    path: '/login', component: MyLogin, meta: {
        title: "登录"
    }
}, {
    path: '/register', component: MyReg, meta: {
        title: "注册"
    }
}]

const router = createRouter({
    history: createWebHistory(), routes
})

router.afterEach((to) => {
    document.title = to.meta?.title ? `${to.meta.title} - SUIBE 电商平台` : 'SUIBE 电商平台'
})

export default router
