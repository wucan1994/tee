<template>
  <view class="cart-container">
    <view v-if="cartList.length === 0" class="empty">
      <text class="empty-icon">🛒</text>
      <text class="empty-text">购物车还是空的</text>
      <button class="go-shop-btn" @click="goToHome">去逛逛</button>
    </view>
    
    <view v-else>
      <view class="cart-list">
        <view v-for="(item, index) in cartList" :key="index" class="cart-item">
          <checkbox class="checkbox" :checked="item.checked" color="#07c160" @click="toggleCheck(index)" />
          <view class="item-img">{{ item.icon || '🍵' }}</view>
          <view class="item-info">
            <view class="item-name">{{ item.name }}</view>
            <view class="item-spec">{{ item.spec }}</view>
            <view class="item-bottom">
              <text class="item-price">¥{{ item.price }}</text>
              <view class="num-ctrl">
                <text class="num-btn" @click="updateNum(index, -1)">-</text>
                <text class="num-val">{{ item.num }}</text>
                <text class="num-btn" @click="updateNum(index, 1)">+</text>
              </view>
            </view>
          </view>
        </view>
      </view>
      
      <view class="settle-bar">
        <label class="check-all" @click="toggleAll">
          <checkbox :checked="isAllChecked" color="#07c160" />全选
        </label>
        <view class="total-info">
          <text>合计：</text>
          <text class="total-price">¥{{ totalPrice }}</text>
        </view>
        <button class="settle-btn" :disabled="checkedCount === 0" @click="goToCheckout">
          结算({{ checkedCount }})
        </button>
      </view>
    </view>
  </view>
</template>

<script setup>
import { ref, computed } from 'vue'

// 模拟购物车数据
const cartList = ref([
  { id: 1, name: '西湖龙井 特级', spec: '50g · 简装', price: 268, num: 1, checked: true, icon: '🍵' },
  { id: 2, name: '武夷岩茶 大红袍', spec: '100g · 礼盒装', price: 388, num: 2, checked: true, icon: '🍂' }
])

const isAllChecked = computed(() => {
  return cartList.value.length > 0 && cartList.value.every(item => item.checked)
})

const checkedCount = computed(() => {
  return cartList.value.filter(item => item.checked).reduce((sum, item) => sum + item.num, 0)
})

const totalPrice = computed(() => {
  let total = 0
  cartList.value.forEach(item => {
    if (item.checked) {
      total += item.price * item.num
    }
  })
  return total.toFixed(2)
})

const toggleCheck = (index) => {
  cartList.value[index].checked = !cartList.value[index].checked
}

const toggleAll = () => {
  const targetStatus = !isAllChecked.value
  cartList.value.forEach(item => {
    item.checked = targetStatus
  })
}

const updateNum = (index, delta) => {
  const item = cartList.value[index]
  if (item.num + delta < 1) return
  item.num += delta
}

const goToHome = () => {
  uni.switchTab({ url: '/pages/index/index' })
}

const goToCheckout = () => {
  uni.showToast({ title: '去结算', icon: 'none' })
}
</script>

<style>
.cart-container {
  background: #f5f7fa;
  min-height: 100vh;
  padding-bottom: 120rpx;
}
.empty {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding-top: 200rpx;
}
.empty-icon {
  font-size: 100rpx;
  color: #c0c4cc;
}
.empty-text {
  color: #909399;
  font-size: 28rpx;
  margin: 20rpx 0 40rpx;
}
.go-shop-btn {
  width: 240rpx;
  height: 72rpx;
  line-height: 72rpx;
  border-radius: 36rpx;
  border: 1rpx solid #07c160;
  color: #07c160;
  background: transparent;
  font-size: 28rpx;
}
.cart-list {
  padding: 20rpx;
}
.cart-item {
  display: flex;
  align-items: center;
  background: #fff;
  padding: 20rpx;
  border-radius: 16rpx;
  margin-bottom: 20rpx;
}
.checkbox {
  transform: scale(0.8);
}
.item-img {
  width: 160rpx;
  height: 160rpx;
  background: #f0f2f5;
  border-radius: 8rpx;
  margin: 0 20rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 80rpx;
}
.item-info {
  flex: 1;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  height: 160rpx;
}
.item-name {
  font-size: 28rpx;
  color: #333;
  font-weight: bold;
}
.item-spec {
  font-size: 24rpx;
  color: #999;
}
.item-bottom {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.item-price {
  color: #e43d33;
  font-size: 32rpx;
  font-weight: bold;
}
.num-ctrl {
  display: flex;
  align-items: center;
}
.num-btn {
  width: 48rpx;
  height: 48rpx;
  line-height: 44rpx;
  text-align: center;
  background: #f5f7fa;
  font-size: 32rpx;
  border-radius: 4rpx;
}
.num-val {
  width: 60rpx;
  text-align: center;
  font-size: 28rpx;
}
.settle-bar {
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
  /* TODO: tabbar 高度适配 */
  bottom: 100rpx;
}
.check-all {
  font-size: 28rpx;
  display: flex;
  align-items: center;
}
.total-info {
  margin-left: auto;
  margin-right: 20rpx;
  font-size: 28rpx;
}
.total-price {
  color: #e43d33;
  font-weight: bold;
  font-size: 36rpx;
}
.settle-btn {
  width: 200rpx;
  height: 72rpx;
  line-height: 72rpx;
  border-radius: 36rpx;
  background: #e43d33;
  color: #fff;
  font-size: 28rpx;
  margin: 0;
}
.settle-btn[disabled] {
  background: #fbc4c0;
  color: #fff;
}
</style>
