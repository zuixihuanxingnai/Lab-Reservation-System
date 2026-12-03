<template>
  <div class="login-container" :style="{ backgroundImage: `url(${background})` }">
    <div class="login-box">
      <h1 style="font-size: 28px">实验室预约系统</h1>
      <div style="margin-top: 5px; margin-bottom: 30px">基于Agent智能预约系统</div>
      <el-form
        ref="formRef"
        :model="form"
        :rules="rules"
        label-width="0px"
        style="width: 100%"
        @keyup.enter="login"
      >
        <el-form-item prop="username">
          <el-input
            size="large"
            v-model="form.username"
            placeholder="请输入账号"
            :prefix-icon="User"
          />
        </el-form-item>
        <el-form-item prop="password">
          <el-input
            type="password"
            size="large"
            v-model="form.password"
            placeholder="请输入密码"
            :prefix-icon="Lock"
            show-password
          />
        </el-form-item>
        <div>
          <el-button
            size="large"
            type="primary"
            style="width: 100%"
            @click="login"
            :loading="loadingValue"
            >登 录</el-button
          >
          <div style="text-align: right; margin-top: 20px">
            还没有账号？请
            <RouterLink style="color: var(--el-color-primary)" to="/register">注册</RouterLink>
          </div>
        </div>
      </el-form>
    </div>
  </div>
</template>

<script setup>
import { reactive, ref } from 'vue'
import { User, Lock } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import router from '@/router'
import { loginApi } from '@/api/auth'
import { useUser } from '@/utils/user'
import { RouterLink } from 'vue-router'
import background from '@/assets/imgs/login-background.png'
const { saveLoginData } = useUser()

const form = reactive({
  username: '',
  password: ''
})

const loadingValue = ref(false)
const formRef = ref()
const rules = {
  username: [{ required: true, message: '请输入账号', trigger: ['blur', 'submit'] }],
  password: [{ required: true, message: '请输入密码', trigger: ['blur', 'submit'] }]
}
const login = async () => {
  if (!formRef.value) return
  let valid = false
  try {
    await formRef.value.validate()
    valid = true
  } catch (err) {
    // 校验失败，ElementPlus 会自动弹出校验message，这里不用自己弹
    valid = false
  }
  if (!valid) return

  loadingValue.value = true
  try {
    const res = await loginApi(form)
    if (res.code === 200) {
      saveLoginData(res.data)
      ElMessage.success('登录成功')
      await router.push('/manager/home')
    }
  } finally {
    loadingValue.value = false
  }
}
</script>

<style scoped>
.login-container {
  height: 100vh;
  min-height: 100svh;
  display: flex;
  justify-content: center;
  align-items: center;
  background-color: #070b14;
  background-size: cover;
  background-position: 64% center;
  background-repeat: no-repeat;
}
.login-box {
  width: 380px;
  border-radius: 12px;
  border: 1px solid rgba(255, 255, 255, 0.3);
  box-shadow: 0 18px 48px rgba(0, 0, 0, 0.25);
  padding: 30px;
  text-align: center;
  background-color: rgba(255, 255, 255, 0.18);
  backdrop-filter: blur(3px);
  -webkit-backdrop-filter: blur(16px);
  color: #222;
}
.login-box h1 {
  color: #1a1a1a;
}
.login-box :deep(.el-input__wrapper) {
  background-color: rgba(255, 255, 255, 0.55);
  box-shadow: 0 0 0 1px rgba(0, 0, 0, 0.1) inset;
}
.login-box :deep(.el-input__inner) {
  color: #222;
}
.login-box :deep(.el-input__inner::placeholder) {
  color: rgba(0, 0, 0, 0.4);
}
.login-box :deep(.el-input__prefix .el-icon) {
  color: rgba(0, 0, 0, 0.6);
}
.login-box :deep(.el-button--primary) {
  background-color: rgba(64, 158, 255, 0.85);
  border-color: transparent;
  backdrop-filter: blur(6px);
}
</style>
