<template>
  <div class="orders-container">
    <div class="page-header">
      <div class="page-title">订单管理</div>
    </div>

    <!-- 筛选栏 -->
    <el-card class="filter-bar" shadow="never">
      <el-form :inline="true" :model="filterForm">
        <el-form-item label="订单号">
          <el-input v-model="filterForm.order_no" placeholder="输入订单号查询" clearable />
        </el-form-item>
        <el-form-item label="订单状态">
          <el-select v-model="filterForm.status" placeholder="全部状态" clearable>
            <el-option label="待付款" value="pending" />
            <el-option label="待发货" value="paid" />
            <el-option label="已发货" value="shipped" />
            <el-option label="已完成" value="completed" />
            <el-option label="已取消" value="cancelled" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="fetchOrders">查询</el-button>
          <el-button @click="resetFilter">重置</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 订单列表 -->
    <el-card shadow="never" class="table-card">
      <el-table :data="orders" style="width: 100%" v-loading="loading">
        <el-table-column prop="order_no" label="订单号" width="180" />
        <el-table-column label="商品信息" min-width="200">
          <template #default="{ row }">
            <div v-for="item in row.items || []" :key="item.id" class="order-item">
              <span class="item-name">{{ item.product_name || '测试商品' }}</span>
              <span class="item-qty">x{{ item.quantity }}</span>
            </div>
            <div v-if="!row.items || row.items.length === 0" class="order-item">
              示例商品组合 x 1
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="total_amount" label="订单金额" width="120">
          <template #default="{ row }">
            <span class="amount">¥{{ row.total_amount || '0.00' }}</span>
          </template>
        </el-table-column>
        <el-table-column label="订单状态" width="100">
          <template #default="{ row }">
            <el-tag :type="getStatusType(row.status)">{{ getStatusLabel(row.status) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="下单时间" width="180">
          <template #default="{ row }">
            {{ formatDate(row.created_at) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="150" fixed="right">
          <template #default="{ row }">
            <el-button link type="primary" size="small">查看详情</el-button>
            <el-button v-if="row.status === 'paid'" link type="success" size="small">发货</el-button>
          </template>
        </el-table-column>
      </el-table>

      <div class="pagination-wrap">
        <el-pagination
          v-model:current-page="page"
          v-model:page-size="pageSize"
          :page-sizes="[10, 20, 50]"
          layout="total, sizes, prev, pager, next"
          :total="total"
          @size-change="fetchOrders"
          @current-change="fetchOrders"
        />
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { getOrders, shipOrder, approveRefund, rejectRefund } from '@/api/orders'
import { ElMessage, ElMessageBox } from 'element-plus'

const filterForm = ref({ order_no: '', status: '' })
const orders = ref([])
const loading = ref(false)
const total = ref(0)
const page = ref(1)
const pageSize = ref(10)

const fetchOrders = async () => {
  loading.value = true
  try {
    const res = await getOrders({ page: page.value, page_size: pageSize.value, ...filterForm.value })
    orders.value = res.items || res
    total.value = res.total || res.length || 0
  } catch (e) {
    ElMessage.error('获取订单列表失败')
  } finally {
    loading.value = false
  }
}

const handleShip = async (row) => {
  try {
    await ElMessageBox.confirm('确认发货吗?', '提示', { type: 'info' })
    await shipOrder(row.order_no, { company_code: 'YTO', company_name: '圆通速递', tracking_no: 'YT1234567890' })
    ElMessage.success('发货成功')
    fetchOrders()
  } catch (e) {}
}

const resetFilter = () => {
  filterForm.value = { order_no: '', status: '' }
  page.value = 1
  fetchOrders()
}

const getStatusLabel = (status) => {
  const map = {
    pending: '待付款',
    paid: '待发货',
    shipped: '已发货',
    completed: '已完成',
    cancelled: '已取消',
    refund_applying: '退款申请中'
  }
  return map[status] || '未知状态'
}

const getStatusType = (status) => {
  const map = {
    pending: 'info',
    paid: 'warning',
    shipped: 'primary',
    completed: 'success',
    cancelled: 'info',
    refund_applying: 'danger'
  }
  return map[status] || ''
}

const formatDate = (dateStr) => {
  if (!dateStr) return '-'
  const d = new Date(dateStr)
  return `${d.getFullYear()}-${String(d.getMonth()+1).padStart(2,'0')}-${String(d.getDate()).padStart(2,'0')} ${String(d.getHours()).padStart(2,'0')}:${String(d.getMinutes()).padStart(2,'0')}`
}

onMounted(() => {
  fetchOrders()
})
</script>

<style scoped>
.orders-container {
  padding: 10px;
}
.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}
.page-title {
  font-size: 20px;
  font-weight: bold;
}
.filter-bar {
  margin-bottom: 20px;
}
.amount {
  color: #f56c6c;
  font-weight: bold;
}
.order-item {
  font-size: 13px;
  color: #606266;
  margin-bottom: 4px;
}
.item-qty {
  color: #909399;
  margin-left: 8px;
}
.pagination-wrap {
  margin-top: 20px;
  display: flex;
  justify-content: flex-end;
}
</style>
