<template>
  <div class="products-container">
    <div class="page-header">
      <div class="page-title">商品管理</div>
      <el-button type="primary" @click="openModal()">+ 新增商品</el-button>
    </div>

    <!-- 筛选栏 -->
    <el-card class="filter-bar" shadow="never">
      <el-form :inline="true" :model="filterForm">
        <el-form-item label="搜索">
          <el-input v-model="filterForm.keyword" placeholder="商品名称 / SKU" clearable />
        </el-form-item>
        <el-form-item label="分类">
          <el-select v-model="filterForm.category" placeholder="全部分类" clearable>
            <el-option v-for="cat in categories" :key="cat.id" :label="cat.name" :value="cat.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="状态">
          <el-select v-model="filterForm.status" placeholder="全部状态" clearable>
            <el-option label="已上架" value="1" />
            <el-option label="已下架" value="0" />
            <el-option label="库存不足" value="2" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="fetchProducts">查询</el-button>
          <el-button @click="resetFilter">重置</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 表格 -->
    <el-card shadow="never" class="table-card">
      <template #header>
        <div class="table-toolbar">
          <div>
            <el-button type="danger" plain size="small">批量删除</el-button>
            <el-button size="small">批量上架</el-button>
            <el-button size="small">批量下架</el-button>
          </div>
          <div class="table-info">共 {{ total }} 件商品 &nbsp;|&nbsp; 已选 {{ selectedIds.length }} 件</div>
        </div>
      </template>

      <el-table :data="products" style="width: 100%" @selection-change="handleSelectionChange" v-loading="loading">
        <el-table-column type="selection" width="55" />
        <el-table-column label="商品信息" min-width="200">
          <template #default="{ row }">
            <div class="product-cell">
              <div class="product-thumb">{{ row.id % 2 === 0 ? '🍵' : '🍃' }}</div>
              <div>
                <div class="product-name-cell">{{ row.name }}</div>
                <div class="product-sku">{{ row.description || '暂无描述' }}</div>
              </div>
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="category_id" label="分类" width="100">
          <template #default="{ row }">{{ getCategoryName(row.category_id) }}</template>
        </el-table-column>
        <el-table-column label="价格" width="120">
          <template #default="{ row }">¥{{ row.min_price || '0.00' }}</template>
        </el-table-column>
        <el-table-column label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="row.status === 'on_sale' ? 'success' : 'info'">{{ row.status === 'on_sale' ? '已上架' : '已下架' }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="220" fixed="right">
          <template #default="{ row }">
            <el-button link type="primary" size="small" @click="openModal(row)">编辑</el-button>
            <el-button link type="warning" size="small" @click="toggleStatus(row)">
              {{ row.status === 'on_sale' ? '下架' : '上架' }}
            </el-button>
            <el-button link type="danger" size="small" @click="handleDelete(row)">删除</el-button>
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
          @size-change="fetchProducts"
          @current-change="fetchProducts"
        />
      </div>
    </el-card>

    <!-- 弹窗 -->
    <el-dialog v-model="dialogVisible" :title="form.id ? '编辑商品' : '新增商品'" width="700px">
      <el-form :model="form" label-width="100px" ref="formRef">
        <el-form-item label="商品名称" prop="name" required>
          <el-input v-model="form.name" placeholder="请输入商品名称" />
        </el-form-item>
        <el-form-item label="商品分类">
          <el-select v-model="form.category_id" style="width: 100%">
            <el-option v-for="cat in categories" :key="cat.id" :label="cat.name" :value="cat.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="主图 URL" prop="cover_image">
          <el-input v-model="form.cover_image" placeholder="请输入图片链接" />
        </el-form-item>
        <el-form-item label="商品简介">
          <el-input v-model="form.description" type="textarea" />
        </el-form-item>
      </el-form>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="dialogVisible = false">取消</el-button>
          <el-button type="primary" @click="submitForm">确认</el-button>
        </span>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { getProducts, updateProductStatus, deleteProduct, createProduct, updateProduct } from '@/api/products'
import { ElMessage, ElMessageBox } from 'element-plus'

const filterForm = ref({ keyword: '', category: '', status: '' })
const products = ref([])
const loading = ref(false)
const total = ref(0)
const page = ref(1)
const pageSize = ref(10)
const selectedIds = ref([])

const dialogVisible = ref(false)
const formRef = ref(null)
const form = ref({ id: null, name: '', description: '', category_id: 1, min_price: 0 })

const fetchProducts = async () => {
  loading.value = true
  try {
    const res = await getProducts({ page: page.value, page_size: pageSize.value, ...filterForm.value })
    products.value = res.items || res
    total.value = res.total || res.length || 0
  } catch (e) {
    ElMessage.error('获取商品列表失败')
  } finally {
    loading.value = false
  }
}

const getCategoryName = (id) => {
  const map = { 1: '绿茶', 2: '红茶', 3: '乌龙茶' }
  return map[id] || '默认分类'
}

const handleSelectionChange = (val) => {
  selectedIds.value = val.map(v => v.id)
}

const resetFilter = () => {
  filterForm.value = { keyword: '', category: '', status: '' }
  page.value = 1
  fetchProducts()
}

const openModal = (row) => {
  if (row) {
    form.value = { ...row }
  } else {
    form.value = { id: null, name: '', description: '', category_id: 1, min_price: 0, cover_image: '', status: 'off_sale', sort: 0, skus: [], image_urls: [] }
  }
  dialogVisible.value = true
}

const submitForm = async () => {
  try {
    if (form.value.id) {
      await updateProduct(form.value.id, form.value)
      ElMessage.success('更新成功')
    } else {
      await createProduct(form.value)
      ElMessage.success('新增成功')
    }
    dialogVisible.value = false
    fetchProducts()
  } catch(e) {
    ElMessage.error('操作失败')
  }
}

const toggleStatus = async (row) => {
  try {
    const newStatus = row.status === 'on_sale' ? 'off_sale' : 'on_sale'
    await updateProductStatus(row.id, { status: newStatus })
    row.status = newStatus
    ElMessage.success('操作成功')
  } catch (e) {
    ElMessage.error('操作失败')
  }
}

const handleDelete = async (row) => {
  try {
    await ElMessageBox.confirm('确认删除该商品吗?', '提示', { type: 'warning' })
    await deleteProduct(row.id)
    ElMessage.success('删除成功')
    fetchProducts()
  } catch (e) {}
}

onMounted(() => {
  fetchCategories()
  fetchProducts()
})
</script>

<style scoped>
.products-container {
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
.table-toolbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.table-info {
  font-size: 13px;
  color: #909399;
}
.product-cell {
  display: flex;
  align-items: center;
  gap: 12px;
}
.product-thumb {
  width: 40px;
  height: 40px;
  background: #f0f2f5;
  border-radius: 4px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 20px;
}
.product-name-cell {
  font-weight: 500;
}
.product-sku {
  font-size: 12px;
  color: #909399;
}
.pagination-wrap {
  margin-top: 20px;
  display: flex;
  justify-content: flex-end;
}
</style>
