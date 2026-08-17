<template>
  <view class="profile-container">
    <view class="user-header">
      <view class="avatar-wrap">
        <text class="avatar-icon">👤</text>
      </view>
      <view class="user-info">
        <view class="nickname">微信用户</view>
        <view class="phone">138****8000</view>
      </view>
    </view>
    
    <view class="order-section">
      <view class="section-header" @click="goToOrderList('all')">
        <text class="title">我的订单</text>
        <text class="more">全部订单 ></text>
      </view>
      <view class="order-navs">
        <view class="nav-item" @click="goToOrderList('pending')">
          <text class="nav-icon">💳</text>
          <text class="nav-text">待付款</text>
        </view>
        <view class="nav-item" @click="goToOrderList('paid')">
          <text class="nav-icon">📦</text>
          <text class="nav-text">待发货</text>
        </view>
        <view class="nav-item" @click="goToOrderList('shipped')">
          <text class="nav-icon">🚚</text>
          <text class="nav-text">待收货</text>
        </view>
        <view class="nav-item" @click="goToOrderList('refund')">
          <text class="nav-icon">💰</text>
          <text class="nav-text">退款/售后</text>
        </view>
      </view>
    </view>
    
    <view class="menu-list">
      <view class="menu-item">
        <text class="menu-icon">📍</text>
        <text class="menu-text">地址管理</text>
        <text class="menu-arrow">></text>
      </view>
      <view class="menu-item">
        <text class="menu-icon">🎧</text>
        <text class="menu-text">联系客服</text>
        <text class="menu-arrow">></text>
      </view>
      <view class="menu-item">
        <text class="menu-icon">ℹ️</text>
        <text class="menu-text">关于我们</text>
        <text class="menu-arrow">></text>
      </view>
    </view>
  </view>
</template>

<script setup>
const goToOrderList = (type) => {
  uni.showToast({ title: `查看订单：${type}`, icon: 'none' })
}
</script>

<style>
.profile-container {
  background: #f5f7fa;
  min-height: 100vh;
}
.user-header {
  background: linear-gradient(135deg, #07c160 0%, #05a050 100%);
  padding: 60rpx 40rpx;
  display: flex;
  align-items: center;
  color: #fff;
}
.avatar-wrap {
  width: 120rpx;
  height: 120rpx;
  background: rgba(255,255,255,0.2);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 60rpx;
  margin-right: 30rpx;
}
.nickname {
  font-size: 36rpx;
  font-weight: bold;
  margin-bottom: 10rpx;
}
.phone {
  font-size: 24rpx;
  opacity: 0.8;
}
.order-section {
  background: #fff;
  margin: 20rpx;
  border-radius: 16rpx;
  padding: 20rpx 0;
}
.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 10rpx 30rpx 20rpx;
  border-bottom: 1rpx solid #f0f0f0;
}
.title {
  font-size: 30rpx;
  font-weight: bold;
  color: #333;
}
.more {
  font-size: 24rpx;
  color: #999;
}
.order-navs {
  display: flex;
  padding-top: 20rpx;
}
.nav-item {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
}
.nav-icon {
  font-size: 50rpx;
  margin-bottom: 10rpx;
}
.nav-text {
  font-size: 24rpx;
  color: #666;
}
.menu-list {
  background: #fff;
  margin: 20rpx;
  border-radius: 16rpx;
}
.menu-item {
  display: flex;
  align-items: center;
  padding: 30rpx;
  border-bottom: 1rpx solid #f0f0f0;
}
.menu-item:last-child {
  border-bottom: none;
}
.menu-icon {
  font-size: 40rpx;
  margin-right: 20rpx;
}
.menu-text {
  flex: 1;
  font-size: 28rpx;
  color: #333;
}
.menu-arrow {
  color: #c0c4cc;
}
</style>
