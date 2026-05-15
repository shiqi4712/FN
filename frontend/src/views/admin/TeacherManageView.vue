<template>
  <div class="manage-page">
    <div class="page-header">
      <h2>账号管理</h2>
      <div class="actions">
        <el-button type="primary" @click="openDialog()">+ 新增老师</el-button>
        <el-button @click="importDialogVisible = true">批量导入</el-button>
      </div>
    </div>

    <div class="filter-bar">
      <el-input v-model="filter.keyword" placeholder="搜索姓名/账号" clearable style="width: 200px" />
      <el-input v-model="filter.campus" placeholder="校区筛选" clearable style="width: 160px" />
      <el-input v-model="filter.group_name" placeholder="组别筛选" clearable style="width: 160px" />
      <el-button type="primary" @click="loadData">查询</el-button>
      <el-button @click="resetFilter">重置</el-button>
    </div>

    <el-table :data="tableData" v-loading="loading" border stripe>
      <el-table-column prop="username" label="账号" width="120" />
      <el-table-column prop="name" label="姓名" width="100" />
      <el-table-column prop="phone" label="手机号" width="130" />
      <el-table-column prop="campus" label="校区" width="120" />
      <el-table-column prop="group_name" label="组别" width="120" />
      <el-table-column prop="role" label="角色" width="90">
        <template #default="{ row }">
          <el-tag :type="row.role === 'leader' ? 'warning' : ''">{{ row.role === 'leader' ? '组长' : '老师' }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="is_active" label="状态" width="80">
        <template #default="{ row }">
          <el-tag :type="row.is_active ? 'success' : 'danger'">{{ row.is_active ? '启用' : '禁用' }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column label="操作" width="200" fixed="right">
        <template #default="{ row }">
          <el-button size="small" @click="openDialog(row)">编辑</el-button>
          <el-button size="small" type="danger" plain @click="toggleStatus(row)">{{ row.is_active ? '禁用' : '启用' }}</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-pagination
      class="pagination"
      v-model:current-page="pagination.page"
      v-model:page-size="pagination.size"
      :total="pagination.total"
      layout="total, prev, pager, next"
      @current-change="loadData"
    />

    <!-- 新增/编辑弹窗 -->
    <el-dialog v-model="dialogVisible" :title="form.id ? '编辑老师' : '新增老师'" width="500px">
      <el-form :model="form" label-width="80px">
        <el-form-item label="用户名" required>
          <el-input v-model="form.username" :disabled="!!form.id" />
        </el-form-item>
        <el-form-item label="姓名" required>
          <el-input v-model="form.name" />
        </el-form-item>
        <el-form-item label="手机号">
          <el-input v-model="form.phone" />
        </el-form-item>
        <el-form-item label="校区">
          <el-input v-model="form.campus" />
        </el-form-item>
        <el-form-item label="组别">
          <el-input v-model="form.group_name" />
        </el-form-item>
        <el-form-item label="角色">
          <el-select v-model="form.role" style="width: 100%">
            <el-option label="老师" value="teacher" />
            <el-option label="组长" value="leader" />
          </el-select>
        </el-form-item>
        <el-form-item label="初始密码" v-if="!form.id" required>
          <el-input v-model="form.initial_password" type="password" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="save">保存</el-button>
      </template>
    </el-dialog>

    <!-- 批量导入弹窗 -->
    <el-dialog v-model="importDialogVisible" title="批量导入" width="500px">
      <el-upload
        drag
        action=""
        :auto-upload="false"
        :on-change="handleFileChange"
        accept=".csv,.xlsx,.xls"
      >
        <el-icon class="el-icon--upload"><upload /></el-icon>
        <div class="el-upload__text">拖拽文件到此处或 <em>点击上传</em></div>
        <template #tip>
          <div class="el-upload__tip">支持 Excel/CSV，必须包含 username、name 列</div>
        </template>
      </el-upload>
      <template #footer>
        <el-button @click="importDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="confirmImport" :loading="importLoading">开始导入</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import request from '@/api/request'

const loading = ref(false)
const tableData = ref<any[]>([])
const dialogVisible = ref(false)
const importDialogVisible = ref(false)
const importLoading = ref(false)
const importFile = ref<File | null>(null)

const filter = reactive({ keyword: '', campus: '', group_name: '' })
const pagination = reactive({ page: 1, size: 20, total: 0 })
const form = reactive<any>({ id: null, username: '', name: '', phone: '', campus: '', group_name: '', role: 'teacher', initial_password: '' })

onMounted(() => {
  loadData()
})

async function loadData() {
  loading.value = true
  try {
    const res: any = await request.get('/admin/teachers', {
      params: { page: pagination.page, size: pagination.size, ...filter },
    })
    if (res.code === 0) {
      tableData.value = res.data.items
      pagination.total = res.data.total
    }
  } finally {
    loading.value = false
  }
}

function resetFilter() {
  filter.keyword = ''
  filter.campus = ''
  filter.group_name = ''
  pagination.page = 1
  loadData()
}

function openDialog(row?: any) {
  if (row) {
    Object.assign(form, row)
  } else {
    Object.assign(form, { id: null, username: '', name: '', phone: '', campus: '', group_name: '', role: 'teacher', initial_password: '' })
  }
  dialogVisible.value = true
}

async function save() {
  if (!form.username || !form.name) {
    ElMessage.warning('请填写必填项')
    return
  }
  const payload = new FormData()
  Object.keys(form).forEach((k) => {
    if (form[k] !== null && form[k] !== undefined) payload.append(k, form[k])
  })
  let res: any
  if (form.id) {
    res = await request.put(`/admin/teachers/${form.id}`, payload)
  } else {
    res = await request.post('/admin/teachers', payload)
  }
  if (res.code === 0) {
    ElMessage.success('保存成功')
    dialogVisible.value = false
    loadData()
  } else {
    ElMessage.error(res.message || '保存失败')
  }
}

async function toggleStatus(row: any) {
  const payload = new FormData()
  payload.append('is_active', String(!row.is_active))
  try {
    const res: any = await request.put(`/admin/teachers/${row.id}`, payload)
    if (res.code === 0) {
      ElMessage.success('状态已更新')
      loadData()
    } else {
      ElMessage.error(res.message || '更新失败')
    }
  } catch (e) {
    ElMessage.error('网络错误')
  }
}

function handleFileChange(file: any) {
  importFile.value = file.raw
}

async function confirmImport() {
  if (!importFile.value) {
    ElMessage.warning('请选择文件')
    return
  }
  importLoading.value = true
  const formData = new FormData()
  formData.append('file', importFile.value)
  try {
    const res: any = await request.post('/admin/teachers/bulk-import', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    })
    if (res.code === 0) {
      ElMessage.success(`导入完成：成功 ${res.data.success} 条，失败 ${res.data.failed} 条`)
      importDialogVisible.value = false
      loadData()
    }
  } finally {
    importLoading.value = false
  }
}
</script>

<style scoped>
.manage-page {
  background: #fff;
  padding: 20px;
  border-radius: 8px;
}
.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}
.page-header h2 {
  font-size: 20px;
  font-weight: 600;
}
.filter-bar {
  display: flex;
  gap: 12px;
  margin-bottom: 20px;
  align-items: center;
}
.pagination {
  margin-top: 20px;
  justify-content: flex-end;
}
</style>
