<template>
  <div :data-theme="theme" :class="['relative min-h-screen overflow-x-hidden transition-colors duration-300', appClass]">

    <!-- Decorative blobs -->
    <div class="pointer-events-none fixed inset-0 overflow-hidden">
      <div class="absolute -top-28 left-1/4 h-80 w-80 rounded-full bg-violet-500/10 blur-3xl"></div>
      <div class="absolute top-1/3 -right-20 h-96 w-96 rounded-full bg-cyan-500/10 blur-3xl"></div>
    </div>

    <div class="relative flex min-h-screen">

      <!-- Left branding -->
      <div class="hidden lg:flex lg:w-1/2 relative overflow-hidden bg-gradient-to-br from-violet-600 via-indigo-600 to-fuchsia-600">
        <div class="absolute inset-0 opacity-20">
          <div class="absolute -top-24 -left-24 h-96 w-96 rounded-full bg-white blur-3xl"></div>
          <div class="absolute bottom-0 right-0 h-96 w-96 rounded-full bg-violet-300 blur-3xl"></div>
        </div>

        <div class="relative z-10 flex flex-col justify-center px-16 text-white">
          <div class="mb-8 flex h-14 w-14 items-center justify-center rounded-2xl bg-white/20 backdrop-blur-sm shadow-lg shadow-violet-500/30">
            <UsersIcon class="h-7 w-7" />
          </div>
          <p class="text-[11px] uppercase tracking-[0.32em] text-white/70">Management</p>
          <h1 class="mt-2 text-4xl font-bold leading-tight">HR Portal</h1>
          <p class="mt-4 max-w-md text-lg text-white/85 leading-relaxed">
            Manage employees, attendance, leave, and payroll from one beautiful workspace.
          </p>

          <div class="mt-12 space-y-4">
            <FeatureItem text="Smart attendance tracking" />
            <FeatureItem text="Automated payroll generation" />
            <FeatureItem text="Self-service for employees" />
          </div>

          <p class="absolute bottom-8 left-16 text-xs text-white/60">
            © {{ new Date().getFullYear() }} HR Portal · Powered by Frappe
          </p>
        </div>
      </div>

      <!-- Right form -->
      <div class="flex flex-1 items-center justify-center p-4 sm:p-6 lg:p-12">
        <div class="w-full max-w-md">

          <!-- Mobile brand -->
          <div class="mb-8 flex items-center gap-3 lg:hidden">
            <div class="flex h-10 w-10 items-center justify-center rounded-2xl bg-gradient-to-br from-violet-600 to-fuchsia-500 text-white shadow-lg shadow-violet-500/25">
              <UsersIcon class="h-5 w-5" />
            </div>
            <span class="text-xl font-bold" :class="textPrimaryClass">HR Portal</span>
          </div>

          <!-- Theme toggle -->
          <div class="mb-6 flex justify-end">
            <button
              @click="toggleTheme"
              :class="['flex items-center gap-2 rounded-2xl border px-3 py-2 text-xs font-medium transition-all hover:-translate-y-0.5', surfaceClass, borderClass]"
            >
              <component :is="theme === 'dark' ? SunIcon : MoonIcon" class="h-4 w-4 text-violet-500" />
              {{ theme === 'dark' ? 'Light' : 'Dark' }}
            </button>
          </div>

          <!-- Card -->
          <div :class="['rounded-3xl border p-6 shadow-xl backdrop-blur-xl sm:p-8', cardClass, borderClass]">
            <div class="mb-7">
              <h2 class="text-2xl font-bold" :class="textPrimaryClass">Welcome back 👋</h2>
              <p class="mt-1 text-sm" :class="textMutedClass">Sign in to access your dashboard</p>
            </div>

            <form @submit.prevent="onSubmit" class="space-y-4">

              <!-- Email -->
              <div>
                <label class="mb-1.5 block text-[11px] font-semibold uppercase tracking-wide" :class="textPrimaryClass">
                  Email / Username
                </label>
                <div class="relative">
                  <MailIcon class="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-400" />
                  <input
                    v-model="form.usr"
                    type="text"
                    required
                    autofocus
                    placeholder="you@company.com"
                    :class="['w-full rounded-xl border py-3 pl-10 pr-3 text-sm transition-all focus:outline-none focus:ring-2 focus:ring-violet-300', inputClass]"
                  />
                </div>
              </div>

              <!-- Password -->
              <div>
                <label class="mb-1.5 block text-[11px] font-semibold uppercase tracking-wide" :class="textPrimaryClass">
                  Password
                </label>
                <div class="relative">
                  <LockIcon class="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-400" />
                  <input
                    v-model="form.pwd"
                    :type="showPwd ? 'text' : 'password'"
                    required
                    placeholder="••••••••"
                    :class="['w-full rounded-xl border py-3 pl-10 pr-10 text-sm transition-all focus:outline-none focus:ring-2 focus:ring-violet-300', inputClass]"
                  />
                  <button
                    type="button"
                    @click="showPwd = !showPwd"
                    class="absolute right-3 top-1/2 -translate-y-1/2 text-slate-400 hover:text-violet-500"
                  >
                    <component :is="showPwd ? EyeOffIcon : EyeIcon" class="h-4 w-4" />
                  </button>
                </div>
              </div>

              <!-- Error -->
              <transition name="fade">
                <div v-if="error" class="flex items-start gap-2 rounded-xl border border-red-200 bg-red-50 px-3 py-2.5 text-xs text-red-700">
                  <AlertIcon class="mt-0.5 h-4 w-4 flex-shrink-0" />
                  <span>{{ error }}</span>
                </div>
              </transition>

              <!-- Submit -->
              <button
                type="submit"
                :disabled="loading"
                class="mt-2 flex w-full items-center justify-center gap-2 rounded-xl bg-gradient-to-r from-violet-600 to-indigo-600 py-3 text-sm font-semibold text-white shadow-lg shadow-violet-500/30 transition-all hover:from-violet-700 hover:to-indigo-700 hover:shadow-xl hover:shadow-violet-500/40 active:scale-[0.98] disabled:opacity-60 disabled:cursor-not-allowed"
              >
                <SpinnerIcon v-if="loading" class="h-4 w-4 animate-spin" />
                {{ loading ? 'Signing in…' : 'Sign In' }}
              </button>
            </form>

            <div :class="['mt-5 rounded-2xl border px-4 py-3 text-xs leading-5', surfaceClass, borderClass]">
              <p class="font-semibold" :class="textPrimaryClass">Session note</p>
              <p class="mt-1" :class="textMutedClass">
                This portal uses one browser session at a time. If HR and an employee must work side by side,
                use separate browser profiles, devices, or an incognito window.
              </p>
            </div>

            <p class="mt-6 text-center text-xs" :class="textMutedClass">
              Need help? Contact your HR administrator
            </p>
          </div>

        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed, defineComponent, h, onMounted, ref, watch } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useAuthStore } from '../../store/auth'

