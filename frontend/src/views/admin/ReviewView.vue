<template>
  <div class="review-page">
    <div class="page-header">
      <div class="header-left">
        <h2>审核流程</h2>
        <p class="header-desc">审核老师提交的新增话术申请，管理话术上架与灰度流程</p>
      </div>
      <div class="header-right">
        <el-button class="btn-secondary" @click="router.push('/admin/scripts')">
          <el-icon><Back /></el-icon>
          <span>返回话术库</span>
        </el-button>
      </div>
    </div>

    <!-- 统计概览 -->
    <div class="review-stats">
      <div class="stat-card pending">
        <div class="stat-icon">
          <el-icon><Bell /></el-icon>
        </div>
        <div class="stat-info">
          <div class="stat-value">{{ stats.pending }}</div>
          <div class="stat-label">待初审</div>
        </div>
      </div>
      <div class="stat-card gray">
        <div class="stat-icon">
          <el-icon><Timer /></el-icon>
        </div>
        <div class="stat-info">
          <div class="stat-value">{{ stats.gray }}</div>
          <div class="stat-label">灰度中</div>
        </div>
      </div>
      <div class="stat-card approved">
        <div class="stat-icon">
          <el-icon><CircleCheck /></el-icon>
        </div>
        <div class="stat-info">
          <div class="stat-value">{{ stats.approved }}</div>
          <div class="stat-label">已上架</div>
        </div>
      </div>
    </div>

    <!-- 审核标签页 -->
    <el-tabs v-model="activeTab" class="review-tabs" type="border-card" @tab-change="onTabChange">
      <el-tab-pane name="pending">
        <template #label>
          <div class="tab-label">
            <el-icon><Document /></el-icon>
            <span>待初审</span>
            <el-tag v-if="stats.pending" type="danger" size="small" effect="dark" round class="tab-badge">
              {{ stats.pending }}
            </el-tag>
          </div>
        </template>

        <div v-if="loading" class="empty-state">
          <el-skeleton :rows="3" animated />
        </div>
        <div v-else-if="!pendingList.length" class="empty-state">
          <el-empty description="暂无待初审话术">
            <template #image>
              <el-icon :size="60" color="#dcdfe6"><DocumentChecked /></el-icon>
            </template>
            <p class="empty-desc">老师提交的新增话术申请将显示在这里</p>
          </el-empty>
        </div>
        <div v-else class="script-review-list">
          <div v-for="row in pendingList" :key="row.id" class="review-card">
            <div class="review-card-header">
              <div class="card-meta">
                <el-tag :type="stageType(row.stage)" size="small" effect="light">{{ row.stage }}</el-tag>
                <el-tag :type="emotionType(row.emotion_tag)" size="small" effect="light" round>{{ row.emotion_tag }}</el-tag>
                <span class="meta-time">提交于 {{ formatTime(row.created_at) }}</span>
              </div>
              <div class="card-score">
                <el-rate :model-value="4.5" disabled :colors="['#faad14', '#faad14', '#faad14']" />
                <span class="score-text">预估效果分 4.5</span>
              </div>
            </div>

            <div class="review-card-body">
              <div class="content-block">
                <div class="block-label">话术内容</div>
                <div class="block-text">{{ row.content }}</div>
              </div>
              <div class="content-block" v-if="row.key_logic">
                <div class="block-label">核心逻辑</div>
                <div class="block-text logic">{{ row.key_logic }}</div>
              </div>
              <div class="content-block" v-if="row.taboo">
                <div class="block-label danger">禁忌提醒</div>
                <div class="block-text danger">{{ row.taboo }}</div>
              </div>
            </div>

            <div class="review-card-footer">
              <div class="footer-left">
                <span class="submitter">提交人：{{ row.submitter_name || '匿名老师' }}</span>
              </div>
              <div class="footer-right">
                <el-button type="danger" plain class="action-btn reject" @click="reject(row)">
                  <el-icon><Close /></el-icon>
                  <span>驳回</span>
                </el-button>
                <el-button type="primary" class="action-btn approve" @click="approve(row)">
                  <el-icon><Check /></el-icon>
                  <span>通过初审</span>
                </el-button>
              </div>
            </div>
          </div>
        </div>
      </el-tab-pane>

      <el-tab-pane name="gray">
        <template #label>
          <div class="tab-label">
            <el-icon><Loading /></el-icon>
            <span>灰度中</span>
            <el-tag v-if="stats.gray" type="primary" size="small" effect="dark" round class="tab-badge">
              {{ stats.gray }}
            </el-tag>
          </div>
        </template>

        <div v-if="loading" class="empty-state">
          <el-skeleton :rows="3" animated />
        </div>
        <div v-else-if="!grayList.length" class="empty-state">
          <el-empty description="暂无灰度中话术">
            <p class="empty-desc">通过初审的话术可配置灰度发布给部分老师试用</p>
          </el-empty>
        </div>
        <div v-else class="script-review-list">
          <div v-for="row in grayList" :key="row.id" class="review-card">
            <div class="review-card-header">
              <div class="card-meta">
                <el-tag :type="stageType(row.stage)" size="small" effect="light">{{ row.stage }}</el-tag>
                <el-tag :type="emotionType(row.emotion_tag)" size="small" effect="light" round>{{ row.emotion_tag }}</el-tag>
                <span class="meta-time">提交于 {{ formatTime(row.created_at) }}</span>
              </div>
            </div>
            <div class="review-card-body">
              <div class="content-block">
                <div class="block-label">话术内容</div>
                <div class="block-text">{{ row.content }}</div>
              </div>
            </div>
            <div class="review-card-footer">
              <div class="footer-left">
                <span class="submitter">提交人：{{ row.submitter_name || '匿名老师' }}</span>
              </div>
              <div class="footer-right">
                <el-button type="success" class="action-btn" @click="publish(row)">
                  <el-icon><CircleCheck /></el-icon>
                  <span>正式上架</span>
                </el-button>
              </div>
            </div>
          </div>
        </div>
      </el-tab-pane>

      <el-tab-pane name="approved">
        <template #label>
          <div class="tab-label">
            <el-icon><CircleCheck /></el-icon>
            <span>已上架</span>
            <el-tag v-if="stats.approved" type="success" size="small" effect="dark" round class="tab-badge">
              {{ stats.approved }}
            </el-tag>
          </div>
        </template>

        <div v-if="loading" class="empty-state">
          <el-skeleton :rows="3" animated />
        </div>
        <div v-else-if="!approvedList.length" class="empty-state">
          <el-empty description="展示已上架话术列表">
            <p class="empty-desc">已上架的话术将出现在老师端的推荐列表中</p>
          </el-empty>
        </div>
        <div v-else class="script-review-list">
          <div v-for="row in approvedList" :key="row.id" class="review-card">
            <div class="review-card-header">
              <div class="card-meta">
                <el-tag :type="stageType(row.stage)" size="small" effect="light">{{ row.stage }}</el-tag>
                <el-tag :type="emotionType(row.emotion_tag)" size="small" effect="light" round>{{ row.emotion_tag }}</el-tag>
                <span class="meta-time">提交于 {{ formatTime(row.created_at) }}</span>
              </div>
            </div>
            <div class="review-card-body">
              <div class="content-block">
                <div class="block-label">话术内容</div>
                <div class="block-text">{{ row.content }}</div>
              </div>
            </div>
            <div class="review-card-footer">
              <div class="footer-left">
                <span class="submitter">提交人：{{ row.submitter_name || '匿名老师' }}</span>
              </div>
              <div class="footer-right">
                <el-tag type="success" size="small" effect="light">已上架</el-tag>
              </div>
            </div>
          </div>
        </div>
      </el-tab-pane>
    </el-tabs>

    <!-- 驳回弹窗 -->
    <el-dialog v-model="rejectDialogVisible" title="驳回原因" width="480px" class="reject-dialog" destroy-on-close>
      <div class="reject-body">
        <div class="reject-hint">
          <el-icon><Warning /></el-icon>
          <span>请填写驳回原因，方便提交人了解并修改</span>
        </div>
        <el-input v-model="rejectReason" type="textarea" :rows="4" placeholder="例如：话术内容过于生硬，建议增加共情表达后再提交..." />
      </div>
      <template #footer>
        <el-button @click="rejectDialogVisible = false">取消</el-button>
        <el-button type="danger" class="btn-reject" @click="confirmReject" :loading="actionLoading">
          <el-icon><Close /></el-icon>
          <span>确认驳回</span>
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import {
  Back, Bell, Timer, CircleCheck, Document, DocumentChecked,
  Loading, Check, Close, Warning,
} from '@element-plus/icons-vue'
import request from '@/api/request'

