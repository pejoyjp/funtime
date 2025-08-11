<template>
    <a-layout :style="{ backgroundImage: `url(${backgroundImageUrl})`, height: '100vh', width: '100vw',backgroundSize: 'cover' }">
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

          <a-form-item field="username" label="Username" validate-trigger="blur">
            <a-input v-model="form.username" placeholder="please enter your username..." />
          </a-form-item>
  
          <a-form-item field="password" label="Password" validate-trigger="blur">
            <a-input-password v-model="form.password" placeholder="please enter your password..." />
          </a-form-item>
  
          <a-form-item field="password2" label="Confirm Password" validate-trigger="blur">
            <a-input-password v-model="form.password2" placeholder="please confirm your password..." />
          </a-form-item>
  
          <a-form-item field="email" label="E-mail" validate-trigger="blur">
            <a-input v-model="form.email" placeholder="please enter your email..." />
          </a-form-item>
  
          <a-form-item>
            <a-space>
              <a-button html-type="submit">Register</a-button>
              <a-button @click="resetForm">Reset</a-button>
          
              <a-link href="/login" :hoverable="false">Go to Login</a-link>
            </a-space>
          </a-form-item>
        </a-form>
      </a-layout-content>
    </a-layout>
  </template>
  
<script setup>
  import { ref, reactive } from 'vue';
  import { register } from '../api/auth';
  import { Notification } from '@arco-design/web-vue';
  import { useRouter } from 'vue-router';
  
  const backgroundImageUrl = '/bg/auth1.jpg';
  
  const formRef = ref(null);
  
  const form = reactive({
    username: '',
    password: '',
    password2: '',
    email: '',
  });

  const router = useRouter();
  
  const rules = {
    username: [{ required: true, message: 'username is required' }],
    password: [{ required: true, message: 'password is required' }],
    password2: [
      { required: true, message: 'password is required' },
      {
        validator: (value, cb) => {
          if (value !== form.password) {
            cb('two passwords do not match');
          } else {
            cb();
          }
        },
      },
    ],
    email: [
      {
        type: 'email',
        required: true,
        message: 'email is required',
      },
    ],
  };
  
  const handleSubmit = async ({ values, errors }) => {
    if (errors) {
      Notification.error({
        title: 'Validation Failed',
        content: 'Please fix the validation errors before submitting.',
        position: "topRight"
      });
      return;
    }
  
    try {
      const response = await register(values);
      Notification.success({
        title: 'Registration Successful',
        content: response.message || 'You have been registered successfully.',
        position: "topRight"
      });
      router.push('/');
    } catch (error) {
      const msg =
        error?.response?.data?.email?.[0] ||
        error?.response?.data?.username?.[0] ||
        error?.response?.data?.non_field_errors?.[0] ||
        'Registration failed!';
       Notification.error({
        title: 'Registration Failed',
        content: msg,
      });
    }
  };
  
  const resetForm = () => {
    formRef.value?.resetFields();
  };
  </script>
  