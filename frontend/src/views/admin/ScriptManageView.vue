<template>
  <div class="manage-page">
    <div class="page-header">
      <div class="header-left">
        <h2>话术库管理</h2>
        <p class="header-desc">管理全量话术内容，支持批量导入与结构化编辑</p>
      </div>
      <div class="actions">
        <el-button type="primary" class="btn-primary" @click="openDialog()">
          <el-icon><Plus /></el-icon>
          <span>新增话术</span>
        </el-button>
        <el-button class="btn-secondary" @click="importDialogVisible = true">
          <el-icon><Upload /></el-icon>
          <span>批量导入</span>
        </el-button>
      </div>
    </div>

    <!-- 筛选栏 -->
    <div class="filter-bar">
      <div class="filter-group">
        <el-select v-model="filter.stage" placeholder="全部阶段" clearable class="filter-item">
          <el-option label="课前" value="课前" />
          <el-option label="课中" value="课中" />
          <el-option label="结转" value="结转" />
        </el-select>
        <el-select v-model="filter.emotion_tag" placeholder="全部情绪" clearable class="filter-item">
          <el-option label="平和" value="平和" />
          <el-option label="焦虑" value="焦虑" />
          <el-option label="抵触" value="抵触" />
        </el-select>
        <el-input v-model="filter.keyword" placeholder="搜索话术内容关键词" clearable class="filter-item keyword-input" />
      </div>
      <div class="filter-actions">
        <el-button type="primary" class="btn-primary" @click="loadData">
          <el-icon><Search /></el-icon>
          <span>查询</span>
        </el-button>
        <el-button class="btn-secondary" @click="resetFilter">
          <el-icon><Refresh /></el-icon>
          <span>重置</span>
        </el-button>
      </div>
    </div>

    <!-- 数据表格 -->
    <el-table :data="tableData" v-loading="loading" stripe class="data-table">
      <el-table-column prop="stage" label="阶段" width="85">
        <template #default="{ row }">
          <el-tag :type="stageType(row.stage)" size="small" effect="light" class="stage-tag">
            {{ row.stage }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="objection_type.name" label="异议类型" width="130">
        <template #default="{ row }">
          <span class="type-name">{{ row.objection_type?.name || '-' }}</span>
        </template>
      </el-table-column>
      <el-table-column prop="emotion_tag" label="情绪" width="80" align="center">
        <template #default="{ row }">
          <el-tag :type="emotionType(row.emotion_tag)" size="small" effect="light" round>
            {{ row.emotion_tag }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="content" label="话术内容" min-width="260">
        <template #default="{ row }">
          <div class="content-preview">{{ row.content }}</div>
        </template>
      </el-table-column>
      <el-table-column prop="target_campus" label="适用校区" width="110">
        <template #default="{ row }">
          <span class="campus-text">{{ row.target_campus || '全校区' }}</span>
        </template>
      </el-table-column>
      <el-table-column prop="score" label="效果分" width="90" align="center">
        <template #default="{ row }">
          <div class="score-wrap">
            <el-rate :model-value="row.score / 2" disabled :colors="['#faad14', '#faad14', '#faad14']" />
            <span class="score-val">{{ row.score }}</span>
          </div>
        </template>
      </el-table-column>
      <el-table-column prop="use_count" label="使用" width="80" align="center">
        <template #default="{ row }">
          <span class="use-count">{{ row.use_count }}</span>
        </template>
      </el-table-column>
      <el-table-column prop="is_active" label="状态" width="85" align="center">
        <template #default="{ row }">
          <el-tag :type="row.is_active ? 'success' : 'info'" size="small" effect="dark" round>
            {{ row.is_active ? '上架中' : '已下架' }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column label="操作" width="170" fixed="right" align="center">
        <template #default="{ row }">
          <el-button size="small" class="op-btn edit" @click="openDialog(row)">
            <el-icon><Edit /></el-icon>
            <span>编辑</span>
          </el-button>
          <el-button size="small" :type="row.is_active ? 'warning' : 'success'" plain class="op-btn" @click="toggleStatus(row)">
            {{ row.is_active ? '下架' : '上架' }}
          </el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-pagination
      class="pagination"
      v-model:current-page="pagination.page"
      v-model:page-size="pagination.size"
      :total="pagination.total"
      layout="total, prev, pager, next, jumper"
      @current-change="loadData"
    />

    <!-- 新增/编辑弹窗 -->
    <el-dialog v-model="dialogVisible" :title="form.id ? '编辑话术' : '新增话术'" width="680px" class="script-dialog" destroy-on-close>
      <el-form :model="form" label-width="100px" class="script-form">
        <!-- 基础信息 -->
        <div class="form-section">
          <div class="section-title">基础信息</div>
          <el-row :gutter="16">
            <el-col :span="8">
              <el-form-item label="阶段" required>
                <el-select v-model="form.stage" style="width: 100%">
                  <el-option label="课前" value="课前" />
                  <el-option label="课中" value="课中" />
                  <el-option label="结转" value="结转" />
                </el-select>
              </el-form-item>
            </el-col>
            <el-col :span="8">
              <el-form-item label="异议类型" required>
                <el-input-number v-model="form.objection_type_id" :min="1" style="width: 100%" controls-position="right" />
              </el-form-item>
            </el-col>
            <el-col :span="8">
              <el-form-item label="情绪标签">
                <el-select v-model="form.emotion_tag" style="width: 100%">
                  <el-option label="平和" value="平和" />
                  <el-option label="焦虑" value="焦虑" />
                  <el-option label="抵触" value="抵触" />
                </el-select>
              </el-form-item>
            </el-col>
          </el-row>
          <el-form-item label="适用校区">
            <el-input v-model="form.target_campus" placeholder="留空表示全校区通用" />
          </el-form-item>
        </div>

        <!-- 话术内容 -->
        <div class="form-section">
          <div class="section-title">话术内容</div>
          <el-form-item label="话术原文" required>
            <el-input v-model="form.content" type="textarea" :rows="5" placeholder="请输入话术原文，可用 {变量名} 标记需替换的内容，如：{家长称呼}、{孩子姓名}" />
          </el-form-item>
          <div class="form-tip">💡 提示：使用 <code>{变量名}</code> 标记需要老师手动替换的内容，前端会自动高亮显示</div>
        </div>

        <!-- 辅助决策信息 -->
        <div class="form-section">
          <div class="section-title">辅助决策信息</div>
          <el-form-item label="核心逻辑">
            <el-input v-model="form.key_logic" type="textarea" :rows="3" placeholder="简要说明这句话术的核心逻辑，帮助老师理解为什么这样说" />
          </el-form-item>
          <el-form-item label="禁忌提醒" class="danger-item">
            <el-input v-model="form.taboo" type="textarea" :rows="3" placeholder="提醒老师使用此话术时需要注意避免的表达方式" />
          </el-form-item>
          <el-form-item label="进阶策略">
            <el-input v-model="form.upgrade_strategy" type="textarea" :rows="3" placeholder="如果基础话术效果不佳，下一步可以采取的策略" />
          </el-form-item>
        </div>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" class="btn-primary" @click="save">
          <el-icon><Check /></el-icon>
          <span>保存</span>
        </el-button>
      </template>
    </el-dialog>

    <!-- 批量导入 -->
    <el-dialog v-model="importDialogVisible" title="批量导入话术" width="520px" class="import-dialog">
      <div class="import-body">
        <el-upload drag action="" :auto-upload="false" :on-change="handleFileChange" accept=".csv,.xlsx,.xls" class="upload-area">
          <el-icon :size="40" class="upload-icon"><Upload /></el-icon>
          <div class="upload-text">拖拽文件到此处，或 <em>点击上传</em></div>
          <div class="upload-tip">支持 Excel / CSV 格式，需包含 stage、content 列</div>
        </el-upload>
        <div class="import-template">
          <el-icon><Document /></el-icon>
          <span>导入模板说明：stage（阶段）、content（话术内容）、objection_type_id（异议类型ID）、emotion_tag（情绪标签）、key_logic（核心逻辑）、taboo（禁忌提醒）、upgrade_strategy（进阶策略）</span>
        </div>
      </div>
      <template #footer>
        <el-button @click="importDialogVisible = false">取消</el-button>
        <el-button type="primary" class="btn-primary" @click="confirmImport" :loading="importLoading">
          <el-icon><Upload /></el-icon>
          <span>开始导入</span>
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { Plus, Upload, Search, Refresh, Edit, Check, Document } from '@element-plus/icons-vue'
import request from '@/api/request'

const loading = ref(false)
const tableData = ref<any[]>([])
const dialogVisible = ref(false)
const importDialogVisible = ref(false)
const importLoading = ref(false)
const importFile = ref<File | null>(null)

const filter = reactive({ stage: '', emotion_tag: '', keyword: '' })
const pagination = reactive({ page: 1, size: 20, total: 0 })
const form = reactive<any>({ id: null, stage: '课前', objection_type_id: 1, emotion_tag: '平和', content: '', key_logic: '', taboo: '', upgrade_strategy: '', target_campus: '' })

onMounted(() => {
  loadData()
})

function stageType(stage: string) {
  const map: Record<string, string> = { '课前': 'primary', '课中': 'success', '结转': 'warning' }
  return map[stage] || ''
}

function emotionType(emotion: string) {
  const map: Record<string, string> = { '平和': 'success', '焦虑': 'warning', '抵触': 'danger' }
  return map[emotion] || ''
}

async function loadData() {
  loading.value = true
  try {
    const res: any = await request.get('/scripts', {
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
  filter.stage = ''
  filter.emotion_tag = ''
  filter.keyword = ''
  pagination.page = 1
  loadData()
}

function openDialog(row?: any) {
  if (row) {
    Object.assign(form, row)
  } else {
    Object.assign(form, { id: null, stage: '课前', objection_type_id: 1, emotion_tag: '平和', content: '', key_logic: '', taboo: '', upgrade_strategy: '', target_campus: '' })
  }
  dialogVisible.value = true
}

async function save() {
  if (!form.stage || !form.content) {
    ElMessage.warning('请填写必填项')
    return
  }
  const payload = new FormData()
  Object.keys(form).forEach((k) => {
    if (form[k] !== null && form[k] !== undefined) payload.append(k, form[k])
  })
  const url = form.id ? `/scripts/${form.id}` : '/scripts'
  const method = form.id ? 'put' : 'post'
  const res: any = await (request as any)[method](url, payload)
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
  const res: any = await request.put(`/scripts/${row.id}`, payload)
  if (res.code === 0) {
    ElMessage.success('状态已更新')
    loadData()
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
    const res: any = await request.post('/scripts/bulk-import', formData, {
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
  padding: 24px;
  border-radius: 12px;
  min-height: calc(100vh - 88px);
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 24px;
}

.header-left h2 {
  font-size: 20px;
  font-weight: 700;
  color: #1f1f1f;
  margin: 0 0 4px;
}

.header-desc {
  font-size: 13px;
  color: #8c8c8c;
  margin: 0;
}

.actions {
  display: flex;
  gap: 10px;
}

.btn-primary {
  background: linear-gradient(135deg, #1890ff 0%, #36cfc9 100%);
  border: none;
}

.btn-secondary {
  color: #595959;
}

/* 筛选栏 */
.filter-bar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
  padding: 16px;
  background: #f7f8fa;
  border-radius: 10px;
}

.filter-group {
  display: flex;
  gap: 10px;
}

.filter-item {
  width: 140px;
}

.keyword-input {
  width: 240px;
}

.filter-actions {
  display: flex;
  gap: 10px;
}

/* 数据表格 */
.data-table {
  border-radius: 10px;
  overflow: hidden;
}

.data-table :deep(.el-table__header th) {
  background: #f7f8fa;
  font-weight: 600;
  color: #595959;
}

.stage-tag {
  font-weight: 500;
}

.type-name {
  font-weight: 500;
  color: #262626;
}

.content-preview {
  color: #595959;
  line-height: 1.5;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.campus-text {
  color: #8c8c8c;
  font-size: 13px;
}

.score-wrap {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 2px;
}

.score-val {
  font-size: 12px;
  color: #faad14;
  font-weight: 600;
}

.use-count {
  font-weight: 600;
  color: #1890ff;
}

.op-btn {
  display: inline-flex;
  align-items: center;
  gap: 4px;
}

/* 分页 */
.pagination {
  margin-top: 20px;
  justify-content: flex-end;
}

/* 弹窗 */
.script-dialog :deep(.el-dialog__header) {
  background: linear-gradient(135deg, #1890ff 0%, #36cfc9 100%);
  margin-right: 0;
  padding: 16px 20px;
}

.script-dialog :deep(.el-dialog__title) {
  color: #fff;
  font-weight: 600;
}

.script-dialog :deep(.el-dialog__headerbtn .el-dialog__close) {
  color: #fff;
}

.script-form {
  padding-top: 8px;
}

.form-section {
  margin-bottom: 20px;
}

.form-section:last-child {
  margin-bottom: 0;
}

.section-title {
  font-size: 14px;
  font-weight: 700;
  color: #1f1f1f;
  margin-bottom: 14px;
  padding-left: 10px;
  border-left: 3px solid #1890ff;
}

.form-tip {
  margin-left: 100px;
  padding: 8px 12px;
  background: #e6f7ff;
  border-radius: 6px;
  font-size: 12px;
  color: #1890ff;
  line-height: 1.5;
}

.form-tip code {
  background: #fff;
  padding: 1px 4px;
  border-radius: 3px;
  font-family: monospace;
  font-weight: 600;
}

.danger-item :deep(.el-form-item__label) {
  color: #ff4d4f;
  font-weight: 600;
}

/* 导入弹窗 */
.import-body {
  padding: 8px;
}

.upload-area {
  width: 100%;
}

.upload-area :deep(.el-upload-dragger) {
  padding: 40px 0;
  border-radius: 10px;
  border-style: dashed;
}

.upload-icon {
  color: #bfbfbf;
  margin-bottom: 8px;
}

.upload-text {
  font-size: 14px;
  color: #595959;
}

.upload-text em {
  color: #1890ff;
  font-style: normal;
  font-weight: 600;
}

.upload-tip {
  font-size: 12px;
  color: #8c8c8c;
  margin-top: 8px;
}

.import-template {
  margin-top: 16px;
  padding: 12px;
  background: #f7f8fa;
  border-radius: 8px;
  display: flex;
  gap: 8px;
  font-size: 12px;
  color: #8c8c8c;
  line-height: 1.6;
}

.import-template .el-icon {
  font-size: 16px;
  color: #1890ff;
  flex-shrink: 0;
  margin-top: 1px;
}
</style>
