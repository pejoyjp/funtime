import { defineStore } from 'pinia'
import { login } from '../api/auth'

export const useAuthStore = defineStore('auth', {
  state: () => ({
    access: null,
    user: null,
  }),
  getters: {
    isAuthenticated: (state) => !!state.access,
  },
  actions: {
    initializeAuth() {
      // Safely access localStorage
      if (typeof window !== 'undefined' && localStorage) {
        const token = localStorage.getItem('access')
        const user = localStorage.getItem('user')
        if (token) {
          this.access = token
        }
        if (user) {
          this.user = JSON.parse(user)
        }
      }
    },
    async loginUser({ email, password }) {
      const response = await login({ email, password })
      this.access = response.data.access
      this.user = response.data.user || { email, username: email.split('@')[0] }
      
      if (typeof window !== 'undefined' && localStorage) {
        localStorage.setItem('access', this.access)
        localStorage.setItem('user', JSON.stringify(this.user))
      }
    },
    logout() {
      this.access = null
      this.user = null
      if (typeof window !== 'undefined' && localStorage) {
        localStorage.removeItem('access')
        localStorage.removeItem('user')
      }
    },
    logoutUser() {
      this.logout()
    }
  }
})