<template>
  <div class="dashboard">
    <div class="page-header">
      <h2>数据看板</h2>
      <p class="page-desc">实时洞察话术库运营数据与老师使用情况</p>
    </div>

    <!-- KPI 统计卡片 -->
    <el-row :gutter="16" class="kpi-row">
      <el-col :xs="24" :sm="12" :md="6">
        <div class="kpi-card">
          <div class="kpi-icon blue">
            <el-icon><Collection /></el-icon>
          </div>
          <div class="kpi-info">
            <div class="kpi-value">{{ stats.total_scripts }}</div>
            <div class="kpi-label">话术总数</div>
            <div class="kpi-trend">
              <el-tag size="small" type="success" effect="plain">+{{ stats.new_scripts_this_week || 0 }} 本周新增</el-tag>
            </div>
          </div>
        </div>
      </el-col>
      <el-col :xs="24" :sm="12" :md="6">
        <div class="kpi-card">
          <div class="kpi-icon cyan">
            <el-icon><User /></el-icon>
          </div>
          <div class="kpi-info">
            <div class="kpi-value">{{ stats.total_teachers }}</div>
            <div class="kpi-label">老师人数</div>
            <div class="kpi-trend">
              <span class="trend-text">覆盖 {{ stats.campus_count || 1 }} 个校区</span>
            </div>
          </div>
        </div>
      </el-col>
      <el-col :xs="24" :sm="12" :md="6">
        <div class="kpi-card">
          <div class="kpi-icon orange">
            <el-icon><TrendCharts /></el-icon>
          </div>
          <div class="kpi-info">
            <div class="kpi-value">{{ stats.adoption_rate || 0 }}%</div>
            <div class="kpi-label">平均采纳率</div>
            <div class="kpi-trend">
              <span class="trend-text">{{ stats.total_feedback }} 次反馈</span>
            </div>
          </div>
        </div>
      </el-col>
      <el-col :xs="24" :sm="12" :md="6">
        <div class="kpi-card">
          <div class="kpi-icon green">
            <el-icon><DataAnalysis /></el-icon>
          </div>
          <div class="kpi-info">
            <div class="kpi-value">{{ stats.usage_rate }}%</div>
            <div class="kpi-label">系统使用率</div>
            <div class="kpi-trend">
              <el-tag size="small" :type="stats.usage_rate > 50 ? 'success' : 'warning'" effect="plain">
                {{ stats.usage_rate > 50 ? '活跃' : '待提升' }}
              </el-tag>
            </div>
          </div>
        </div>
      </el-col>
    </el-row>

    <!-- 待办提醒 -->
    <el-row :gutter="16" class="todo-row">
      <el-col :span="24">
        <div class="todo-bar">
          <div class="todo-item" @click="router.push('/admin/review')">
            <div class="todo-dot orange"></div>
            <div class="todo-text">
              <span class="todo-num">{{ pendingCount }}</span>
              <span>条老师提交的新增话术申请待审核</span>
            </div>
            <el-icon class="todo-arrow"><ArrowRight /></el-icon>
          </div>
          <div class="todo-divider"></div>
          <div class="todo-item">
            <div class="todo-dot red"></div>
            <div class="todo-text">
              <span class="todo-num">{{ lowScoreCount }}</span>
              <span>条话术效果分低于阈值，建议优化</span>
            </div>
          </div>
        </div>
      </el-col>
    </el-row>

    <!-- 热榜 + 排名 -->
    <el-row :gutter="16" class="chart-row">
      <el-col :xs="24" :lg="12">
        <div class="panel-card">
          <div class="panel-header">
            <div class="panel-title">
              <el-icon><Histogram /></el-icon>
              <span>高频异议 Top 20</span>
            </div>
            <div class="panel-sub">最近 7 天老师遇到最多的异议类型</div>
          </div>
          <div class="panel-body">
            <el-table :data="hotList" size="default" stripe height="420">
              <el-table-column type="index" width="50" align="center">
                <template #default="{ $index }">
                  <div class="rank-cell" :class="{ top3: $index < 3 }">
                    {{ $index + 1 }}
                  </div>
                </template>
              </el-table-column>
              <el-table-column prop="name" label="异议类型" min-width="140" />
              <el-table-column prop="count" label="出现次数" width="110" sortable align="right">
                <template #default="{ row }">
                  <span class="count-badge">{{ row.count }}</span>
                </template>
              </el-table-column>
              <el-table-column label="趋势" width="80" align="center">
                <template #default="{ $index }">
                  <el-icon :size="16" :color="$index < 3 ? '#f56c6c' : '#909399'">
                    <Top v-if="$index < 3" />
                    <Minus v-else />
                  </el-icon>
                </template>
              </el-table-column>
            </el-table>
          </div>
        </div>
      </el-col>
      <el-col :xs="24" :lg="12">
        <div class="panel-card">
          <div class="panel-header">
            <div class="panel-title">
              <el-icon><Trophy /></el-icon>
              <span>话术效果排名</span>
            </div>
            <div class="panel-sub">按复制率与参考次数综合排序</div>
          </div>
          <div class="panel-body">
            <el-table :data="rankList" size="default" stripe height="420">
              <el-table-column type="index" width="50" align="center">
                <template #default="{ $index }">
                  <div class="rank-cell" :class="{ top3: $index < 3 }">
                    {{ $index + 1 }}
                  </div>
                </template>
              </el-table-column>
              <el-table-column prop="content" label="话术内容" min-width="180" show-overflow-tooltip />
              <el-table-column prop="copy_rate" label="复制率" width="100" align="right">
                <template #default="{ row }">
                  <el-progress :percentage="row.copy_rate" :stroke-width="6" :show-text="false" :color="progressColor" />
                  <span class="rate-text">{{ row.copy_rate }}%</span>
                </template>
              </el-table-column>
              <el-table-column prop="reference_count" label="参考次数" width="100" align="right">
                <template #default="{ row }">
                  <span class="ref-count">{{ row.reference_count }}</span>
                </template>
              </el-table-column>
            </el-table>
          </div>
        </div>
      </el-col>
    </el-row>

    <!-- 校区报告 + 漏斗 -->
    <el-row :gutter="16" class="chart-row">
      <el-col :xs="24" :lg="14">
        <div class="panel-card">
          <div class="panel-header">
            <div class="panel-title">
              <el-icon><OfficeBuilding /></el-icon>
              <span>校区使用报告</span>
            </div>
          </div>
          <div class="panel-body">
            <div class="campus-filter">
              <el-select v-model="selectedCampus" placeholder="选择校区查看报告" clearable @change="loadCampusReport" style="width: 220px">
                <el-option v-for="c in campusOptions" :key="c" :label="c" :value="c" />
              </el-select>
            </div>
            <div v-if="campusReport.campus" class="campus-detail">
              <div class="cd-header">
                <div class="cd-name">{{ campusReport.campus }}</div>
                <el-tag :type="campusReport.usage_rate > 50 ? 'success' : 'warning'" size="large" effect="light">
                  使用率 {{ campusReport.usage_rate }}%
                </el-tag>
              </div>
              <el-divider />
              <el-row :gutter="24">
                <el-col :span="8">
                  <div class="cd-item">
                    <div class="cd-value">{{ campusReport.total_teachers }}</div>
                    <div class="cd-label">总老师数</div>
                  </div>
                </el-col>
                <el-col :span="8">
                  <div class="cd-item">
                    <div class="cd-value">{{ campusReport.active_teachers }}</div>
                    <div class="cd-label">活跃老师</div>
                  </div>
                </el-col>
                <el-col :span="8">
                  <div class="cd-item">
                    <div class="cd-value">{{ campusReport.usage_rate }}%</div>
                    <div class="cd-label">活跃占比</div>
                  </div>
                </el-col>
              </el-row>
            </div>
            <el-empty v-else description="请选择校区查看详细使用报告">
              <template #image>
                <el-icon :size="60" color="#dcdfe6"><OfficeBuilding /></el-icon>
              </template>
            </el-empty>
          </div>
        </div>
      </el-col>
      <el-col :xs="24" :lg="10">
        <div class="panel-card">
          <div class="panel-header">
            <div class="panel-title">
              <el-icon><Filter /></el-icon>
              <span>转化漏斗</span>
            </div>
            <div class="panel-sub">从异议提出到成功结转的转化情况</div>
          </div>
          <div class="panel-body funnel-body">
            <div class="funnel-item">
              <div class="funnel-bar" style="width: 100%">
                <div class="funnel-inner blue">
                  <span class="fi-label">异议提出</span>
                  <span class="fi-val">{{ funnel.objections }}</span>
                </div>
              </div>
            </div>
            <div class="funnel-arrow">
              <el-icon><ArrowDown /></el-icon>
              <span class="funnel-rate">{{ funnelRate(0) }}%</span>
            </div>
            <div class="funnel-item">
              <div class="funnel-bar" :style="{ width: Math.max(30, funnelRate(0)) + '%' }">
                <div class="funnel-inner cyan">
                  <span class="fi-label">查看话术</span>
                  <span class="fi-val">{{ funnel.viewed }}</span>
                </div>
              </div>
            </div>
            <div class="funnel-arrow">
              <el-icon><ArrowDown /></el-icon>
              <span class="funnel-rate">{{ funnelRate(1) }}%</span>
            </div>
            <div class="funnel-item">
              <div class="funnel-bar" :style="{ width: Math.max(30, funnelRate(1)) + '%' }">
                <div class="funnel-inner orange">
                  <span class="fi-label">复制话术</span>
                  <span class="fi-val">{{ funnel.copied }}</span>
                </div>
              </div>
            </div>
            <div class="funnel-arrow">
              <el-icon><ArrowDown /></el-icon>
              <span class="funnel-rate">{{ funnelRate(2) }}%</span>
            </div>
            <div class="funnel-item">
              <div class="funnel-bar" :style="{ width: Math.max(30, funnelRate(2)) + '%' }">
                <div class="funnel-inner green">
                  <span class="fi-label">成功闭环</span>
                  <span class="fi-val">{{ funnel.resolved }}</span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </el-col>
    </el-row>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import {
  Collection, User, TrendCharts, DataAnalysis,
  Histogram, Trophy, OfficeBuilding, Filter,
  ArrowRight, ArrowDown, Top, Minus,
} from '@element-plus/icons-vue'
import request from '@/api/request'

