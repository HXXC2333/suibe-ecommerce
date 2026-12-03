<template>
  <nav aria-label="main navigation" class="navbar is-link" role="navigation">

    <div id="navbarBasicExample1" class="navbar-menu">

      <div class="navbar-start">
        <router-link class="navbar-item" to="/index">
          Home
        </router-link>
        <a class="navbar-item">
          购物车
        </a>
        <div class="navbar-item has-dropdown is-hoverable">
          <a class="navbar-link">
            我
          </a>
          <div class="navbar-dropdown">
            <a class="navbar-item">
              个人信息
            </a>
            <a class="navbar-item is-selected">
              我的收藏
            </a>
            <a class="navbar-item">
              我的订单
            </a>
            <hr class="navbar-divider">
            <a class="navbar-item">
              Report an issue
            </a>
          </div>
        </div>
        <!--  居中搜索框 -->
        <div class="navbar-center">

          <div class="search-container">
            <div class="control is-expanded">
              <input class="input" placeholder="搜索..." type="text"/>
            </div>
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
              <router-link class="button is-light" to="/login">
                登入
              </router-link>
            </template>
          </div>
        </div>
      </div>
    </div>
  </nav>
  <!--导航栏1 end-->

  <!--导航栏2 start-->
  <nav id="navbar2" aria-label="main navigation" class="navbar is-dark" role="navigation">
    <div id="navbarBasicExample2" class="navbar-menu">
      <div class="navbar-start">
        <a class="navbar-item">
          学习用品
        </a>
        <a class="navbar-item">
          日用品
        </a>
        <a class="navbar-item">
          衣服
        </a>
        <a class="navbar-item">
          食品
        </a>
        <a class="navbar-item">
          家具
        </a>
        <a class="navbar-item">
          家电
        </a>
        <a class="navbar-item">
          电脑
        </a>
        <a class="navbar-item">
          鞋子
        </a>
        <a class="navbar-item">
          手机
        </a>
      </div>
    </div>
  </nav>
  <!--导航栏2 end-->

  <div class="columns is-gapless"> <!-- 使用Bulma的列布局 -->

    <!--左侧图片 start-->
    <div class="column is-one-quarter"> <!-- 左侧盒子占1/4宽度 -->
      <div class="box custom-box1" style="background-color: #0b54dc">门店页面</div>
      <div class="box custom-box2">商品页面</div>
      <div class="box custom-box3">618促销活动</div>
      <div class="box custom-box4">XXX活动</div>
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

  <div class="goods">
    <div v-for="n in 5" :key="'row1-' + n" class="box" :class="'custom-box' + (4 + n)">
      <img :src="shoesImage" class="box-img" alt="商品图">
      <p>示例示例示例</p>
      <h>¥</h>
      <strong>1000.00</strong>
    </div>
  </div>

  <div class="goods">
    <div v-for="n in 5" :key="'row2-' + n" class="box" :class="'custom-box' + (4 + n)">
      <img :src="shoesImage" class="box-img" alt="商品图">
      <p>示例示例示例</p>
      <h>¥</h>
      <strong>1000.00</strong>
    </div>
  </div>
</template>

<script>
import { ref, onMounted, onBeforeUnmount } from 'vue';
import { useRouter } from 'vue-router';
import { auth, logout } from '@/auth';
import banner1 from '@/assets/img/banner-1.jpg';
import banner2 from '@/assets/img/banner-2.jpg';
import banner3 from '@/assets/img/banner-3.jpg';
import banner4 from '@/assets/img/banner-4.jpg';
import shoesImage from '@/assets/img/shoes.jpg';

export default {
  setup() {
    const router = useRouter();
    const currentIndex = ref(0);
    const timer = ref(null);

    const slides = ref([
      { image: banner1, alt: '湖面晚霞', title: '示例1', description: '描述' },
      { image: banner2, alt: '山峰', title: '示例2', description: '描述' },
      { image: banner3, alt: '森林', title: '示例3', description: '描述' },
      { image: banner4, alt: '海滩', title: '示例4', description: '描述' }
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
    const handleLogout = async () => {
      await logout();
      router.push('/index');
    };
    // 组件挂载时启动自动轮播
    onMounted(() => {
      startAutoPlay();
    });
    // 组件卸载前清除定时器
    onBeforeUnmount(() => {
      pauseAutoPlay();
    });
    return {
      auth,
      shoesImage,
      currentIndex,
      slides,
      prevSlide,
      nextSlide,
      goToSlide,
      startAutoPlay,
      pauseAutoPlay,
      handleLogout
    };
  }
}
</script>

<style>
@import "/src/components/css/style.css";
@import "/src/components/css/my-bulma-project.css";
@import "/src/components/css/viewport.css";
@import "/src/components/css/search_box.css";
</style>
