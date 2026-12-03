<template>
  <NavBar/>

  <div class="page">
    <div class="page-head">
      <div>
        <h1 class="page-title">{{ pageTitle }}</h1>
        <p class="page-sub">
          共 {{ total }} 件商品<template v-if="keyword">，关键词「{{ keyword }}」</template>
        </p>
      </div>
    </div>

    <!-- 分类筛选 -->
    <div class="chips">
      <button class="chip" :class="{ active: !activeCategory }" @click="pickCategory('')">全部</button>
      <button
          v-for="item in categories"
          :key="item.name"
          class="chip"
          :class="{ active: item.name === activeCategory }"
          @click="pickCategory(item.name)"
      >
        {{ item.name }}（{{ item.count }}）
      </button>
    </div>

    <div v-if="loading" class="empty">商品加载中…</div>

    <div v-else-if="loadError" class="empty">
      {{ loadError }}
      <div><button class="button is-link is-light" @click="fetchProducts">重新加载</button></div>
    </div>

    <div v-else-if="!items.length" class="empty">
      没有找到符合条件的商品
      <div><button class="button is-link is-light" @click="resetFilter">清空筛选</button></div>
    </div>

    <div v-else class="p-grid">
      <div v-for="item in items" :key="item.id" class="p-card">
        <img :src="item.image" :alt="item.name" @click="openDetail(item)">
        <div class="p-body">
          <div class="p-name" @click="openDetail(item)">{{ item.name }}</div>
          <div class="p-desc">{{ item.description }}</div>
          <div class="p-foot">
            <div class="p-price"><small>¥</small>{{ item.price.toFixed(2) }}</div>
            <button class="btn-add" :disabled="item.stock <= 0" @click="add(item)">
              {{ item.stock > 0 ? '加入购物车' : '已售罄' }}
            </button>
          </div>
        </div>
      </div>
    </div>
  </div>

  <!-- 商品详情弹窗 -->
  <el-dialog v-model="detailVisible" :title="detail ? detail.name : '商品详情'" width="480px">
    <div v-if="detail" class="detail">
      <img :src="detail.image" :alt="detail.name" class="detail-img">
      <div class="detail-info">
        <div class="detail-price"><small>¥</small>{{ detail.price.toFixed(2) }}</div>
        <div class="detail-desc">{{ detail.description }}</div>
        <div class="detail-stock">分类：{{ detail.category }} · 库存：{{ detail.stock }} 件</div>
        <div class="detail-qty">
          <span>数量</span>
          <div class="stepper">
            <button :disabled="detailQty <= 1" @click="detailQty--">−</button>
            <span>{{ detailQty }}</span>
            <button :disabled="detailQty >= maxQty" @click="detailQty++">+</button>
          </div>
        </div>
      </div>
    </div>
    <template #footer>
      <button class="button is-light" @click="detailVisible = false">关闭</button>
      <button class="button is-link" :disabled="!detail || detail.stock <= 0" @click="add(detail, detailQty)">
        加入购物车
      </button>
    </template>
  </el-dialog>
</template>

<script>
import { computed, onMounted, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import NavBar from '@/components/NavBar.vue'
import { auth } from '@/auth'
import { addToCart } from '@/store/cart'
import api from '@/api'

export default {
  name: 'ProductList',
  components: { NavBar },
  setup() {
    const route = useRoute()
    const router = useRouter()

    const items = ref([])
    const total = ref(0)
    const categories = ref([])
    const loading = ref(false)
    const loadError = ref('')
    const detailVisible = ref(false)
    const detail = ref(null)
    const detailQty = ref(1)

    const keyword = computed(() => route.query.q || '')
    const activeCategory = computed(() => route.query.category || '')
    const maxQty = computed(() => (detail.value ? Math.min(detail.value.stock, 99) : 1))

    const pageTitle = computed(() => {
      if (keyword.value) return `搜索「${keyword.value}」`
      if (activeCategory.value) return activeCategory.value
      return '全部商品'
    })

    const fetchProducts = async () => {
      loading.value = true
      loadError.value = ''
      try {
        const params = { limit: 50 }
        if (keyword.value) params.q = keyword.value
        if (activeCategory.value) params.category = activeCategory.value
        const { data } = await api.get('/api/products', { params })
        items.value = data.items || []
        total.value = data.total || 0
      } catch (error) {
        loadError.value = error.response?.data?.msg || '商品加载失败，请稍后重试'
      } finally {
        loading.value = false
      }
    }

    const fetchCategories = async () => {
      try {
        const { data } = await api.get('/api/products/categories')
        categories.value = data.items || []
      } catch (error) {
        categories.value = []
      }
    }

    const pickCategory = (category) => {
      const query = { ...route.query }
      if (category) query.category = category
      else delete query.category
      router.push({ path: '/products', query })
    }

    const resetFilter = () => router.push({ path: '/products' })

    const openDetail = (item) => {
      detail.value = item
      detailQty.value = 1
      detailVisible.value = true
    }

    const add = async (item, quantity = 1) => {
      if (!item) return
      if (!auth.user) {
        ElMessage.warning('请先登录再加入购物车')
        router.push({ path: '/login', query: { redirect: route.fullPath } })
        return
      }
      const result = await addToCart(item.id, quantity)
      if (result.ok) {
        ElMessage.success(result.msg)
        if (detailVisible.value) detailVisible.value = false
      } else {
        ElMessage.error(result.msg)
      }
    }

    onMounted(() => {
      fetchProducts()
      fetchCategories()
    })

    // 地址栏的筛选条件变化时重新请求（浏览器前进/后退也能同步）
    watch(() => [route.query.q, route.query.category], fetchProducts)

    return {
      items, total, categories, loading, loadError,
      keyword, activeCategory, pageTitle, maxQty,
      detailVisible, detail, detailQty,
      fetchProducts, pickCategory, resetFilter, openDetail, add
    }
  }
}
</script>

<style scoped>
.detail {
  display: flex;
  gap: 16px;
}

.detail-img {
  width: 160px;
  height: 160px;
  border-radius: 10px;
  object-fit: cover;
}

.detail-info {
  display: flex;
  flex-direction: column;
  gap: 10px;
  flex: 1;
  text-align: left;
}

.detail-price {
  color: #e11d48;
  font-size: 24px;
  font-weight: 700;
}

.detail-price small {
  font-size: 13px;
  font-weight: 400;
}

.detail-desc {
  color: #4b5563;
  font-size: 14px;
  line-height: 1.6;
}

.detail-stock {
  color: #9ca3af;
  font-size: 13px;
}

.detail-qty {
  display: flex;
  align-items: center;
  gap: 12px;
  font-size: 14px;
  color: #374151;
}
</style>
