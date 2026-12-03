<template>
  <NavBar/>

  <div class="page">
    <div class="page-head">
      <div>
        <h1 class="page-title">我的购物车</h1>
        <p class="page-sub">
          <template v-if="auth.user">共 {{ cart.totalQuantity }} 件商品</template>
          <template v-else>登录后可以查看并管理购物车</template>
        </p>
      </div>
      <button v-if="cart.items.length" class="link-danger" @click="handleClear">清空购物车</button>
    </div>

    <!-- 未登录 -->
    <div v-if="!auth.user" class="empty">
      登录后购物车会保存到账号里，换设备也能看到
      <div>
        <router-link class="button is-link" :to="{ path: '/login', query: { redirect: '/cart' } }">
          去登录
        </router-link>
      </div>
    </div>

    <!-- 已登录但购物车为空 -->
    <div v-else-if="!cart.items.length" class="empty">
      购物车还是空的
      <div>
        <router-link class="button is-link is-light" to="/products">去逛逛</router-link>
      </div>
    </div>

    <!-- 购物车内容 -->
    <div v-else class="cart-layout">
      <div class="cart-list">
        <div v-for="item in cart.items" :key="item.id" class="cart-row">
          <img :src="item.image" :alt="item.name">
          <div>
            <div class="cart-name">{{ item.name }}</div>
            <div class="cart-cat">{{ item.category }} · 单价 ¥{{ item.price.toFixed(2) }}</div>
          </div>
          <div class="stepper">
            <button :disabled="item.quantity <= 1 || pending" @click="changeQty(item, item.quantity - 1)">−</button>
            <span>{{ item.quantity }}</span>
            <button :disabled="item.quantity >= maxOf(item) || pending" @click="changeQty(item, item.quantity + 1)">+</button>
          </div>
          <div class="cart-sub">¥{{ item.subtotal.toFixed(2) }}</div>
          <button class="link-danger" :disabled="pending" @click="handleRemove(item)">删除</button>
        </div>
      </div>

      <aside class="cart-summary">
        <div class="summary-row">
          <span>商品件数</span><span>{{ cart.totalQuantity }} 件</span>
        </div>
        <div class="summary-row">
          <span>商品金额</span><span>¥{{ cart.totalAmount.toFixed(2) }}</span>
        </div>
        <div class="summary-row">
          <span>运费</span><span>免运费</span>
        </div>
        <div class="summary-total">
          <span>合计</span><strong>¥{{ cart.totalAmount.toFixed(2) }}</strong>
        </div>
        <div class="summary-actions">
          <button class="btn-primary-block" @click="checkout">去结算</button>
          <router-link class="btn-ghost-block" to="/products" style="text-align:center">继续购物</router-link>
        </div>
      </aside>
    </div>
  </div>
</template>

<script>
import { onMounted, ref, watch } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import NavBar from '@/components/NavBar.vue'
import { auth } from '@/auth'
import { cart, clearCart, refreshCart, removeCartItem, updateCartItem } from '@/store/cart'

export default {
  name: 'CartPage',
  components: { NavBar },
  setup() {
    const pending = ref(false)

    const maxOf = (item) => Math.min(item.stock, 99)

    const changeQty = async (item, quantity) => {
      pending.value = true
      const result = await updateCartItem(item.id, quantity)
      pending.value = false
      if (!result.ok) ElMessage.error(result.msg)
    }

    const handleRemove = async (item) => {
      pending.value = true
      const result = await removeCartItem(item.id)
      pending.value = false
      ElMessage[result.ok ? 'success' : 'error'](result.msg)
    }

    const handleClear = async () => {
      try {
        await ElMessageBox.confirm('确定要清空购物车吗？', '提示', {
          confirmButtonText: '清空', cancelButtonText: '取消', type: 'warning'
        })
      } catch (error) {
        return
      }
      pending.value = true
      const result = await clearCart()
      pending.value = false
      ElMessage[result.ok ? 'success' : 'error'](result.msg)
    }

    const checkout = () => {
      ElMessage.info('课程项目未接入支付，下单流程留作后续扩展')
    }

    onMounted(() => {
      if (auth.user) refreshCart()
    })

    watch(() => auth.user?.id, (id) => {
      if (id) refreshCart()
    })

    return { auth, cart, pending, maxOf, changeQty, handleRemove, handleClear, checkout }
  }
}
</script>