const router = useRouter()

const activeTab = ref('pending')
const loading = ref(false)
const actionLoading = ref(false)
const pendingList = ref<any[]>([])
const grayList = ref<any[]>([])
const approvedList = ref<any[]>([])
const rejectDialogVisible = ref(false)
const rejectReason = ref('')
const currentRow = ref<any>(null)

const stats = reactive({ pending: 0, gray: 0, approved: 0 })

onMounted(() => {
  loadAllStats()
  loadData()
})

function onTabChange() {
  loadData()
}

async function loadAllStats() {
  try {
    const [pRes, gRes, aRes] = await Promise.all([
      request.get('/scripts/review?status=pending&size=1'),
      request.get('/scripts/review?status=gray&size=1'),
      request.get('/scripts/review?status=approved&size=1'),
    ])
    stats.pending = pRes.data?.total || 0
    stats.gray = gRes.data?.total || 0
    stats.approved = aRes.data?.total || 0
  } catch (e) {
    // silent
  }
}

async function loadData() {
  loading.value = true
  try {
    const status = activeTab.value
    const res: any = await request.get('/scripts/review', {
      params: { status, page: 1, size: 100 },
    })
    if (res.code === 0) {
      if (status === 'pending') pendingList.value = res.data.items || []
      if (status === 'gray') grayList.value = res.data.items || []
      if (status === 'approved') approvedList.value = res.data.items || []
    }
  } finally {
    loading.value = false
  }
}

