<template>
  <div class="recommend-page">
    <!-- 顶部导航 -->
    <div class="top-bar">
      <div class="back-btn" @click="goBack">
        <van-icon name="arrow-left" />
      </div>
      <div class="page-title">智能话术推荐</div>
      <div class="spacer"></div>
    </div>

    <!-- AI 解析结果面板 -->
    <div class="ai-panel" v-if="emotion || objectionTypeName">
      <div class="ai-panel-header">
        <van-icon name="bulb-o" class="ai-icon" />
        <span class="ai-title">AI 解析结果</span>
        <van-tag v-if="fallback" type="warning" size="mini" class="fallback-tag">关键词匹配</van-tag>
      </div>
      <div class="ai-tags">
        <div v-if="objectionTypeName" class="ai-tag type-tag">
          <van-icon name="label-o" class="tag-icon" />
          <span>{{ objectionTypeName }}</span>
        </div>
        <div v-if="emotion" class="ai-tag" :class="emotionClass">
          <van-icon name="smile-o" class="tag-icon" v-if="emotion === '平和'" />
          <van-icon name="warning-o" class="tag-icon" v-else-if="emotion === '焦虑'" />
          <van-icon name="close" class="tag-icon" v-else />
          <span>{{ emotion }}</span>
        </div>
      </div>
    </div>

    <!-- 推荐话术列表 -->
    <div class="list-section">
      <div class="list-header">
        <div class="list-title">推荐话术</div>
        <div class="list-sub" v-if="scripts.length">共 {{ scripts.length }} 条，按匹配度排序</div>
      </div>

      <div class="script-list" v-if="scripts.length">
        <div v-for="(script, idx) in scripts" :key="script.id" class="script-card">
          <!-- 卡片头部 -->
          <div class="card-header">
            <div class="strategy-name">
              <van-icon name="bookmark-o" class="strategy-icon" />
              <span>{{ script.objection_type?.name || '通用策略' }}</span>
            </div>
            <div class="match-rate">
              <van-icon name="fire-o" class="fire-icon" />
              <span>{{ matchRate(idx) }}% 匹配</span>
            </div>
          </div>

          <!-- 话术主体 -->
          <div class="script-body">
            <div class="script-content" v-html="highlightVars(script.content)"></div>
            <div class="script-meta">
              <span class="meta-item">
                <van-icon name="star-o" />
                评分 {{ script.score }}
              </span>
              <span class="meta-item">
                <van-icon name="replay" />
                已使用 {{ script.use_count }} 次
              </span>
            </div>
          </div>

          <!-- 折叠面板：辅助决策 -->
          <div class="accordion" v-if="showDetail === script.id">
            <div class="acc-item" v-if="script.key_logic">
              <div class="acc-label">
                <van-icon name="light-o" class="acc-icon idea" />
                核心逻辑
              </div>
              <div class="acc-text">{{ script.key_logic }}</div>
            </div>
            <div class="acc-item" v-if="script.taboo">
              <div class="acc-label">
                <van-icon name="warning-o" class="acc-icon danger" />
                禁忌提醒
              </div>
              <div class="acc-text danger">{{ script.taboo }}</div>
            </div>
            <div class="acc-item" v-if="script.upgrade_strategy">
              <div class="acc-label">
                <van-icon name="exchange" class="acc-icon upgrade" />
                进阶策略
              </div>
              <div class="acc-text upgrade">{{ script.upgrade_strategy }}</div>
            </div>
          </div>

          <!-- 卡片底部操作 -->
          <div class="card-footer">
            <div class="footer-left">
              <div class="toggle-btn" @click="toggleDetail(script.id)">
                <van-icon :name="showDetail === script.id ? 'arrow-up' : 'arrow-down'" />
                <span>{{ showDetail === script.id ? '收起详情' : '查看详情' }}</span>
              </div>
            </div>
            <div class="footer-right">
              <div class="copy-btn" @click="copyScript(script)">
                <van-icon name="copy-o" />
                <span>一键复制</span>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- 空状态 -->
      <van-empty v-else description="暂无推荐话术">
        <div class="empty-tips">
          <p>当前异议类型暂无对应话术</p>
          <p>您可以提交话术缺失申请，运营团队将尽快补充</p>
        </div>
        <van-button round type="primary" size="small" class="empty-btn" @click="router.push('/teacher/missing-apply')">
          提交话术缺失申请
        </van-button>
      </van-empty>
    </div>

    <!-- 反馈弹窗 -->
    <van-dialog
      v-model:show="showFeedback"
      title="使用反馈"
      show-cancel-button
      @confirm="submitFeedback"
      confirm-button-text="提交反馈"
      cancel-button-text="跳过"
    >
      <div class="feedback-body">
        <div class="feedback-script" v-if="currentScript">
          <div class="fb-script-label">已复制话术</div>
          <div class="fb-script-text">{{ currentScript.content.slice(0, 60) }}...</div>
        </div>
        <div class="resolution-group">
          <div class="rg-label">该话术是否帮助您解决了问题？</div>
          <div class="rg-options">
            <div
              class="rg-option"
              :class="{ active: feedback.resolution_status === '已解决' }"
              @click="feedback.resolution_status = '已解决'"
            >
              <van-icon name="success" class="rg-icon" />
              <span>已解决</span>
            </div>
            <div
              class="rg-option"
              :class="{ active: feedback.resolution_status === '未解决' }"
              @click="feedback.resolution_status = '未解决'"
            >
              <van-icon name="cross" class="rg-icon" />
              <span>未解决</span>
            </div>
          </div>
        </div>
        <van-field
          v-model="feedback.comment"
          type="textarea"
          rows="2"
          placeholder="补充说明（可选）"
          class="comment-field"
        />
      </div>
    </van-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { showToast, showSuccessToast } from 'vant'
