<template>
  <NavBar/>

  <div class="columns is-gapless"> <!-- 使用Bulma的列布局 -->

    <!--左侧图片 start-->
    <div class="column is-one-quarter"> <!-- 左侧盒子占1/4宽度 -->
      <div class="box custom-box1" style="background-color: #0b54dc" @click="router.push('/products')">门店页面</div>
      <div class="box custom-box2" @click="router.push('/products')">商品页面</div>
      <div class="box custom-box3" @click="router.push('/products')">限时秒杀</div>
      <div class="box custom-box4" @click="router.push('/products')">新品上架</div>
      <!--左侧图片 end-->

    </div>
    <div class="column"> <!-- 轮播图占剩余宽度 -->
      <div class="carousel-container">

        <!--轮播图start-->
        <div class="carousel-container">
          <div
              class="carousel-viewport"
              @mouseenter="pauseAutoPlay"
              @mouseleave="startAutoPlay"
          >
            <div
                class="carousel-list"
                :style="{ transform: `translateX(${-currentIndex * 100}%)` }"
            >
              <div
                  v-for="(slide, index) in slides"
                  :key="index"
                  class="carousel-slide"
              >
                <img
                    :src="slide.image"
                    :alt="slide.alt"
                    class="carousel-image"
                >
                <div class="slide-overlay">
                  <h2 class="slide-title">{{ slide.title }}</h2>
                  <p class="slide-description">{{ slide.description }}</p>
                </div>
              </div>
            </div>

            <div class="carousel-indicators">
              <button
                  v-for="(slide, index) in slides"
                  :key="index"
                  :class="{ active: currentIndex === index }"
                  @click="goToSlide(index)"
                  aria-label="跳转到幻灯片"
              />
            </div>

            <button
                class="carousel-btn prev"
                @click="prevSlide"
                aria-label="上一张"
            >
              &lt;
            </button>
            <button
                class="carousel-btn next"
                @click="nextSlide"
                aria-label="下一张"
            >
              &gt;
            </button>

          </div>
        </div>
        <!--轮播图 end-->

      </div>
    </div>
  </div>

  <!--猜你喜欢 start-->
  <div class="block likes">
    &nbsp;&nbsp;&nbsp;&nbsp;👍<strong>猜你喜欢</strong>.
    <p>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;精选好物推荐</p>
  </div>

  <div class="likes-grid">
    <div v-if="productsLoading" class="empty">商品加载中…</div>
    <div v-else-if="!products.length" class="empty">
      暂时没有商品数据
      <div><router-link class="button is-link is-light" to="/products">去商品页看看</router-link></div>
    </div>
    <div v-else class="p-grid">
      <div v-for="item in products" :key="item.id" class="p-card">
        <img :src="item.image" :alt="item.name" @click="openProduct(item)">
        <div class="p-body">
          <div class="p-name" @click="openProduct(item)">{{ item.name }}</div>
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
  <!--猜你喜欢 end-->
</template>

<script>
import { onBeforeUnmount, onMounted, ref } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import { ElMessage } from 'element-plus';
import NavBar from '@/components/NavBar.vue';
import { auth } from '@/auth';
import { addToCart } from '@/store/cart';
import api from '@/api';
import banner1 from '@/assets/img/banner-1.jpg';
import banner2 from '@/assets/img/banner-2.jpg';
import banner3 from '@/assets/img/banner-3.jpg';
import banner4 from '@/assets/img/banner-4.jpg';

export default {
  name: 'MyIndex',
  components: { NavBar },
  setup() {
    const router = useRouter();
    const route = useRoute();
    const currentIndex = ref(0);
    const timer = ref(null);
    const products = ref([]);
    const productsLoading = ref(false);

    const slides = ref([
      { image: banner1, alt: '湖面晚霞', title: '开学季', description: '学习用品 7 折起' },
      { image: banner2, alt: '山峰', title: '秋日出行', description: '鞋服轻装上新' },
      { image: banner3, alt: '森林', title: '家居焕新', description: '家具家电满 599 减 60' },
      { image: banner4, alt: '海滩', title: '数码好物', description: '电脑手机配件精选' }
    ]);
    // 跳转到指定幻灯片
    const goToSlide = (index) => {
      currentIndex.value = index;
    };
    // 上一张幻灯片
    const prevSlide = () => {
      currentIndex.value = currentIndex.value === 0
          ? slides.value.length - 1
          : currentIndex.value - 1;
    };
    // 下一张幻灯片
    const nextSlide = () => {
      currentIndex.value = currentIndex.value === slides.value.length - 1
          ? 0
          : currentIndex.value + 1;
    };
    // 开始自动播放
    const startAutoPlay = () => {
      if (timer.value) clearInterval(timer.value);
      timer.value = setInterval(() => {
        nextSlide();
      }, 5000);
    };
    // 暂停自动播放
    const pauseAutoPlay = () => {
      if (timer.value) clearInterval(timer.value);
    };

    // 首页推荐位：取商品表里最新的 10 个
    const fetchProducts = async () => {
      productsLoading.value = true;
      try {
        const { data } = await api.get('/api/products', { params: { limit: 10 } });
        products.value = data.items || [];
      } catch (error) {
        products.value = [];
      } finally {
        productsLoading.value = false;
      }
    };

    const openProduct = (item) => {
      router.push({ path: '/products', query: { category: item.category } });
    };

    const add = async (item) => {
      if (!auth.user) {
        ElMessage.warning('请先登录再加入购物车');
        router.push({ path: '/login', query: { redirect: route.fullPath } });
        return;
      }
      const result = await addToCart(item.id, 1);
      ElMessage[result.ok ? 'success' : 'error'](result.msg);
    };

    // 组件挂载时启动自动轮播并拉取推荐商品
    onMounted(() => {
      startAutoPlay();
      fetchProducts();
    });
    // 组件卸载前清除定时器
    onBeforeUnmount(() => {
      pauseAutoPlay();
    });

    return {
      router,
      auth,
      currentIndex,
      slides,
      products,
      productsLoading,
      prevSlide,
      nextSlide,
      goToSlide,
      startAutoPlay,
      pauseAutoPlay,
      openProduct,
      add
    };
  }
}
</script>

<style scoped>
.custom-box1,
.custom-box2 {
  cursor: pointer;
}
</style>
