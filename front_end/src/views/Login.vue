<template>
  <a-layout :style="{ backgroundImage: `url(${backgroundImageUrl})`, height: '100vh', width: '100vw', backgroundSize: 'cover' }">
    <a-layout-content style="display: flex; justify-content: center; align-items: center;">
    
      <a-form
        ref="formRef"
        :rules="rules"
        layout="vertical"
        :model="form"
        :style="{
          width: '500px',
          padding: '30px',
          borderRadius: '12px',
          backgroundColor: 'rgba(255, 255, 255, 0.5)',
          backdropFilter: 'blur(10px)',
          WebkitBackdropFilter: 'blur(10px)',
          boxShadow: '0 8px 32px 0 rgba(31, 38, 135, 0.37)'
        }"
        @submit="handleSubmit"
      >
        <a-image
          width="200"
          :src="'/logo.png'"
          style="margin: auto;"
        />

        <a-form-item field="email" label="Email" validate-trigger="blur">
          <a-input v-model="form.email" placeholder="Please enter your email..." />
        </a-form-item>

        <a-form-item field="password" label="Password" validate-trigger="blur">
          <a-input-password v-model="form.password" placeholder="Please enter your password..." />
        </a-form-item>

        <a-form-item>
          <a-space>
            <a-button html-type="submit" type="primary">Login</a-button>
            <a-button @click="resetForm">Reset</a-button>
         
            <a-link href="/register" :hoverable="false">Go to Register</a-link>
          </a-space>
        </a-form-item>
      </a-form>
    </a-layout-content>
  </a-layout>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { useAuthStore } from '../stores/auth'
import { Notification } from '@arco-design/web-vue'
import { useRouter } from 'vue-router'

const backgroundImageUrl = '/bg/auth1.jpg'

const formRef = ref(null)
const router = useRouter()
const store = useAuthStore()

const form = reactive({
  email: '',
  password: ''
})

const rules = {
  email: [{ required: true, message: 'Email is required' }],
  password: [{ required: true, message: 'Password is required' }]
}

const handleSubmit = async ({ values, errors }) => {
  if (errors) {
    Notification.error({
      title: 'Validation Failed',
      content: 'Please check your input.',
      position: 'topRight'
    })
    return
  }

  try {
    await store.loginUser(values)
    Notification.success({
      title: 'Login Successful',
      content: 'Welcome back!',
      position: 'topRight'
    })
    router.push('/')
  } catch (error) {
    const msg =
      error?.response?.data?.detail ||
      'Login failed. Please check your username or password.'
    console.error('Login error:', error)
    Notification.error({
      title: 'Login Failed',
      content: msg,
      position: 'topRight'
    })
  }
}

const resetForm = () => {
  formRef.value?.resetFields()
}
</script>
