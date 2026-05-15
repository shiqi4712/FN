<template>
  <div class="missing-page">
    <van-nav-bar title="话术缺失申请" left-arrow @click-left="goBack" />
    <div class="content">
      <van-cell-group inset>
        <van-field label="阶段" readonly>
          <template #input>
            <van-radio-group v-model="form.stage" direction="horizontal">
              <van-radio name="课前">课前</van-radio>
              <van-radio name="课中">课中</van-radio>
              <van-radio name="结转">结转</van-radio>
            </van-radio-group>
          </template>
        </van-field>
        <van-field
          v-model="form.description"
          rows="4"
          autosize
          label="场景描述"
          type="textarea"
          maxlength="500"
          placeholder="请详细描述当前遇到的话术缺失场景，方便运营同事补充..."
          show-word-limit
        />
      </van-cell-group>
      <div class="action-bar">
        <van-button round block type="primary" size="large" @click="submit" :loading="loading">
          提交申请
        </van-button>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { showToast, showSuccessToast } from 'vant'
import request from '@/api/request'

const router = useRouter()
const loading = ref(false)
const form = reactive({ stage: '课前', description: '' })

async function submit() {
  if (!form.description.trim()) {
    showToast('请填写场景描述')
    return
  }
  loading.value = true
  try {
    const res: any = await request.post('/feedback/missing-application', form)
    if (res.code === 0) {
      showSuccessToast('提交成功')
      form.description = ''
    } else {
      showToast(res.message || '提交失败')
    }
  } catch (e) {
    showToast('网络错误')
  } finally {
    loading.value = false
  }
}

function goBack() {
  router.back()
}
</script>

<style scoped>
.missing-page {
  min-height: 100vh;
  background: #f7f8fa;
}
.content {
  padding-top: 16px;
}
.action-bar {
  padding: 24px 16px;
}
</style>
