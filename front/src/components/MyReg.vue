<template>
  <div class="container is-fullhd">
    <div class="columns is-centered is-vcentered" style="min-height: 100vh;">
      <div class="column is-narrow">
        <form class="box register-box" @submit.prevent="RegFunc">
          <h1 class="title is-4">注册新账号</h1>
          <div class="field">
            <label class="label">用户名</label>
            <div class="control">
              <input
                  v-model.trim="regForm.username"
                  class="input"
                  placeholder="3-32 位，可用字母、数字、下划线、中文"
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
                  v-model="regForm.password"
                  class="input"
                  placeholder="至少 6 位"
                  required
                  type="password"
              />
              <!-- 显示验证错误 -->
              <p v-if="errors.password" class="help is-danger">{{ errors.password }}</p>
            </div>
          </div>
          <button :disabled="submitting" class="button is-primary" type="submit">
            {{ submitting ? '注册中…' : '注册' }}
          </button>
        </form>
        <div class="has-text-centered">
          <router-link class="has-text-info" to="/login"><p>已有账号？去登录</p></router-link>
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
import {useRouter} from "vue-router";

const router = useRouter();
const submitting = ref(false);
const regForm = reactive({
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

  if (!regForm.username) {
    errors.username = '用户名不能为空';
    isValid = false;
  } else if (regForm.username.length < 3) {
    errors.username = '用户名至少3个字符';
    isValid = false;
  }

  // 密码验证
  if (!regForm.password) {
    errors.password = '密码不能为空';
    isValid = false;
  } else if (regForm.password.length < 6) {
    errors.password = '密码至少6个字符';
    isValid = false;
  }

  return isValid;
};

// 修改为异步函数
const RegFunc = async () => {
  // 执行表单验证
  if (!validateForm()) return;

  submitting.value = true;
  try {
    // 使用await处理异步请求
    const response = await axios.post('/api/register', regForm);
    ElMessage.success(response.data.msg);
    regForm.username = '';
    regForm.password = '';
    await router.push('/login');
  } catch (error) {
    // 后端出错时会把原因放在 msg 里
    const errorMsg = error.response?.data?.msg || '注册失败，请稍后重试';
    ElMessage.error(errorMsg);
  } finally {
    submitting.value = false;
  }
};
</script>

<style scoped>
.register-box {
  min-width: 320px;
}
</style>
