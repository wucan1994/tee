import { defineStore } from 'pinia'
import { login } from '@/api/auth'

export const useUserStore = defineStore('user', {
  state: () => ({
    token: localStorage.getItem('admin_token') || '',
  }),
  actions: {
    async login(userInfo) {
      try {
        const res = await login(userInfo)
        this.token = res.access_token
        localStorage.setItem('admin_token', res.access_token)
        return true
      } catch (error) {
        throw error
      }
    },
    logout() {
      this.token = ''
      localStorage.removeItem('admin_token')
    }
  }
})
