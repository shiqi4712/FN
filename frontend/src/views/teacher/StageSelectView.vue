<template>
  <div class="stage-page">
    <!-- 顶部导航栏 -->
    <div class="top-bar">
      <div class="brand">
        <div class="logo-icon">AI</div>
        <span class="brand-name">异议处理话术系统</span>
      </div>
      <div class="top-actions">
        <div class="action-btn apply" @click="router.push('/teacher/script-apply')">
          <van-icon name="records-o" />
          <span>提交话术申请</span>
        </div>
        <div class="action-btn profile" @click="showLogout = true">
          <van-icon name="user-o" />
          <span>{{ authStore.userName || '老师' }}</span>
        </div>
      </div>
    </div>

    <!-- 欢迎区 -->
    <div class="welcome-section">
      <div class="welcome-text">
        <h1>Hi，{{ authStore.userName || '老师' }}</h1>
        <p>选择当前服务阶段，AI 将为您智能匹配最佳话术</p>
      </div>
    </div>

    <!-- 阶段选择器 -->
    <div class="stage-section">
      <div class="section-label">选择服务阶段</div>
      <div class="stage-list">
        <div class="stage-card before" @click="selectStage('课前')">
          <div class="card-bg"></div>
          <div class="card-content">
            <div class="icon-wrap">
              <van-icon name="bookmark-o" class="stage-icon" />
            </div>
            <div class="stage-name">课前阶段</div>
            <div class="stage-desc">试听未报、课程规划争议等</div>
            <div class="stage-tag">Pre-class</div>
          </div>
        </div>

        <div class="stage-card during" @click="selectStage('课中')">
          <div class="card-bg"></div>
          <div class="card-content">
            <div class="icon-wrap">
              <van-icon name="play-circle-o" class="stage-icon" />
            </div>
            <div class="stage-name">课中阶段</div>
            <div class="stage-desc">出勤率低、效果质疑、师生匹配等</div>
            <div class="stage-tag">In-class</div>
          </div>
        </div>

        <div class="stage-card convert" @click="selectStage('结转')">
          <div class="card-bg"></div>
          <div class="card-content">
            <div class="icon-wrap">
              <van-icon name="gem-o" class="stage-icon" />
            </div>
            <div class="stage-name">结转阶段</div>
            <div class="stage-desc">续费犹豫、竞品对比、价格敏感等</div>
            <div class="stage-tag">Conversion</div>
          </div>
        </div>
      </div>
    </div>

    <!-- 快捷提示 -->
    <div class="tips-section">
      <van-icon name="info-o" class="tips-icon" />
      <span>找不到合适话术？可直接提交<strong>话术缺失申请</strong>，运营团队将尽快补充</span>
    </div>

    <!-- 底部退出确认 -->
    <van-action-sheet
      v-model:show="showLogout"
      :actions="logoutActions"
      cancel-text="取消"
      close-on-click-action
      @select="onLogoutSelect"
    />
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const router = useRouter()
const authStore = useAuthStore()
const showLogout = ref(false)

const logoutActions = [
  { name: '退出登录', color: '#ee0a24' },
]

function selectStage(stage: string) {
  router.push({ path: '/teacher/objection-input', query: { stage } })
}

function onLogoutSelect() {
  authStore.clearAuth()
  router.push('/login')
}
</script>

<style scoped>
.stage-page {
  min-height: 100vh;
  background: linear-gradient(180deg, #f0f5ff 0%, #f7f8fa 30%);
  padding-bottom: 32px;
}

/* 顶部导航栏 */
.top-bar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px 16px;
  background: #fff;
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.04);
  position: sticky;
  top: 0;
  z-index: 10;
}

.brand {
  display: flex;
  align-items: center;
  gap: 8px;
}

.logo-icon {
  width: 28px;
  height: 28px;
  background: linear-gradient(135deg, #1890ff 0%, #36cfc9 100%);
  border-radius: 6px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
  font-size: 12px;
  font-weight: 700;
}

.brand-name {
  font-size: 15px;
  font-weight: 600;
  color: #1f1f1f;
}

.top-actions {
  display: flex;
  align-items: center;
  gap: 8px;
}

.action-btn {
  display: flex;
  align-items: center;
  gap: 4px;
  padding: 6px 12px;
  border-radius: 16px;
  font-size: 13px;
  cursor: pointer;
  transition: all 0.2s;
}

.action-btn.apply {
  background: #e6f7ff;
  color: #1890ff;
  font-weight: 500;
}

.action-btn.apply:active {
  background: #bae7ff;
}

.action-btn.profile {
  background: #f5f5f5;
  color: #595959;
}

.action-btn.profile:active {
  background: #e8e8e8;
}

/* 欢迎区 */
.welcome-section {
  padding: 24px 20px 16px;
}

.welcome-text h1 {
  font-size: 22px;
  font-weight: 700;
  color: #1f1f1f;
  margin-bottom: 6px;
}

.welcome-text p {
  font-size: 14px;
  color: #8c8c8c;
  line-height: 1.5;
}

/* 阶段选择区 */
.stage-section {
  padding: 0 16px;
}

.section-label {
  font-size: 13px;
  font-weight: 600;
  color: #8c8c8c;
  text-transform: uppercase;
  letter-spacing: 1px;
  margin-bottom: 12px;
  padding-left: 4px;
}

.stage-list {
  display: flex;
  flex-direction: column;
  gap: 14px;
}

.stage-card {
  position: relative;
  background: #fff;
  border-radius: 16px;
  overflow: hidden;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);
  transition: transform 0.2s, box-shadow 0.2s;
  cursor: pointer;
}

.stage-card:active {
  transform: scale(0.985);
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.08);
}

.card-bg {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  height: 4px;
}

.before .card-bg {
  background: linear-gradient(90deg, #1890ff, #69c0ff);
}

.during .card-bg {
  background: linear-gradient(90deg, #36cfc9, #5cdbd3);
}

.convert .card-bg {
  background: linear-gradient(90deg, #faad14, #ffc53d);
}

.card-content {
  padding: 20px 18px;
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.icon-wrap {
  width: 44px;
  height: 44px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  margin-bottom: 4px;
}

.before .icon-wrap {
  background: #e6f7ff;
}

.before .stage-icon {
  color: #1890ff;
  font-size: 22px;
}

.during .icon-wrap {
  background: #e6fffb;
}

.during .stage-icon {
  color: #13c2c2;
  font-size: 22px;
}

.convert .icon-wrap {
  background: #fffbe6;
}

.convert .stage-icon {
  color: #faad14;
  font-size: 22px;
}

.stage-name {
  font-size: 18px;
  font-weight: 700;
  color: #1f1f1f;
}

.stage-desc {
  font-size: 13px;
  color: #8c8c8c;
  line-height: 1.5;
}

.stage-tag {
  font-size: 11px;
  color: #bfbfbf;
  font-weight: 500;
  letter-spacing: 0.5px;
  margin-top: 2px;
}

/* 提示区 */
.tips-section {
  margin: 20px 16px 0;
  padding: 12px 14px;
  background: #f6ffed;
  border-radius: 10px;
  display: flex;
  align-items: flex-start;
  gap: 8px;
  font-size: 12px;
  color: #389e0d;
  line-height: 1.6;
}

.tips-icon {
  font-size: 14px;
  margin-top: 1px;
  flex-shrink: 0;
}

.tips-section strong {
  font-weight: 600;
}
</style>