const router = useRouter()
const route = useRoute()
const auth = useAuthStore()

const theme = ref('light')
const form = ref({ usr: '', pwd: '' })
const loading = ref(false)
const error = ref('')
const showPwd = ref(false)

const appClass = computed(() =>
  theme.value === 'dark' ? 'bg-slate-950 text-slate-100' : 'bg-slate-50 text-slate-900'
)
const cardClass = computed(() =>
  theme.value === 'dark' ? 'bg-slate-900/70' : 'bg-white/80'
)
const borderClass = computed(() =>
  theme.value === 'dark' ? 'border-slate-800/80' : 'border-slate-200/80'
)
const surfaceClass = computed(() =>
  theme.value === 'dark' ? 'bg-slate-950/80 text-slate-100' : 'bg-white/80 text-slate-900'
)
const textPrimaryClass = computed(() =>
  theme.value === 'dark' ? 'text-slate-100' : 'text-slate-900'
)
const textMutedClass = computed(() =>
  theme.value === 'dark' ? 'text-slate-400' : 'text-slate-500'
)
const inputClass = computed(() =>
  theme.value === 'dark'
    ? 'border-slate-800 bg-slate-950/60 text-slate-100 placeholder-slate-500 focus:border-violet-400'
    : 'border-slate-200 bg-slate-50 text-slate-900 placeholder-slate-400 focus:border-violet-400 focus:bg-white'
)

function toggleTheme() {
  theme.value = theme.value === 'dark' ? 'light' : 'dark'
}

watch(theme, (t) => {
  document.documentElement.dataset.theme = t
  document.documentElement.style.colorScheme = t
  localStorage.setItem('hr-portal-theme', t)
}, { immediate: true })

onMounted(() => {
  const saved = localStorage.getItem('hr-portal-theme')
  if (saved === 'dark' || saved === 'light') theme.value = saved
})

