<template>
  <div class="banners-container">
    <div class="page-header">
      <div class="page-title">轮播图管理</div>
      <el-button type="primary" @click="openModal()">+ 新增轮播图</el-button>
    </div>

    <el-card shadow="never" class="table-card">
      <el-table :data="banners" style="width: 100%" v-loading="loading">
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column label="图片">
          <template #default="{ row }">
            <el-image :src="row.image" style="width: 120px; height: 60px" fit="cover" />
          </template>
        </el-table-column>
        <el-table-column prop="sort" label="排序" width="100" />
        <el-table-column label="是否可见" width="100">
          <template #default="{ row }">
            <el-tag :type="row.is_visible ? 'success' : 'info'">{{ row.is_visible ? '显示' : '隐藏' }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="150" fixed="right">
          <template #default="{ row }">
            <el-button link type="primary" size="small" @click="openModal(row)">编辑</el-button>
            <el-button link type="danger" size="small" @click="handleDelete(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <!-- 弹窗 -->
    <el-dialog v-model="dialogVisible" :title="form.id ? '编辑轮播图' : '新增轮播图'" width="500px">
      <el-form :model="form" label-width="80px">
        <el-form-item label="图片URL" required>
          <el-input v-model="form.image" placeholder="请输入图片链接" />
        </el-form-item>
        <el-form-item label="跳转类型">
          <el-select v-model="form.link_type">
            <el-option label="商品" value="product" />
            <el-option label="外部链接" value="url" />
            <el-option label="无" value="none" />
          </el-select>
        </el-form-item>
        <el-form-item label="跳转值">
          <el-input v-model="form.link_value" placeholder="商品ID或URL" />
        </el-form-item>
        <el-form-item label="排序">
          <el-input-number v-model="form.sort" :min="0" />
        </el-form-item>
        <el-form-item label="是否可见">
          <el-switch v-model="form.is_visible" :active-value="1" :inactive-value="0" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submitForm">确认</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { getBanners, createBanner, updateBanner, deleteBanner } from '@/api/banners'
import { ElMessage, ElMessageBox } from 'element-plus'

const banners = ref([])
const loading = ref(false)

const dialogVisible = ref(false)
const form = ref({ id: null, image: '', link_type: 'none', link_value: '', sort: 0, is_visible: 1 })

const fetchBanners = async () => {
  loading.value = true
  try {
    const res = await getBanners()
    banners.value = res || []
  } catch (e) {
    ElMessage.error('获取轮播图列表失败')
  } finally {
    loading.value = false
  }
}

const openModal = (row) => {
  if (row) {
    form.value = { ...row }
  } else {
    form.value = { id: null, image: '', link_type: 'none', link_value: '', sort: 0, is_visible: 1 }
  }
  dialogVisible.value = true
}

const submitForm = async () => {
  try {
    if (form.value.id) {
      await updateBanner(form.value.id, form.value)
      ElMessage.success('更新成功')
    } else {
      await createBanner(form.value)
      ElMessage.success('新增成功')
    }
    dialogVisible.value = false
    fetchBanners()
  } catch(e) {
    ElMessage.error('操作失败')
  }
}

const handleDelete = async (row) => {
  try {
    await ElMessageBox.confirm('确认删除该轮播图吗?', '提示', { type: 'warning' })
    await deleteBanner(row.id)
    ElMessage.success('删除成功')
    fetchBanners()
  } catch (e) {}
}

onMounted(() => fetchBanners())
</script>

<style scoped>
.banners-container { padding: 10px; }
.page-header { display: flex; justify-content: space-between; margin-bottom: 20px; }
.page-title { font-size: 20px; font-weight: bold; }
</style>