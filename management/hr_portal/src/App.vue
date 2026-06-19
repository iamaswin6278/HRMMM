<template>
  <!-- Loader -->
  <div v-if="auth.loading" class="min-h-screen flex items-center justify-center bg-slate-50">
    <div class="flex flex-col items-center gap-3">
      <svg class="h-10 w-10 animate-spin text-violet-600" fill="none" viewBox="0 0 24 24">
        <circle cx="12" cy="12" r="10" stroke="currentColor" stroke-width="3" fill="none" opacity="0.25"/>
        <path d="M4 12a8 8 0 018-8" stroke="currentColor" stroke-width="3" stroke-linecap="round"/>
      </svg>
      <p class="text-sm text-slate-500">Loading…</p>
    </div>
  </div>

  <!-- Login page (blank layout) -->
  <router-view v-else-if="$route.meta.layout === 'blank'" />

  <!-- Admin / Employee layouts handle their own shells -->
  <router-view v-else />
</template>

<script setup>
import { useAuthStore } from './store/auth'
const auth = useAuthStore()
</script>