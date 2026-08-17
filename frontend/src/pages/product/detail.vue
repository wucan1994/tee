<template>
  <view class="detail-container">
    <view v-if="loading" class="loading">加载中...</view>
    <view v-else-if="!product" class="empty">商品不存在或已下架</view>
    <view v-else>
      <!-- 商品轮播图模拟 -->
      <view class="banner-placeholder">
        <text class="emoji">🍵</text>
      </view>
      
      <!-- 商品信息 -->
      <view class="info-section">
        <view class="price-row">
          <text class="price">¥{{ product.min_price || '0.00' }}</text>
        </view>
        <view class="title">{{ product.name }}</view>
        <view class="desc">{{ product.description || '精选好茶，用心泡制。' }}</view>
      </view>
      
      <!-- 商品详情 -->
      <view class="detail-section">
        <view class="section-title">商品详情</view>
        <view class="detail-content">
          <text>
            【产地】核心产区直供\n
            【采摘】明前采摘，鲜嫩持久\n
            【工艺】传统手工炒制，香气清高\n
            \n
            冲泡建议：\n
            1. 取茶 3-5g 投入玻璃杯\n
            2. 注入 85℃ 左右热水约 150ml\n
            3. 静待 1-2 分钟即可品饮
          </text>
        </view>
      </view>
      
      <!-- 底部操作栏 -->
      <view class="bottom-bar">
        <view class="icon-btn" @click="goToCart">
          <text class="icon">🛒</text>
          <text class="icon-text">购物车</text>
        </view>
        <view class="btn-group">
          <button class="add-cart-btn" @click="addToCart">加入购物车</button>
          <button class="buy-now-btn" @click="buyNow">立即购买</button>
        </view>
      </view>
    </view>
  </view>
</template>

<script setup>
import { ref } from 'vue'
import { onLoad } from '@dcloudio/uni-app'
import { getProductDetail } from '@/api/products'

const product = ref(null)
const loading = ref(true)

const fetchProduct = async (id) => {
  loading.value = true
  try {
    const res = await getProductDetail(id)
    product.value = res
  } catch (e) {
    uni.showToast({ title: '获取商品失败', icon: 'none' })
  } finally {
    loading.value = false
  }
}

const goToCart = () => {
  uni.switchTab({ url: '/pages/cart/index' })
}

const addToCart = () => {
  uni.showToast({ title: '已加入购物车', icon: 'success' })
}

const buyNow = () => {
  uni.showToast({ title: '功能开发中', icon: 'none' })
}

onLoad((options) => {
  if (options.id) {
    fetchProduct(options.id)
  } else {
    // 模拟数据用于本地测试
    product.value = { id: 1, name: '西湖龙井 特级', min_price: 268 }
    loading.value = false
  }
})
</script>

<style>
.detail-container {
  background: #f5f7fa;
  min-height: 100vh;
  padding-bottom: 120rpx;
}
.banner-placeholder {
  width: 100%;
  height: 750rpx;
  background: linear-gradient(135deg, #e8f4ec 0%, #c8e6d4 100%);
  display: flex;
  align-items: center;
  justify-content: center;
}
.emoji {
  font-size: 200rpx;
}
.info-section {
  background: #fff;
  padding: 30rpx;
  margin-bottom: 20rpx;
}
.price-row {
  margin-bottom: 16rpx;
}
.price {
  font-size: 48rpx;
  color: #e43d33;
  font-weight: bold;
}
.title {
  font-size: 36rpx;
  font-weight: bold;
  color: #333;
  margin-bottom: 10rpx;
}
.desc {
  font-size: 28rpx;
  color: #909399;
}
.detail-section {
  background: #fff;
  padding: 30rpx;
}
.section-title {
  font-size: 32rpx;
  font-weight: bold;
  margin-bottom: 20rpx;
  border-left: 8rpx solid #07c160;
  padding-left: 16rpx;
}
.detail-content {
  font-size: 28rpx;
  color: #666;
  line-height: 1.8;
}
.bottom-bar {
  position: fixed;
  bottom: 0;
  left: 0;
  right: 0;
  height: 100rpx;
  background: #fff;
  display: flex;
  align-items: center;
  padding: 0 30rpx;
  box-shadow: 0 -2rpx 10rpx rgba(0,0,0,0.05);
}
.icon-btn {
  display: flex;
  flex-direction: column;
  align-items: center;
  margin-right: 40rpx;
}
.icon {
  font-size: 40rpx;
}
.icon-text {
  font-size: 20rpx;
  color: #666;
}
.btn-group {
  flex: 1;
  display: flex;
  gap: 20rpx;
}
.add-cart-btn {
  flex: 1;
  height: 72rpx;
  line-height: 72rpx;
  border-radius: 36rpx;
  background: #ffb400;
  color: #fff;
  font-size: 28rpx;
}
.buy-now-btn {
  flex: 1;
  height: 72rpx;
  line-height: 72rpx;
  border-radius: 36rpx;
  background: #e43d33;
  color: #fff;
  font-size: 28rpx;
}
.loading, .empty {
  text-align: center;
  padding: 100rpx;
  color: #999;
}
</style>
