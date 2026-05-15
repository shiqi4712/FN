<template>
  <div class="login-page">
    <div class="login-box">
      <h1 class="title">异议处理话术系统</h1>
      <p class="subtitle">AI 辅助，让老师更从容</p>
      <van-form @submit="handleLogin" class="login-form">
        <van-field
          v-model="form.username"
          name="用户名"
          placeholder="请输入用户名"
          :rules="[{ required: true, message: '请填写用户名' }]"
        />
        <van-field
          v-model="form.password"
          type="password"
          name="密码"
          placeholder="请输入密码"
          :rules="[{ required: true, message: '请填写密码' }]"
        />
        <div style="margin: 24px 16px 0">
          <van-button round block type="primary" native-type="submit" :loading="loading">
            登录
          </van-button>
        </div>
      </van-form>
    </div>
  </div>
</template>

<script setup lang="ts">
import { reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { showToast } from 'vant'
import { useAuthStore } from '@/stores/auth'
import request from '@/api/request'

const router = useRouter()
const authStore = useAuthStore()
const loading = ref(false)

const form = reactive({ username: '', password: '' })

async function handleLogin() {
  loading.value = true
  try {
    const res: any = await request.post('/auth/login', {
      username: form.username,
      password: form.password,
    })
    if (res.code === 0) {
      authStore.setAuth(res.data)
      showToast({ type: 'success', message: '登录成功' })
      if (authStore.isAdmin) {
        router.push('/admin/teachers')
      } else {
        router.push('/teacher/stage-select')
      }
    } else {
      showToast(res.message || '登录失败')
    }
  } catch (e: any) {
    const msg = e.response?.data?.detail || e.response?.data?.message || '网络错误，请重试'
    showToast(msg)
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.login-page {
  min-height: 100vh;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 24px;
}
.login-box {
  width: 100%;
  max-width: 400px;
  background: #fff;
  border-radius: 16px;
  padding: 40px 24px;
  box-shadow: 0 20px 60px rgba(0,0,0,0.15);
}
.title {
  text-align: center;
  font-size: 24px;
  font-weight: 700;
  color: #333;
  margin-bottom: 8px;
}
.subtitle {
  text-align: center;
  font-size: 14px;
  color: #999;
  margin-bottom: 32px;
}
</style>