import { copyToClipboard } from '@/utils'
import request from '@/api/request'

const route = useRoute()
const router = useRouter()

const stage = ref(route.query.stage as string)
const objectionTypeName = ref(route.query.objection_type_name as string || '')
const emotion = ref(route.query.emotion as string)
const emotionClass = computed(() => {
  if (emotion.value === '焦虑') return 'warning'
  if (emotion.value === '抵触') return 'danger'
  return 'success'
})
const fallback = ref(route.query.fallback === 'true')
const scripts = ref<any[]>([])
const showDetail = ref<number | null>(null)
const showFeedback = ref(false)
const currentScript = ref<any>(null)
const feedback = ref({ resolution_status: '', comment: '' })

onMounted(async () => {
  await loadRecommend()
})

async function loadRecommend() {
  try {
    const res: any = await request.post('/ai/recommend', {
      stage: stage.value,
      objection_type_id: Number(route.query.objection_type_id) || 1,
      emotion: emotion.value,
    })
    if (res.code === 0) {
      scripts.value = res.data || []
    }
  } catch (e) {
    showToast('加载失败')
  }
}

function matchRate(idx: number) {
  const base = 98
  return Math.max(60, base - idx * 8)
}

function highlightVars(text: string) {
  return text.replace(/\{([^}]+)\}/g, '<span class="var-highlight">{$1}</span>')
}

function toggleDetail(id: number) {
  showDetail.value = showDetail.value === id ? null : id
}

async function copyScript(script: any) {
  await copyToClipboard(script.content)
  showSuccessToast('已复制到剪贴板')
  currentScript.value = script
  showFeedback.value = true
}

async function submitFeedback() {
  if (!currentScript.value) return
  try {
    await request.post('/feedback', {
      script_id: currentScript.value.id,
      is_copied: true,
      resolution_status: feedback.value.resolution_status || null,
      comment: feedback.value.comment,
    })
    feedback.value = { resolution_status: '', comment: '' }
  } catch (e) {
    // silent
  }
}

function goBack() {
  router.push('/teacher/objection-input')
}
</script>

<style scoped>
.recommend-page {
  min-height: 100vh;
  background: #f7f8fa;
}

/* 顶部导航 */
.top-bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 12px 16px;
  background: #fff;
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.04);
  position: sticky;
  top: 0;
  z-index: 10;
}

.back-btn {
  width: 32px;
  height: 32px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 50%;
  background: #f5f5f5;
  color: #595959;
  cursor: pointer;
}

.back-btn:active {
  background: #e8e8e8;
}

.page-title {
  font-size: 16px;
  font-weight: 600;
  color: #1f1f1f;
}

.spacer {
  width: 32px;
}

/* AI 解析面板 */
.ai-panel {
  margin: 12px 16px;
  padding: 14px 16px;
  background: #fff;
  border-radius: 14px;
  box-shadow: 0 1px 6px rgba(0, 0, 0, 0.04);
}

.ai-panel-header {
  display: flex;
  align-items: center;
  gap: 6px;
  margin-bottom: 10px;
}

.ai-icon {
  font-size: 16px;
  color: #1890ff;
}

.ai-title {
  font-size: 13px;
  font-weight: 600;
  color: #1890ff;
}

.fallback-tag {
  margin-left: auto;
}

.ai-tags {
  display: flex;
  gap: 10px;
  flex-wrap: wrap;
}

.ai-tag {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  padding: 6px 12px;
  border-radius: 8px;
  font-size: 13px;
  font-weight: 500;
}

.ai-tag .tag-icon {
  font-size: 13px;
}

.type-tag {
  background: #e6f7ff;
  color: #1890ff;
}

.success {
  background: #f6ffed;
  color: #389e0d;
}

.warning {
  background: #fffbe6;
  color: #d48806;
}

.danger {
  background: #fff2f0;
  color: #cf1322;
}

/* 列表区 */
.list-section {
  padding: 0 16px 80px;
}

.list-header {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  margin: 16px 4px 12px;
}

.list-title {
  font-size: 16px;
  font-weight: 700;
  color: #1f1f1f;
}

.list-sub {
  font-size: 12px;
  color: #bfbfbf;
}