const router = useRouter()

const stats = reactive({ total_scripts: 0, total_teachers: 0, total_feedback: 0, usage_rate: 0, new_scripts_this_week: 0, campus_count: 1, adoption_rate: 0 })
const hotList = ref<any[]>([])
const rankList = ref<any[]>([])
const campusOptions = ref<string[]>(['总部', '海淀校区', '朝阳校区', '西城校区'])
const selectedCampus = ref('')
const campusReport = reactive<any>({})
const pendingCount = ref(0)
const lowScoreCount = ref(0)

const funnel = reactive({ objections: 0, viewed: 0, copied: 0, resolved: 0 })

const progressColor = [
  { color: '#f56c6c', percentage: 30 },
  { color: '#e6a23c', percentage: 60 },
  { color: '#67c23a', percentage: 100 },
]

onMounted(() => {
  loadStats()
  loadHot()
  loadRank()
  loadTodos()
  loadFunnel()
})

async function loadStats() {
  try {
    const res: any = await request.get('/dashboard/stats')
    if (res.code === 0) {
      Object.assign(stats, res.data)
    }
  } catch (e) {}
}

async function loadHot() {
  try {
    const res: any = await request.get('/dashboard/hot?days=7')
    if (res.code === 0) {
      hotList.value = res.data.top_objections.map((t: any, idx: number) => ({
        name: `异议类型 #${t.objection_type_id}`,
        count: t.count,
      }))
    }
  } catch (e) {}
}

