<template>
  <div class="dashboard-container">
    <el-row :gutter="20">
      <el-col :span="6">
        <el-card shadow="hover" class="kpi-card">
          <div class="kpi-title">今日销售额</div>
          <div class="kpi-value">¥ {{ stats.today_gmv?.toFixed(2) || '0.00' }}</div>
          <div class="kpi-bottom">总销售额：¥ {{ stats.total_gmv?.toFixed(2) || '0.00' }}</div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="kpi-card">
          <div class="kpi-title">今日订单数</div>
          <div class="kpi-value">{{ stats.today_orders || 0 }}</div>
          <div class="kpi-bottom">总订单数：{{ stats.total_orders || 0 }}</div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="kpi-card">
          <div class="kpi-title">待处理订单</div>
          <div class="kpi-value text-warning">
            {{ (stats.pending_orders || 0) + (stats.refund_applying_orders || 0) }}
          </div>
          <div class="kpi-bottom">待发货 {{ stats.pending_orders || 0 }} · 退款申请 {{ stats.refund_applying_orders || 0 }}</div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="kpi-card">
          <div class="kpi-title">总用户数</div>
          <div class="kpi-value text-success">{{ stats.total_users || 0 }}</div>
          <div class="kpi-bottom">平台累计注册用户</div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { getDashboardStats } from '@/api/dashboard'
import { ElMessage } from 'element-plus'

const stats = ref({})

const fetchStats = async () => {
  try {
    const res = await getDashboardStats()
    stats.value = res
  } catch (error) {
    ElMessage.error('获取看板数据失败')
  }
}

onMounted(() => {
  fetchStats()
})
</script>

<style scoped>
.dashboard-container {
  padding: 10px;
}
.kpi-card {
  height: 120px;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
}
.kpi-title {
  font-size: 14px;
  color: #909399;
}
.kpi-value {
  font-size: 28px;
  font-weight: bold;
  color: #303133;
  margin: 10px 0;
}
.kpi-bottom {
  font-size: 12px;
  color: #909399;
}
.text-warning {
  color: #e6a23c;
}
.text-success {
  color: #67c23a;
}
</style>