import { defineStore } from 'pinia'
import { authService } from '@/services/auth'

export const useAuthStore = defineStore('auth', {
  state: () => ({
    user: null,
    accessToken: localStorage.getItem('access_token'),
    refreshToken: localStorage.getItem('refresh_token'),
    loading: false,
  }),
  getters: {
    isAuthenticated: (state) => !!state.accessToken && !!state.user,
    userRole: (state) => state.user?.role,
    isITAdmin: (state) => state.user?.role === 'it_admin',
    isAdmin: (state) => ['admin', 'it_admin'].includes(state.user?.role),
    isArchive: (state) => ['archive', 'admin', 'it_admin'].includes(state.user?.role),
    canManageDossiers: (state) => ['archive', 'admin', 'it_admin'].includes(state.user?.role),
  },
  actions: {
    async login(credentials) {
      this.loading = true
      try {
        const { data } = await authService.login(credentials)
        this.accessToken = data.access
        this.refreshToken = data.refresh
        this.user = data.user
        localStorage.setItem('access_token', data.access)
        localStorage.setItem('refresh_token', data.refresh)
        return data
      } finally {
        this.loading = false
      }
    },
    async logout() {
      try {
        if (this.refreshToken) await authService.logout(this.refreshToken)
      } catch {}
      this.accessToken = null
      this.refreshToken = null
      this.user = null
      localStorage.removeItem('access_token')
      localStorage.removeItem('refresh_token')
    },
    async fetchMe() {
      try {
        const { data } = await authService.me()
        this.user = data
        return data
      } catch {
        this.logout()
      }
    },
    hasRole(...roles) {
      return roles.includes(this.user?.role)
    }
  }
})