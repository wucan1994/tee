<template>
  <view class="home-container">
    <view class="header">
      <text class="title">心悟茶</text>
      <text class="subtitle">匠心制茶 · 三十年传承</text>
    </view>

    <view class="section-title">今日推荐</view>
    
    <view v-if="loading" class="loading">加载中...</view>
    
    <view v-else class="product-grid">
      <view 
        v-for="item in products" 
        :key="item.id" 
        class="product-card"
        @click="goToDetail(item.id)"
      >
        <view class="product-img-placeholder">🍵</view>
        <view class="product-info">
          <view class="product-name">{{ item.name }}</view>
          <view class="product-spec">{{ item.description || '精选好茶' }}</view>
          <view class="product-bottom">
            <text class="product-price">¥{{ item.min_price || '0.00' }}</text>
            <button class="add-btn" @click.stop="addToCart(item)">+</button>
          </view>
        </view>
      </view>
    </view>
    
    <view v-if="!loading && products.length === 0" class="empty">
      暂无推荐商品
    </view>
  </view>
</template>

<script setup>
import { ref } from 'vue'
import { onLoad } from '@dcloudio/uni-app'
import { getProducts } from '@/api/products'

const products = ref([])
const loading = ref(true)

const fetchProducts = async () => {
  loading.value = true
  try {
    const res = await getProducts({ page: 1, page_size: 10 })
    products.value = res.items || res
  } catch (error) {
    console.error('Fetch products error:', error)
  } finally {
    loading.value = false
  }
}

const goToDetail = (id) => {
  uni.navigateTo({
    url: `/pages/product/detail?id=${id}`
  })
}

const addToCart = (item) => {
  uni.showToast({
    title: '已加入购物车',
    icon: 'success'
  })
}

onLoad(() => {
  fetchProducts()
})
</script>

<style>
.home-container {
  padding: 20rpx;
  background-color: #f5f7fa;
  min-height: 100vh;
}
.header {
  text-align: center;
  padding: 40rpx 0;
}
.title {
  font-size: 48rpx;
  font-weight: bold;
  color: #2c3e50;
  display: block;
}
.subtitle {
  font-size: 24rpx;
  color: #7f8c8d;
  margin-top: 10rpx;
  display: block;
}
.section-title {
  font-size: 32rpx;
  font-weight: bold;
  margin-bottom: 20rpx;
}
.product-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 20rpx;
}
.product-card {
  background: #fff;
  border-radius: 16rpx;
  overflow: hidden;
  box-shadow: 0 4rpx 12rpx rgba(0,0,0,0.05);
}
.product-img-placeholder {
  height: 240rpx;
  background: linear-gradient(135deg, #e8f4ec 0%, #c8e6d4 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 80rpx;
}
.product-info {
  padding: 16rpx;
}
.product-name {
  font-size: 28rpx;
  font-weight: bold;
  margin-bottom: 8rpx;
}
.product-spec {
  font-size: 24rpx;
  color: #909399;
  margin-bottom: 16rpx;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.product-bottom {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.product-price {
  color: #e43d33;
  font-size: 32rpx;
  font-weight: bold;
}
.add-btn {
  margin: 0;
  padding: 0;
  width: 48rpx;
  height: 48rpx;
  line-height: 44rpx;
  text-align: center;
  background: #e43d33;
  color: #fff;
  border-radius: 50%;
  font-size: 32rpx;
}
.loading, .empty {
  text-align: center;
  padding: 40rpx;
  color: #909399;
}
</style>
