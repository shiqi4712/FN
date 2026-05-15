<template>
  <div class="input-page">
    <!-- 顶部导航 -->
    <div class="top-bar">
      <div class="back-btn" @click="goBack">
        <van-icon name="arrow-left" />
      </div>
      <div class="page-title">AI 智能匹配话术</div>
      <div class="spacer"></div>
    </div>

    <!-- 阶段分段控制器 -->
    <div class="stage-segment">
      <div
        v-for="s in stages"
        :key="s.value"
        class="segment-item"
        :class="{ active: stage === s.value }"
        @click="switchStage(s.value)"
      >
        <div class="segment-dot" :class="s.color"></div>
        <span>{{ s.label }}</span>
      </div>
    </div>

    <div class="content">
      <!-- 异议描述输入区 -->
      <div class="input-section">
        <div class="section-header">
          <div class="section-title">家长异议描述</div>
          <div class="section-sub">粘贴或输入家长的异议，支持口语化、碎片化描述</div>
        </div>

        <div class="textarea-wrap">
          <van-field
            v-model="description"
            rows="5"
            autosize
            type="textarea"
            maxlength="500"
            placeholder="例如：家长说孩子学了3个月感觉没什么进步，想退课..."
            show-word-limit
            class="desc-field"
          />
          <div class="voice-btn" @click="showVoiceTip">
            <van-icon name="volume-o" class="voice-icon" />
            <span class="voice-label">语音输入</span>
          </div>
        </div>
      </div>

      <!-- 快捷标签 -->
      <div class="tags-section">
        <div class="section-header">
          <div class="section-title">高频异议快捷标签</div>
          <div class="section-sub">点击快速上屏，减少打字成本</div>
        </div>
        <div class="tags">
          <div
            v-for="tag in tags"
            :key="tag"
            class="tag-pill"
            @click="appendTag(tag)"
          >
            <van-icon name="plus" class="pill-icon" />
            <span>{{ tag }}</span>
          </div>
        </div>
      </div>

      <!-- 触发按钮 -->
      <div class="action-bar">
        <div class="btn-desc">AI 将自动识别异议类型与情绪倾向</div>
        <van-button
          round
          block
          type="primary"
          size="large"
          class="match-btn"
          @click="submit"
          :loading="loading"
          loading-text="AI 分析中..."
        >
          <template #icon>
            <van-icon name="search" class="btn-icon" />
          </template>
          AI 智能匹配话术
        </van-button>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { showToast, showToast as showNotify } from 'vant'
import request from '@/api/request'

const route = useRoute()
const router = useRouter()
const stage = ref(route.query.stage as string || '课前')
const description = ref('')
const loading = ref(false)

const stages = [
  { value: '课前', label: '课前', color: 'blue' },
  { value: '课中', label: '课中', color: 'cyan' },
  { value: '结转', label: '结转', color: 'orange' },
]

const quickTags: Record<string, string[]> = {
  '课前': ['试听没报', '课程太贵', '孩子不感兴趣', '时间不合适', '想再考虑'],
  '课中': ['出勤率低', '效果不明显', '想换老师', '作业太多', '进度太慢'],
  '结转': ['价格敏感', '竞品对比', '长期价值', '孩子不想学了', '经济压力'],
}

const tags = ref(quickTags[stage.value] || [])

function switchStage(s: string) {
  stage.value = s
  tags.value = quickTags[s] || []
}

function appendTag(tag: string) {
  description.value = description.value ? description.value + '，' + tag : tag
}

function goBack() {
  router.push('/teacher/stage-select')
}

function showVoiceTip() {
  showNotify('语音输入功能即将上线，敬请期待')
}

async function submit() {
  if (!description.value.trim()) {
    showToast('请输入异议描述')
    return
  }
  loading.value = true
  try {
    const res: any = await request.post('/ai/recognize', {
      stage: stage.value,
      description: description.value,
    })
    if (res.code === 0) {
      router.push({
        path: '/teacher/recommend',
        query: {
          stage: stage.value,
          description: description.value,
          objection_type_id: res.data.objection_type?.id || '',
          objection_type_name: res.data.objection_type?.name || '',
          emotion: res.data.emotion || '平和',
          fallback: String(res.data.fallback || false),
        },
      })
    } else {
      showToast(res.message || '识别失败')
    }
  } catch (e: any) {
    showToast('网络错误，请重试')
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.input-page {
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
  transition: background 0.2s;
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

/* 阶段分段控制器 */
.stage-segment {
  display: flex;
  background: #fff;
  padding: 12px 16px 16px;
  gap: 10px;
}

.segment-item {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 6px;
  padding: 10px 0;
  border-radius: 10px;
  background: #f5f5f5;
  color: #8c8c8c;
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s;
}

.segment-item.active {
  background: #e6f7ff;
  color: #1890ff;
  font-weight: 600;
  box-shadow: 0 2px 8px rgba(24, 144, 255, 0.15);
}

.segment-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
}

.segment-dot.blue {
  background: #1890ff;
}

.segment-dot.cyan {
  background: #13c2c2;
}

.segment-dot.orange {
  background: #faad14;
}

/* 内容区 */
.content {
  padding: 16px;
}

.input-section,
.tags-section {
  background: #fff;
  border-radius: 14px;
  padding: 16px;
  margin-bottom: 12px;
  box-shadow: 0 1px 6px rgba(0, 0, 0, 0.04);
}

.section-header {
  margin-bottom: 12px;
}

.section-title {
  font-size: 15px;
  font-weight: 700;
  color: #1f1f1f;
  margin-bottom: 4px;
}

.section-sub {
  font-size: 12px;
  color: #bfbfbf;
}

/* 文本域 */
.textarea-wrap {
  position: relative;
}

.desc-field {
  background: #fafafa;
  border-radius: 10px;
}

.desc-field :deep(.van-field__control) {
  font-size: 15px;
  line-height: 1.7;
  color: #262626;
}

.desc-field :deep(.van-field__word-limit) {
  font-size: 12px;
  color: #bfbfbf;
}

.voice-btn {
  position: absolute;
  right: 12px;
  bottom: 36px;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 2px;
  padding: 8px 10px;
  background: #fff;
  border-radius: 10px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
  cursor: pointer;
  transition: transform 0.2s;
}

.voice-btn:active {
  transform: scale(0.95);
}

.voice-icon {
  font-size: 18px;
  color: #1890ff;
}

.voice-label {
  font-size: 10px;
  color: #1890ff;
  font-weight: 500;
}

/* 快捷标签 */
.tags {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
}

.tag-pill {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  padding: 8px 14px;
  background: #f5f5f5;
  border-radius: 20px;
  font-size: 13px;
  color: #595959;
  cursor: pointer;
  transition: all 0.2s;
  border: 1px solid transparent;
}

.tag-pill:active {
  background: #e6f7ff;
  color: #1890ff;
  border-color: #bae7ff;
  transform: scale(0.97);
}

.pill-icon {
  font-size: 10px;
}

/* 触发按钮 */
.action-bar {
  margin-top: 24px;
  padding: 0 4px;
}

.btn-desc {
  text-align: center;
  font-size: 12px;
  color: #8c8c8c;
  margin-bottom: 10px;
}

.match-btn {
  background: linear-gradient(135deg, #1890ff 0%, #36cfc9 100%);
  border: none;
  font-weight: 600;
  font-size: 16px;
  letter-spacing: 1px;
  box-shadow: 0 4px 14px rgba(24, 144, 255, 0.35);
}

.match-btn:active {
  opacity: 0.9;
}

.btn-icon {
  margin-right: 4px;
  font-size: 18px;
}
</style>