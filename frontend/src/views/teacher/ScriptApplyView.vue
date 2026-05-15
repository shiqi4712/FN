<template>
  <div class="apply-page">
    <van-nav-bar title="新增话术申请" left-arrow @click-left="goBack" />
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

        <van-field label="情绪标签" readonly>
          <template #input>
            <van-radio-group v-model="form.emotion_tag" direction="horizontal">
              <van-radio name="平和">平和</van-radio>
              <van-radio name="焦虑">焦虑</van-radio>
              <van-radio name="抵触">抵触</van-radio>
            </van-radio-group>
          </template>
        </van-field>

        <van-field
          v-model="form.content"
          rows="5"
          autosize
          label="话术内容"
          type="textarea"
          maxlength="1000"
          placeholder="请输入您编写的话术原文，可用 {变量名} 标记需替换的内容..."
          show-word-limit
          :rules="[{ required: true, message: '请填写话术内容' }]"
        />

        <van-field
          v-model="form.key_logic"
          rows="3"
          autosize
          label="核心逻辑"
          type="textarea"
          maxlength="500"
          placeholder="简要说明这句话术的核心逻辑，帮助审核同事理解"
          show-word-limit
        />

        <van-field
          v-model="form.taboo"
          rows="2"
          autosize
          label="禁忌提醒"
          type="textarea"
          maxlength="500"
          placeholder="提醒使用此话术时需要注意避免的表达方式"
          show-word-limit
        />
      </van-cell-group>

      <div class="action-bar">
        <van-button round block type="primary" size="large" @click="submit" :loading="loading">
          提交审核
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

const form = reactive({
  stage: '课前',
  emotion_tag: '平和',
  content: '',
  key_logic: '',
  taboo: '',
})

async function submit() {
  if (!form.content.trim()) {
    showToast('请填写话术内容')
    return
  }
  loading.value = true
  try {
    const res: any = await request.post('/scripts/apply', {
      stage: form.stage,
      emotion_tag: form.emotion_tag,
      content: form.content,
      key_logic: form.key_logic,
      taboo: form.taboo,
    })
    if (res.code === 0) {
      showSuccessToast('提交成功，等待审核')
      form.content = ''
      form.key_logic = ''
      form.taboo = ''
    } else {
      showToast(res.message || '提交失败')
    }
  } catch (e: any) {
    showToast(e.response?.data?.detail || '网络错误')
  } finally {
    loading.value = false
  }
}

function goBack() {
  router.back()
}
</script>

<style scoped>
.apply-page {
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
