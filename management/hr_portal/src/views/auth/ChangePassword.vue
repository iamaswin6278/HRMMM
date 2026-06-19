<template>
  <div class="min-h-screen flex items-center justify-center bg-gradient-to-br from-slate-50 via-blue-50 to-violet-50 p-6">

    <div class="w-full max-w-md">
      <div class="mb-6 text-center">
        <div class="mx-auto mb-4 flex h-14 w-14 items-center justify-center rounded-2xl bg-amber-100">
          <svg class="h-7 w-7 text-amber-600" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2">
            <path stroke-linecap="round" stroke-linejoin="round" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z"/>
          </svg>
        </div>
        <h2 class="text-2xl font-bold text-slate-800">Update Your Password</h2>
        <p class="mt-2 text-sm text-slate-500">
          For security reasons, please change your temporary password before continuing.
        </p>
      </div>

      <div class="rounded-3xl border border-slate-100 bg-white p-8 shadow-xl shadow-slate-200/50">
        <form @submit.prevent="onSubmit" class="space-y-4">

          <div>
            <label class="mb-1.5 block text-xs font-semibold uppercase tracking-wide text-slate-700">
              Current (Temporary) Password
            </label>
            <input v-model="form.old" type="password" required autofocus
              class="w-full rounded-xl border border-slate-200 bg-slate-50 px-3 py-3 text-sm focus:bg-white focus:outline-none focus:ring-2 focus:ring-violet-300"/>
          </div>

          <div>
            <label class="mb-1.5 block text-xs font-semibold uppercase tracking-wide text-slate-700">
              New Password
            </label>
            <input v-model="form.new1" type="password" required minlength="6"
              class="w-full rounded-xl border border-slate-200 bg-slate-50 px-3 py-3 text-sm focus:bg-white focus:outline-none focus:ring-2 focus:ring-violet-300"/>
            <p class="mt-1 text-[11px] text-slate-400">Minimum 6 characters</p>
          </div>

          <div>
            <label class="mb-1.5 block text-xs font-semibold uppercase tracking-wide text-slate-700">
              Confirm New Password
            </label>
            <input v-model="form.new2" type="password" required minlength="6"
              class="w-full rounded-xl border border-slate-200 bg-slate-50 px-3 py-3 text-sm focus:bg-white focus:outline-none focus:ring-2 focus:ring-violet-300"/>
          </div>

          <transition name="fade">
            <div v-if="error" class="rounded-xl border border-red-200 bg-red-50 px-3 py-2.5 text-xs text-red-700">
              {{ error }}
            </div>
          </transition>

          <button type="submit" :disabled="loading"
            class="mt-2 flex w-full items-center justify-center gap-2 rounded-xl bg-gradient-to-r from-violet-600 to-indigo-600 py-3 text-sm font-semibold text-white shadow-lg shadow-violet-500/30 transition-all hover:from-violet-700 hover:to-indigo-700 active:scale-[0.98] disabled:opacity-60">
            <svg v-if="loading" class="h-4 w-4 animate-spin" fill="none" viewBox="0 0 24 24">
              <circle cx="12" cy="12" r="10" stroke="currentColor" stroke-width="3" fill="none" opacity="0.25"/>
              <path d="M4 12a8 8 0 018-8" stroke="currentColor" stroke-width="3" stroke-linecap="round"/>
            </svg>
            {{ loading ? 'Updating…' : 'Update & Continue' }}
          </button>

          <button type="button" @click="handleLogout"
            class="w-full rounded-xl py-2 text-xs text-slate-400 hover:text-slate-600">
            Sign out instead
          </button>
        </form>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '../../store/auth'
import { changePassword } from '../../api/auth'

const router = useRouter()
const auth = useAuthStore()

const form = ref({ old: '', new1: '', new2: '' })
const loading = ref(false)
const error = ref('')

async function onSubmit() {
  error.value = ''
  if (form.value.new1 !== form.value.new2) {
    error.value = 'New passwords do not match'
    return
  }
  if (form.value.new1 === form.value.old) {
    error.value = 'New password must be different from your current password'
    return
  }
  loading.value = true
  try {
    await changePassword(form.value.old, form.value.new1)
    auth.clearPasswordResetFlag()
    router.push(auth.isHR ? '/' : '/me')
  } catch (e) {
    error.value = e.message || 'Failed to update password'
  } finally {
    loading.value = false
  }
}

async function handleLogout() {
  await auth.signOut()
  router.push('/login')
}
</script>

<style scoped>
.fade-enter-active, .fade-leave-active { transition: opacity 0.2s ease; }
.fade-enter-from, .fade-leave-to { opacity: 0; }
</style>