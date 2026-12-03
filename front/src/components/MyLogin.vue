<template>
  <div class="container is-fullhd">
    <div class="columns is-centered is-vcentered" style="min-height: 100vh;">
      <div class="column is-narrow">
        <form class="box login-box" @submit.prevent="LogFunc">
          <h1 class="title is-4">登录 SUIBE 电商平台</h1>
          <div class="field">
            <label class="label">用户名</label>
            <div class="control">
              <input
                  v-model.trim="logForm.username"
                  class="input"
                  placeholder="请输入用户名"
                  required
                  type="text"
              />
              <!-- 显示验证错误 -->
              <p v-if="errors.username" class="help is-danger">{{ errors.username }}</p>
            </div>
          </div>
          <div class="field">
            <label class="label">密码</label>
            <div class="control">
              <input
                  v-model="logForm.password"
                  class="input"
                  placeholder="请输入密码"
                  required
                  type="password"
              />
              <!-- 显示验证错误 -->
              <p v-if="errors.password" class="help is-danger">{{ errors.password }}</p>
            </div>
          </div>

          <button :disabled="submitting" class="button is-primary" type="submit">
            {{ submitting ? '登录中…' : '登录' }}
          </button>
          <p v-if="isDemo" class="help has-text-grey mt-3">
            演示账号：<b>demo</b> / <b>demo123456</b>（也可以自己注册一个）
          </p>
        </form>
        <div class="has-text-centered">
          <router-link class="has-text-info" to="/register"><p>还没有账户？点击注册！</p></router-link>
          <router-link class="has-text-grey" to="/index"><p>返回首页</p></router-link>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import {reactive, ref} from "vue";
import {ElMessage} from "element-plus";
import axios from "@/api/index";
import {useRoute, useRouter} from "vue-router";
import {loadMe} from "@/auth";
import {refreshCart} from "@/store/cart";
import {isDemo} from "@/api/demo";

const router = useRouter();
const route = useRoute();
const submitting = ref(false);
const logForm = reactive({
  username: '',
  password: ''
});

// 错误信息存储
const errors = reactive({
  username: '',
  password: ''
});

// 表单验证函数
const validateForm = () => {
  let isValid = true;

  // 重置错误信息
  errors.username = '';
  errors.password = '';

  if (!logForm.username) {
    errors.username = '用户名不能为空';
    isValid = false;
  }

  // 密码验证
  if (!logForm.password) {
    errors.password = '密码不能为空';
    isValid = false;
  } else if (logForm.password.length < 6) {
    errors.password = '密码至少6个字符';
    isValid = false;
  }

  return isValid;
};

// 修改为异步函数
const LogFunc = async () => {
  // 执行表单验证
  if (!validateForm()) return;

  submitting.value = true;
  try {
    // 使用await处理异步请求
    const response = await axios.post('/api/login', logForm);
    ElMessage.success(response.data.msg);
    logForm.username = '';
    logForm.password = '';
    await loadMe();
    await refreshCart();
    // 从购物车等页面跳过来时，登录后回到原来的位置
    const redirect = typeof route.query.redirect === 'string' ? route.query.redirect : '/index';
    await router.push(redirect.startsWith('/') ? redirect : '/index');
  } catch (error) {
    // 后端出错时会把原因放在 msg 里
    const errorMsg = error.response?.data?.msg || '登录失败，请稍后重试';
    ElMessage.error(errorMsg);
  } finally {
    submitting.value = false;
  }
};
</script>

<style scoped>
.login-box {
  min-width: 320px;
}
</style>
