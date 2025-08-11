import { createApp } from 'vue'
import App from './App.vue'
import router from './router/index.js'
import './style.css'
import '@arco-design/web-vue/dist/arco.css';
import ArcoVue from '@arco-design/web-vue';
import { createPinia } from 'pinia'
import { useAuthStore } from './stores/auth'

const pinia = createPinia()
const app = createApp(App)

app.use(pinia)
app.use(ArcoVue)
app.use(router)

// Initialize auth store after pinia is setup
const authStore = useAuthStore()
authStore.initializeAuth()

app.mount('#app')