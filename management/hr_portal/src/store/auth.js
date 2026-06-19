import { defineStore } from 'pinia'
import { login, logout, getCurrentUser } from '../api/auth'

export const useAuthStore = defineStore('auth', {
  state: () => ({
    user: null,
    fullName: '',
    email: '',
    roles: [],
    employee: null,
    isHR: false,
    isEmployee: false,
    mustChangePassword: false,
    loading: true,
    initialized: false
  }),

  getters: {
    isLoggedIn: (s) => !!s.user && s.user !== 'Guest',
    homeRoute: (s) => {
      if (s.mustChangePassword) return '/change-password'
      return s.isHR ? '/' : '/me'
    },
    initials: (s) => {
      if (!s.fullName) return '?'
      return s.fullName.split(' ').map(n => n[0]).join('').toUpperCase().slice(0, 2)
    }
  },

  actions: {
    async signIn(usr, pwd) {
      const data = await login(usr, pwd)
      if (!data?.success) throw new Error(data?.message || 'Invalid credentials')

      this.$patch({
        user: data.user,
        fullName: data.full_name,
        email: data.email,
        roles: data.roles || [],
        employee: data.employee || null,
        isHR: data.is_hr,
        isEmployee: data.is_employee,
        mustChangePassword: data.must_change_password,
        initialized: true,
        loading: false
      })
      return data
    },

    async fetchUser() {
      this.loading = true
      try {
        const data = await getCurrentUser()
        this.$patch({
          user: data.user,
          fullName: data.full_name,
          email: data.email,
          roles: data.roles || [],
          employee: data.employee || null,
          isHR: data.is_hr,
          isEmployee: data.is_employee,
          mustChangePassword: data.must_change_password
        })
      } catch {
        this.reset()
      } finally {
        this.loading = false
        this.initialized = true
      }
    },

    async signOut() {
      try { await logout() } catch {}
      this.reset()
    },

    clearPasswordResetFlag() {
      this.mustChangePassword = false
    },

    reset() {
      this.$patch({
        user: null,
        fullName: '',
        email: '',
        roles: [],
        employee: null,
        isHR: false,
        isEmployee: false,
        mustChangePassword: false
      })
    }
  }
})