async function loadRank() {
  try {
    const res: any = await request.get('/dashboard/script-rank')
    if (res.code === 0) {
      rankList.value = res.data
    }
  } catch (e) {}
}

async function loadTodos() {
  // Placeholder: in real implementation, query from backend
  pendingCount.value = 0
  lowScoreCount.value = 0
}

async function loadFunnel() {
  // Placeholder: aggregate from feedback data
  funnel.objections = stats.total_feedback
  funnel.viewed = Math.floor(stats.total_feedback * 0.85)
  funnel.copied = Math.floor(stats.total_feedback * 0.6)
  funnel.resolved = Math.floor(stats.total_feedback * 0.45)
}

function funnelRate(step: number) {
  if (funnel.objections === 0) return 0
  const vals = [funnel.viewed, funnel.copied, funnel.resolved]
  if (step === 0) return Math.round((funnel.viewed / funnel.objections) * 100)
  return Math.round((vals[step] / vals[step - 1]) * 100)
}

async function loadCampusReport() {
  if (!selectedCampus.value) return
  try {
    const res: any = await request.get('/dashboard/campus-report', {
      params: { campus: selectedCampus.value },
    })
    if (res.code === 0) {
      Object.assign(campusReport, res.data)
      campusReport.campus = selectedCampus.value
    }
  } catch (e) {}
}
</script>

<style scoped>
.dashboard {
  padding: 20px;
  background: #f0f2f5;
  min-height: calc(100vh - 64px);
}

.page-header {
  margin-bottom: 20px;
}

.page-header h2 {
  font-size: 22px;
  font-weight: 700;
  color: #1f1f1f;
  margin: 0 0 4px;
}

.page-desc {
  font-size: 13px;
  color: #8c8c8c;
  margin: 0;
}

/* KPI Cards */
.kpi-row {
  margin-bottom: 16px;
}

.kpi-card {
  background: #fff;
  border-radius: 12px;
  padding: 20px;
  display: flex;
  align-items: flex-start;
  gap: 14px;
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.04);
  transition: box-shadow 0.2s;
}