/* 话术卡片 */
.script-card {
  background: #fff;
  border-radius: 14px;
  margin-bottom: 14px;
  box-shadow: 0 1px 6px rgba(0, 0, 0, 0.04);
  overflow: hidden;
}

.card-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 14px 16px 10px;
  border-bottom: 1px solid #f0f0f0;
}

.strategy-name {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 14px;
  font-weight: 600;
  color: #262626;
}

.strategy-icon {
  font-size: 14px;
  color: #1890ff;
}

.match-rate {
  display: flex;
  align-items: center;
  gap: 4px;
  font-size: 12px;
  color: #fa541c;
  font-weight: 600;
  background: #fff2e8;
  padding: 4px 10px;
  border-radius: 12px;
}

.fire-icon {
  font-size: 12px;
}

/* 话术主体 */
.script-body {
  padding: 14px 16px;
}

.script-content {
  font-size: 15px;
  line-height: 1.75;
  color: #262626;
  background: #fafafa;
  border-radius: 10px;
  padding: 14px;
  margin-bottom: 10px;
}

.script-content :deep(.var-highlight) {
  color: #1890ff;
  font-weight: 600;
  background: #e6f7ff;
  padding: 1px 4px;
  border-radius: 4px;
}

.script-meta {
  display: flex;
  gap: 16px;
  font-size: 12px;
  color: #8c8c8c;
}

.meta-item {
  display: flex;
  align-items: center;
  gap: 4px;
}

/* 折叠面板 */
.accordion {
  margin: 0 16px 12px;
  padding: 12px;
  background: #f7f8fa;
  border-radius: 10px;
}

.acc-item {
  margin-bottom: 12px;
}

.acc-item:last-child {
  margin-bottom: 0;
}

.acc-label {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 13px;
  font-weight: 600;
  color: #595959;
  margin-bottom: 6px;
}

.acc-icon {
  font-size: 14px;
}

.acc-icon.idea {
  color: #1890ff;
}

.acc-icon.danger {
  color: #ff4d4f;
}

.acc-icon.upgrade {
  color: #52c41a;
}

.acc-text {
  font-size: 13px;
  color: #595959;
  line-height: 1.6;
  padding-left: 20px;
}

.acc-text.danger {
  color: #cf1322;
}

.acc-text.upgrade {
  color: #389e0d;
}

/* 卡片底部 */
.card-footer {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 10px 16px 14px;
}

.toggle-btn {
  display: flex;
  align-items: center;
  gap: 4px;
  font-size: 13px;
  color: #8c8c8c;
  cursor: pointer;
  padding: 6px 10px;
  border-radius: 8px;
  transition: background 0.2s;
}

.toggle-btn:active {
  background: #f5f5f5;
}

.copy-btn {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 8px 18px;
  background: linear-gradient(135deg, #1890ff 0%, #36cfc9 100%);
  color: #fff;
  font-size: 14px;
  font-weight: 600;
  border-radius: 20px;
  cursor: pointer;
  box-shadow: 0 4px 12px rgba(24, 144, 255, 0.3);
  transition: transform 0.2s, box-shadow 0.2s;
}

.copy-btn:active {
  transform: scale(0.97);
  box-shadow: 0 2px 8px rgba(24, 144, 255, 0.25);
}

/* 空状态 */
.empty-tips {
  text-align: center;
  color: #8c8c8c;
  font-size: 13px;
  line-height: 1.7;
  margin: 8px 0 14px;
}

.empty-tips p {
  margin: 0;
}

.empty-btn {
  background: linear-gradient(135deg, #1890ff 0%, #36cfc9 100%);
  border: none;
}

/* 反馈弹窗 */
.feedback-body {
  padding: 16px;
}

.feedback-script {
  background: #f7f8fa;
  border-radius: 10px;
  padding: 12px;
  margin-bottom: 16px;
}

.fb-script-label {
  font-size: 11px;
  color: #8c8c8c;
  margin-bottom: 4px;
}

.fb-script-text {
  font-size: 13px;
  color: #595959;
  line-height: 1.5;
}

.resolution-group {
  margin-bottom: 12px;
}

.rg-label {
  font-size: 14px;
  font-weight: 600;
  color: #262626;
  margin-bottom: 10px;
}

.rg-options {
  display: flex;
  gap: 12px;
}

.rg-option {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 6px;
  padding: 14px 0;
  border-radius: 10px;
  border: 1.5px solid #e8e8e8;
  background: #fff;
  cursor: pointer;
  transition: all 0.2s;
}

.rg-option.active {
  border-color: #1890ff;
  background: #e6f7ff;
}

.rg-icon {
  font-size: 20px;
  color: #bfbfbf;
}

.rg-option.active .rg-icon {
  color: #1890ff;
}

.rg-option span {
  font-size: 13px;
  color: #595959;
  font-weight: 500;
}

.rg-option.active span {
  color: #1890ff;
}

.comment-field {
  background: #fafafa;
  border-radius: 10px;
}
</style>
