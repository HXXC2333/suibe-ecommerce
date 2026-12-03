import { reactive } from 'vue'
import api from '@/api/index'

// 极简登录状态：全局共享，刷新页面后由 /api/me 恢复
export const auth = reactive({
  user: null,
  checked: false
})

export async function loadMe() {
  try {
    const { data } = await api.get('/api/me')
    auth.user = data.user
  } catch (error) {
    auth.user = null
  } finally {
    auth.checked = true
  }
}

export async function logout() {
  try {
    await api.post('/api/logout', {})
  } finally {
    auth.user = null
  }
}