.kpi-card:hover {
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.06);
}

.kpi-icon {
  width: 48px;
  height: 48px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 22px;
  flex-shrink: 0;
}

.kpi-icon.blue {
  background: #e6f7ff;
  color: #1890ff;
}

.kpi-icon.cyan {
  background: #e6fffb;
  color: #13c2c2;
}

.kpi-icon.orange {
  background: #fff2e8;
  color: #fa8c16;
}

.kpi-icon.green {
  background: #f6ffed;
  color: #52c41a;
}

.kpi-value {
  font-size: 26px;
  font-weight: 700;
  color: #1f1f1f;
  line-height: 1.2;
  margin-bottom: 2px;
}

.kpi-label {
  font-size: 13px;
  color: #8c8c8c;
  margin-bottom: 6px;
}

.kpi-trend {
  font-size: 12px;
}

.trend-text {
  color: #8c8c8c;
}

/* 待办提醒 */
.todo-row {
  margin-bottom: 16px;
}

.todo-bar {
  background: #fff;
  border-radius: 12px;
  padding: 14px 20px;
  display: flex;
  align-items: center;
  gap: 20px;
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.04);
}

.todo-item {
  display: flex;
  align-items: center;
  gap: 10px;
  cursor: pointer;
  flex: 1;
  padding: 4px 0;
}

.todo-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  flex-shrink: 0;
}

.todo-dot.orange {
  background: #faad14;
}

.todo-dot.red {
  background: #ff4d4f;
}

.todo-text {
  font-size: 14px;
  color: #595959;
}

.todo-num {
  font-weight: 700;
  color: #1f1f1f;
  margin-right: 4px;
}

.todo-arrow {
  color: #bfbfbf;
  margin-left: auto;
}

.todo-divider {
  width: 1px;
  height: 20px;
  background: #f0f0f0;
}

/* 面板卡片 */
.chart-row {
  margin-bottom: 16px;
}

.panel-card {
  background: #fff;
  border-radius: 12px;
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.04);
  overflow: hidden;
}

.panel-header {
  padding: 16px 20px 0;
}

.panel-title {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 16px;
  font-weight: 700;
  color: #1f1f1f;
  margin-bottom: 4px;
}

.panel-sub {
  font-size: 12px;
  color: #8c8c8c;
  margin-bottom: 12px;
}

.panel-body {
  padding: 0 20px 20px;
}

/* 排名样式 */
.rank-cell {
  width: 24px;
  height: 24px;
  line-height: 24px;
  text-align: center;
  border-radius: 50%;
  background: #f5f5f5;
  color: #8c8c8c;
  font-size: 12px;
  font-weight: 600;
  margin: 0 auto;
}

.rank-cell.top3 {
  background: #fff2e8;
  color: #fa541c;
}

.count-badge {
  font-weight: 600;
  color: #1890ff;
}

.rate-text {
  font-size: 12px;
  color: #595959;
  margin-left: 8px;
}

.ref-count {
  font-weight: 600;
  color: #52c41a;
}

/* 校区报告 */
.campus-filter {
  margin-bottom: 16px;
}

.campus-detail {
  padding: 4px;
}

.cd-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 8px;
}

.cd-name {
  font-size: 18px;
  font-weight: 700;
  color: #1f1f1f;
}

.cd-item {
  text-align: center;
  padding: 12px 0;
}

.cd-value {
  font-size: 24px;
  font-weight: 700;
  color: #1890ff;
  line-height: 1.2;
}

.cd-label {
  font-size: 12px;
  color: #8c8c8c;
  margin-top: 4px;
}

/* 漏斗图 */
.funnel-body {
  padding: 20px 30px;
}

.funnel-item {
  display: flex;
  justify-content: center;
}

.funnel-bar {
  border-radius: 8px;
  overflow: hidden;
  transition: width 0.5s;
}

.funnel-inner {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 12px 16px;
  color: #fff;
  font-size: 14px;
  font-weight: 500;
}

.funnel-inner.blue {
  background: linear-gradient(90deg, #1890ff, #69c0ff);
}

.funnel-inner.cyan {
  background: linear-gradient(90deg, #13c2c2, #5cdbd3);
}

.funnel-inner.orange {
  background: linear-gradient(90deg, #fa8c16, #ffc53d);
}

.funnel-inner.green {
  background: linear-gradient(90deg, #52c41a, #95de64);
}

.fi-val {
  font-weight: 700;
  font-size: 16px;
}

.funnel-arrow {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 6px 0;
  color: #bfbfbf;
}

.funnel-rate {
  font-size: 11px;
  color: #8c8c8c;
  margin-top: 2px;
}
</style>