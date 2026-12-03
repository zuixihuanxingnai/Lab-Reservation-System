<template>
  <div class="register-container" :style="{ backgroundImage: `url(${background})` }">
    <div class="register-box">
      <h1 style="font-size: 24px; margin-bottom: 30px">欢迎注册实验室预约系统</h1>

      <el-form ref="formRef" :rules="rules" :model="form" label-width="0px" style="width: 100%">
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
        <el-form-item prop="confirmPassword">
          <el-input
            type="password"
            size="large"
            v-model="form.confirmPassword"
            placeholder="请确认密码"
            :prefix-icon="Lock"
            show-password
          />
        </el-form-item>
        <div>
          <el-button
            size="large"
            type="primary"
            :loading="loadingValue"
            style="width: 100%"
            @click="register"
            >注 册</el-button
          >
          <div style="text-align: right; margin-top: 20px">
            已有账号？请
            <router-link style="color: var(--el-color-primary)" to="/login">登录</router-link>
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
import { registerApi } from '@/api/auth'
import router from '@/router'
import background from '@/assets/imgs/login-background.png'

const form = reactive({
  username: '',
  password: '',
  confirmPassword: ''
})

const loadingValue = ref(false)

const formRef = ref()

const validatePass = (rule, value, callback) => {
  if (value === '') {
    callback(new Error('请确认密码'))
  } else {
    if (value !== form.password) {
      callback(new Error('两次密码输入不一致'))
    } else {
      callback()
    }
  }
}
const rules = {
  username: [{ required: true, message: '请输入账号', trigger: 'blur' }],
  password: [{ required: true, message: '请输入密码', trigger: 'blur' }],
  confirmPassword: [{ validator: validatePass, trigger: 'blur' }]
}

const register = async () => {
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return
  loadingValue.value = true
  try {
    const res = await registerApi(form)
    if (res.code === 200) {
      ElMessage.success('注册成功')
      await router.push('/login')
    }
  } finally {
    loadingValue.value = false
  }
}
</script>

<style scoped>
.register-container {
  height: 100vh;
  min-height: 100svh;
  display: flex;
  justify-content: center;
  align-items: center;
  background-color: #070b14;
  background-image:
    linear-gradient(
      90deg,
      rgba(7, 10, 18, 0.38) 0%,
      rgba(7, 10, 18, 0.18) 45%,
      rgba(7, 10, 18, 0.3) 100%
    ),
    url(background);
  background-size: cover;
  background-position: 64% center;
  background-repeat: no-repeat;
}
.register-box {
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
.register-box h1 {
  color: #1a1a1a;
}
.register-box :deep(.el-input__wrapper) {
  background-color: rgba(255, 255, 255, 0.55);
  box-shadow: 0 0 0 1px rgba(0, 0, 0, 0.1) inset;
}
.register-box :deep(.el-input__inner) {
  color: #222;
}
.register-box :deep(.el-input__inner::placeholder) {
  color: rgba(0, 0, 0, 0.4);
}
.register-box :deep(.el-input__prefix .el-icon) {
  color: rgba(0, 0, 0, 0.6);
}
.register-box :deep(.el-button--primary) {
  background-color: rgba(64, 158, 255, 0.85);
  border-color: transparent;
  backdrop-filter: blur(6px);
}
</style>