function stageType(stage: string) {
  const map: Record<string, string> = { '课前': 'primary', '课中': 'success', '结转': 'warning' }
  return map[stage] || ''
}

function emotionType(emotion: string) {
  const map: Record<string, string> = { '平和': 'success', '焦虑': 'warning', '抵触': 'danger' }
  return map[emotion] || ''
}

function formatTime(time: string) {
  if (!time) return ''
  return time.replace('T', ' ').substring(0, 16)
}

async function approve(row: any) {
  actionLoading.value = true
  try {
    const res: any = await request.post(`/scripts/${row.id}/approve`)
    if (res.code === 0) {
      ElMessage.success('已通过初审，进入灰度')
      await loadAllStats()
      await loadData()
    } else {
      ElMessage.error(res.message || '操作失败')
    }
  } catch (e: any) {
    ElMessage.error(e.response?.data?.detail || '网络错误')
  } finally {
    actionLoading.value = false
  }
}

async function publish(row: any) {
  actionLoading.value = true
  try {
    const res: any = await request.post(`/scripts/${row.id}/publish`)
    if (res.code === 0) {
      ElMessage.success('已正式上架')
      await loadAllStats()
      await loadData()
    } else {
      ElMessage.error(res.message || '操作失败')
    }
  } catch (e: any) {
    ElMessage.error(e.response?.data?.detail || '网络错误')
  } finally {
    actionLoading.value = false
  }
}

function reject(row: any) {
  currentRow.value = row
  rejectReason.value = ''
  rejectDialogVisible.value = true
}

async function confirmReject() {
  if (!rejectReason.value.trim()) {
    ElMessage.warning('请填写驳回原因')
    return
  }
  actionLoading.value = true
  try {
    const res: any = await request.post(`/scripts/${currentRow.value.id}/reject`, {
      reason: rejectReason.value,
    })
    if (res.code === 0) {
      ElMessage.success('已驳回')
      rejectDialogVisible.value = false
      await loadAllStats()
      await loadData()
    } else {
      ElMessage.error(res.message || '操作失败')
    }
  } catch (e: any) {
    ElMessage.error(e.response?.data?.detail || '网络错误')
  } finally {
    actionLoading.value = false
  }
}
</script>