async function onSubmit() {
  error.value = ''
  loading.value = true
  try {
    await auth.signIn(form.value.usr, form.value.pwd)
    const redirect = route.query.redirect || auth.homeRoute
    router.push(redirect)
  } catch (e) {
    error.value = e.message || 'Invalid credentials. Please try again.'
  } finally {
    loading.value = false
  }
}

// ── Inline icons (matching App.vue style) ──
const makeIcon = d =>
  defineComponent({
    name: 'InlineIcon',
    inheritAttrs: false,
    setup(_, { attrs }) {
      return () =>
        h('svg', {
          ...attrs,
          fill: 'none',
          viewBox: '0 0 24 24',
          stroke: 'currentColor',
          'stroke-width': '1.8',
          xmlns: 'http://www.w3.org/2000/svg'
        }, [
          h('path', { 'stroke-linecap': 'round', 'stroke-linejoin': 'round', d })
        ])
    }
  })

const UsersIcon = makeIcon('M17 20h5v-2a3 3 0 00-5.356-1.857M17 20H7m10 0v-2c0-.656-.126-1.283-.356-1.857M7 20H2v-2a3 3 0 015.356-1.857M7 20v-2c0-.656.126-1.283.356-1.857m0 0a5.002 5.002 0 019.288 0M15 7a3 3 0 11-6 0 3 3 0 016 0z')
const MailIcon  = makeIcon('M3 8l7.89 5.26a2 2 0 002.22 0L21 8M5 19h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z')
const LockIcon  = makeIcon('M12 15v2m-6 4h12a2 2 0 002-2v-6a2 2 0 00-2-2H6a2 2 0 00-2 2v6a2 2 0 002 2zm10-10V7a4 4 0 00-8 0v4h8z')
const EyeIcon   = makeIcon('M15 12a3 3 0 11-6 0 3 3 0 016 0z M2.458 12C3.732 7.943 7.523 5 12 5c4.478 0 8.268 2.943 9.542 7-1.274 4.057-5.064 7-9.542 7-4.477 0-8.268-2.943-9.542-7z')
const EyeOffIcon= makeIcon('M13.875 18.825A10.05 10.05 0 0112 19c-4.478 0-8.268-2.943-9.543-7a9.97 9.97 0 011.563-3.029m5.858.908a3 3 0 114.243 4.243M9.878 9.878l4.242 4.242M9.88 9.88L3 3m6.878 6.878L21 21')
const MoonIcon  = makeIcon('M21 12.8A9 9 0 1111.2 3 7 7 0 0021 12.8z')
const SunIcon   = makeIcon('M12 3v2m0 14v2m9-9h-2M5 12H3m15.364 6.364-1.414-1.414M7.05 7.05 5.636 5.636m0 12.728L7.05 16.95M16.95 7.05l1.414-1.414M12 8a4 4 0 100 8 4 4 0 000-8z')
const AlertIcon = makeIcon('M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z')
const SpinnerIcon = defineComponent({
  setup() {
    return () =>
      h('svg', { fill: 'none', viewBox: '0 0 24 24', xmlns: 'http://www.w3.org/2000/svg' }, [
        h('circle', { cx: '12', cy: '12', r: '10', stroke: 'currentColor', 'stroke-width': '3', fill: 'none', opacity: '0.25' }),
        h('path', { d: 'M4 12a8 8 0 018-8', stroke: 'currentColor', 'stroke-width': '3', 'stroke-linecap': 'round' })
      ])
  }
})

const FeatureItem = defineComponent({
  props: { text: String },
  setup(props) {
    return () =>
      h('div', { class: 'flex items-center gap-3 text-sm text-white/90' }, [
        h('div', { class: 'flex h-5 w-5 flex-shrink-0 items-center justify-center rounded-full bg-white/20' }, [
          h('svg', { class: 'h-3 w-3', fill: 'none', viewBox: '0 0 24 24', stroke: 'currentColor', 'stroke-width': '3' }, [
            h('path', { 'stroke-linecap': 'round', 'stroke-linejoin': 'round', d: 'M5 13l4 4L19 7' })
          ])
        ]),
        props.text
      ])
  }
})
</script>

<style scoped>
.fade-enter-active, .fade-leave-active { transition: opacity 0.2s ease; }
.fade-enter-from, .fade-leave-to { opacity: 0; }
</style>
