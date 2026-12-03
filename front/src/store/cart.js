// 购物车状态：后端是唯一数据源，这里只放一份内存镜像供导航栏徽标和各页面共用。
import { reactive } from 'vue'
import api from '@/api'

export const cart = reactive({
  items: [],
  totalQuantity: 0,
  totalAmount: 0,
  loading: false
})

function apply(data) {
  cart.items = data.items || []
  cart.totalQuantity = data.total_quantity || 0
  cart.totalAmount = data.total_amount || 0
}

export function resetCart() {
  apply({})
}

/** 从后端拉取最新购物车；未登录时静默清空。 */
export async function refreshCart() {
  cart.loading = true
  try {
    const { data } = await api.get('/api/cart')
    apply(data)
    return { ok: true, data }
  } catch (error) {
    if (error.response?.status === 401) {
      resetCart()
      return { ok: false, msg: '请先登录' }
    }
    return { ok: false, msg: error.response?.data?.msg || '购物车加载失败' }
  } finally {
    cart.loading = false
  }
}

async function mutate(request) {
  try {
    const { data } = await request()
    apply(data)
    return { ok: true, msg: data.msg || '操作成功' }
  } catch (error) {
    return { ok: false, msg: error.response?.data?.msg || '操作失败，请稍后再试' }
  }
}

export function addToCart(productId, quantity = 1) {
  return mutate(() => api.post('/api/cart', { product_id: productId, quantity }))
}

export function updateCartItem(itemId, quantity) {
  return mutate(() => api.put(`/api/cart/${itemId}`, { quantity }))
}

export function removeCartItem(itemId) {
  return mutate(() => api.delete(`/api/cart/${itemId}`))
}

export function clearCart() {
  return mutate(() => api.delete('/api/cart'))
}