<style scoped>
.review-page {
  background: #fff;
  padding: 24px;
  border-radius: 12px;
  min-height: calc(100vh - 88px);
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 20px;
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

.btn-secondary {
  color: #595959;
}

/* 统计概览 */
.review-stats {
  display: flex;
  gap: 16px;
  margin-bottom: 24px;
}

.stat-card {
  flex: 1;
  display: flex;
  align-items: center;
  gap: 14px;
  padding: 18px 20px;
  border-radius: 12px;
  background: #fff;
  border: 1px solid #f0f0f0;
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.03);
}

.stat-icon {
  width: 44px;
  height: 44px;
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 20px;
}

.stat-card.pending .stat-icon {
  background: #fff2e8;
  color: #fa8c16;
}

.stat-card.gray .stat-icon {
  background: #e6f7ff;
  color: #1890ff;
}

.stat-card.approved .stat-icon {
  background: #f6ffed;
  color: #52c41a;
}

.stat-value {
  font-size: 22px;
  font-weight: 700;
  color: #1f1f1f;
  line-height: 1.2;
}

.stat-label {
  font-size: 13px;
  color: #8c8c8c;
}

/* 标签页 */
.review-tabs :deep(.el-tabs__header) {
  margin-bottom: 20px;
}

.review-tabs :deep(.el-tabs__item) {
  padding: 0 24px;
  height: 48px;
  font-size: 14px;
}

.tab-label {
  display: flex;
  align-items: center;
  gap: 6px;
}

.tab-badge {
  margin-left: 4px;
}

.empty-state {
  padding: 40px 0;
}

.empty-desc {
  text-align: center;
  color: #8c8c8c;
  font-size: 13px;
  margin-top: 8px;
}

/* 审核卡片列表 */
.script-review-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.review-card {
  background: #fff;
  border: 1px solid #f0f0f0;
  border-radius: 12px;
  padding: 20px;
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.03);
  transition: box-shadow 0.2s;
}

.review-card:hover {
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.06);
}

.review-card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
  padding-bottom: 14px;
  border-bottom: 1px dashed #f0f0f0;
}

.card-meta {
  display: flex;
  align-items: center;
  gap: 8px;
}

.meta-time {
  font-size: 12px;
  color: #bfbfbf;
  margin-left: 8px;
}

.card-score {
  display: flex;
  align-items: center;
  gap: 8px;
}

.score-text {
  font-size: 12px;
  color: #faad14;
  font-weight: 500;
}

/* 卡片主体 */
.review-card-body {
  display: flex;
  flex-direction: column;
  gap: 14px;
  margin-bottom: 16px;
}

.content-block {
  background: #fafafa;
  border-radius: 8px;
  padding: 12px 14px;
}

.block-label {
  font-size: 12px;
  font-weight: 600;
  color: #595959;
  margin-bottom: 6px;
  display: flex;
  align-items: center;
  gap: 4px;
}

.block-label.danger {
  color: #ff4d4f;
}

.block-text {
  font-size: 14px;
  color: #262626;
  line-height: 1.7;
}

.block-text.logic {
  color: #1890ff;
}

.block-text.danger {
  color: #cf1322;
}

/* 卡片底部 */
.review-card-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding-top: 14px;
  border-top: 1px solid #f0f0f0;
}

.submitter {
  font-size: 13px;
  color: #8c8c8c;
}

.footer-right {
  display: flex;
  gap: 10px;
}

.action-btn {
  display: inline-flex;
  align-items: center;
  gap: 4px;
}

.action-btn.approve {
  background: linear-gradient(135deg, #1890ff 0%, #36cfc9 100%);
  border: none;
}

.action-btn.reject {
  border-color: #ff4d4f;
  color: #ff4d4f;
}

.action-btn.reject:hover {
  background: #fff2f0;
}

/* 驳回弹窗 */
.reject-dialog :deep(.el-dialog__header) {
  background: #fff2f0;
  margin-right: 0;
  padding: 16px 20px;
}

.reject-dialog :deep(.el-dialog__title) {
  color: #cf1322;
  font-weight: 600;
}

.reject-body {
  padding: 8px;
}

.reject-hint {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 14px;
  padding: 10px 12px;
  background: #fffbe6;
  border-radius: 8px;
  font-size: 13px;
  color: #d48806;
}

.btn-reject {
  background: #ff4d4f;
  border: none;
}
</style>
