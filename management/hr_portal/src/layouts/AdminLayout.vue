<template>
  <div class="min-h-screen overflow-x-hidden" :data-theme="theme" :class="appClass">
    <button
      v-if="sidebarOpen && !isDesktop"
      class="fixed inset-0 z-30 bg-slate-950/40 backdrop-blur-sm lg:hidden"
      @click="sidebarOpen = false"
      aria-label="Close sidebar"
    />

    <!-- Sidebar -->
    <aside
      :class="[
        sidebarClass,
        sidebarWidthClass,
        sidebarVisibilityClass
      ]"
    >
      <div :class="['flex items-center justify-between gap-3 border-b px-4 py-5', borderClass]">
        <div class="flex min-w-0 items-center gap-3">
          <div class="flex h-10 w-10 items-center justify-center rounded-2xl bg-gradient-to-br from-violet-600 to-fuchsia-500 text-white shadow-lg shadow-violet-500/25">
            <UsersIcon class="h-5 w-5" />
          </div>
          <transition name="fade">
            <div v-if="sidebarOpen" class="min-w-0">
              <p class="text-[11px] uppercase tracking-[0.28em] text-slate-400">Management</p>
              <p class="truncate text-sm font-semibold" :class="textPrimaryClass">HR Portal</p>
            </div>
          </transition>
        </div>
        <button
          @click="sidebarOpen = !sidebarOpen"
          :class="['hidden h-9 w-9 items-center justify-center rounded-xl border transition-colors lg:flex', toggleButtonClass]"
          aria-label="Toggle sidebar"
        >
          <ChevronIcon :class="['h-4 w-4 transition-transform duration-300', sidebarOpen ? 'rotate-180' : '']" />
        </button>
      </div>

      <nav class="flex-1 space-y-1 overflow-y-auto px-2 py-4">
        <router-link
          v-for="item in navItems"
          :key="item.path"
          :to="item.path"
          @click="closeSidebarOnMobile"
          :class="[
            'group relative flex items-center gap-3 rounded-2xl px-3 py-2.5 text-sm font-medium transition-all duration-150',
            $route.path === item.path ? activeNavClass : inactiveNavClass
          ]"
        >
          <component :is="item.icon" class="h-5 w-5 flex-shrink-0" />
          <transition name="fade">
            <span v-if="sidebarOpen" class="whitespace-nowrap">{{ item.label }}</span>
          </transition>
          <div
            v-if="!sidebarOpen"
            class="absolute left-14 z-50 whitespace-nowrap rounded-md bg-slate-900 px-2 py-1 text-xs text-white opacity-0 shadow-lg transition-opacity group-hover:opacity-100 pointer-events-none"
          >
            {{ item.label }}
          </div>
          <div
            v-if="$route.path === item.path && sidebarOpen"
            class="ml-auto h-2 w-2 rounded-full bg-violet-500"
          ></div>
        </router-link>
      </nav>

      <div :class="['border-t p-3', borderClass]">
        <button
          @click="toggleTheme"
          :class="['flex w-full items-center justify-between rounded-2xl border px-3 py-3 transition-all hover:-translate-y-0.5', surfaceClass, borderClass]"
        >
          <div class="flex items-center gap-3">
            <component :is="theme === 'dark' ? SunIcon : MoonIcon" class="h-5 w-5 text-violet-500" />
            <div v-if="sidebarOpen" class="text-left">
              <p class="text-sm font-medium" :class="textPrimaryClass">Theme</p>
              <p class="text-xs" :class="textMutedClass">{{ theme === 'dark' ? 'Dark mode' : 'Light mode' }}</p>
            </div>
          </div>
          <span class="rounded-full px-2.5 py-1 text-[11px] font-semibold uppercase tracking-[0.2em]" :class="chipClass">
            {{ theme === 'dark' ? 'Dark' : 'Light' }}
          </span>
        </button>
      </div>
    </aside>

    <!-- Main content -->
    <main :class="['flex min-h-screen flex-1 flex-col transition-[padding] duration-300', contentOffsetClass]">
      <header :class="['sticky top-0 z-20 border-b backdrop-blur-xl', headerClass, borderClass]">
        <div class="mx-auto flex w-full max-w-7xl items-start justify-between gap-4 px-4 py-4 sm:px-6">
          <div class="flex min-w-0 items-start gap-3">
            <button
              class="inline-flex h-11 w-11 items-center justify-center rounded-2xl border lg:hidden"
              :class="toggleButtonClass"
              @click="sidebarOpen = true"
              aria-label="Open sidebar"
            >
              <MenuIcon class="h-5 w-5" />
            </button>
            <div class="min-w-0">
              <p class="hidden text-[11px] uppercase tracking-[0.32em] text-slate-400 sm:block">Complete HR management</p>
              <h1 class="mt-1 text-xl font-semibold tracking-tight sm:text-2xl" :class="textPrimaryClass">
              {{ currentTitle }}
            </h1>
              <p class="text-xs sm:text-sm" :class="textMutedClass">{{ currentDate }}</p>
            </div>
          </div>

          <div class="flex items-center gap-3">
            <button
              @click="toggleTheme"
              :class="['hidden items-center gap-2 rounded-2xl border px-4 py-2 text-sm font-medium transition-all hover:-translate-y-0.5 sm:flex', surfaceClass, borderClass]"
            >
              <component :is="theme === 'dark' ? SunIcon : MoonIcon" class="h-4 w-4 text-violet-500" />
              {{ theme === 'dark' ? 'Light' : 'Dark' }}
            </button>

            <div :class="['hidden items-center gap-2 rounded-2xl border px-3 py-2 md:flex', surfaceClass, borderClass]">
              <span class="h-2.5 w-2.5 rounded-full bg-emerald-500"></span>
              <span class="text-sm font-medium" :class="textPrimaryClass">Live</span>
            </div>

            <!-- User menu -->
            <div class="relative user-menu-wrapper">
              <button
                @click.stop="userMenuOpen = !userMenuOpen"
                :class="['flex items-center gap-3 rounded-2xl border px-3 py-2 shadow-sm transition-all hover:-translate-y-0.5', surfaceClass, borderClass]"
              >
                <div class="flex h-9 w-9 items-center justify-center rounded-xl bg-gradient-to-br from-violet-500 to-indigo-500 text-sm font-semibold text-white shadow-lg shadow-violet-500/20">
                  {{ auth.initials }}
                </div>
                <div class="hidden sm:block text-left">
                  <p class="text-sm font-semibold" :class="textPrimaryClass">{{ auth.fullName || 'User' }}</p>
                  <p class="text-xs" :class="textMutedClass">Admin workspace</p>
                </div>
              </button>

              <transition name="fade">
                <div
                  v-if="userMenuOpen"
                  :class="['absolute right-0 mt-2 w-56 rounded-2xl border shadow-xl backdrop-blur-xl z-50', surfaceClass, borderClass]"
                >
                  <div :class="['border-b px-4 py-3', borderClass]">
                    <p class="text-sm font-semibold" :class="textPrimaryClass">{{ auth.fullName }}</p>
                    <p class="text-xs truncate" :class="textMutedClass">{{ auth.email }}</p>
                  </div>
                  <button
                    @click="handleLogout"
                    class="flex w-full items-center gap-3 px-4 py-3 text-sm text-red-600 hover:bg-red-50 rounded-b-2xl transition-colors"
                  >
                    <svg class="h-4 w-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2">
                      <path stroke-linecap="round" stroke-linejoin="round" d="M17 16l4-4m0 0l-4-4m4 4H7m6 4v1a3 3 0 01-3 3H6a3 3 0 01-3-3V7a3 3 0 013-3h4a3 3 0 013 3v1"/>
                    </svg>
                    Sign Out
                  </button>
                </div>
              </transition>
            </div>

          </div>
        </div>
      </header>

      <div class="flex-1 overflow-y-auto">
        <div class="mx-auto w-full max-w-7xl px-4 py-4 sm:px-6 sm:py-6">
            <router-view v-slot="{ Component }">
            <transition name="slide-up" mode="out-in">
                <component :is="Component" />
            </transition>
            </router-view>
        </div>
      </div>
      <transition name="slide-right">
        <div
          v-if="toast.show"
          :class="['fixed bottom-4 right-4 z-50 flex min-w-[260px] items-center gap-3 rounded-2xl border px-4 py-3 text-sm font-medium shadow-xl sm:bottom-6 sm:right-6',
          toast.type === 'success' ? 'border-emerald-200 bg-emerald-50 text-emerald-800' :
          toast.type === 'error'   ? 'border-red-200 bg-red-50 text-red-800' :
                                      'border-blue-200 bg-blue-50 text-blue-800']"
        >
          <div :class="['h-2.5 w-2.5 rounded-full flex-shrink-0',
          toast.type === 'success' ? 'bg-emerald-500' :
          toast.type === 'error'   ? 'bg-red-500' : 'bg-blue-500']"></div>
          {{ toast.message }}
        </div>
      </transition>
    </main>
  </div>
</template>

<script setup>
import { computed, defineComponent, h, onMounted, onBeforeUnmount, provide, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '../store/auth'

const toast = ref({ show: false, message: '', type: 'success' })
let toastTimer = null

function showToast(message, type = 'success') {
  toast.value = { show: true, message, type }
  clearTimeout(toastTimer)
  toastTimer = setTimeout(() => { toast.value.show = false }, 3500)
}

provide('toast', showToast)

const auth = useAuthStore()
const route = useRoute()
const router = useRouter()

const theme = ref('light')
const sidebarOpen = ref(true)
const isDesktop = ref(true)
const userMenuOpen = ref(false)

const handleLogout = async () => {
  userMenuOpen.value = false
  await auth.signOut()
  router.push('/login')
}

function toggleTheme() {
  theme.value = theme.value === 'dark' ? 'light' : 'dark'
}

function updateViewport() {
  if (typeof window === 'undefined') return
  isDesktop.value = window.matchMedia('(min-width: 1024px)').matches
  sidebarOpen.value = isDesktop.value
}

function closeSidebarOnMobile() {
  userMenuOpen.value = false
  if (!isDesktop.value) {
    sidebarOpen.value = false
  }
}

function syncTheme(nextTheme) {
  if (typeof document === 'undefined') return
  document.documentElement.dataset.theme = nextTheme
  document.documentElement.style.colorScheme = nextTheme
  localStorage.setItem('hr-portal-theme', nextTheme)
}

onMounted(() => {
  const savedTheme = localStorage.getItem('hr-portal-theme')
  if (savedTheme === 'dark' || savedTheme === 'light') {
    theme.value = savedTheme
  } else {
    theme.value = window.matchMedia?.('(prefers-color-scheme: dark)').matches ? 'dark' : 'light'
  }
  updateViewport()
  window.addEventListener('resize', updateViewport)
})

onBeforeUnmount(() => {
  if (typeof window !== 'undefined') {
    window.removeEventListener('resize', updateViewport)
  }
})

watch(theme, syncTheme, { immediate: true })
watch(isDesktop, (nextIsDesktop) => {
  if (nextIsDesktop) {
    sidebarOpen.value = true
  }
})

// Close dropdown on outside click
function handleClickOutside(e) {
  if (!e.target.closest('.user-menu-wrapper')) {
    userMenuOpen.value = false
  }
}
onMounted(() => document.addEventListener('click', handleClickOutside))
onBeforeUnmount(() => document.removeEventListener('click', handleClickOutside))

// ── Icons (same as App.vue) ──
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

const GridIcon    = makeIcon('M4 6a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2H6a2 2 0 01-2-2V6zM14 6a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2h-2a2 2 0 01-2-2V6zM4 16a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2H6a2 2 0 01-2-2v-2zM14 16a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2h-2a2 2 0 01-2-2v-2z')
const UsersIcon   = makeIcon('M17 20h5v-2a3 3 0 00-5.356-1.857M17 20H7m10 0v-2c0-.656-.126-1.283-.356-1.857M7 20H2v-2a3 3 0 015.356-1.857M7 20v-2c0-.656.126-1.283.356-1.857m0 0a5.002 5.002 0 019.288 0M15 7a3 3 0 11-6 0 3 3 0 016 0z')
const CalIcon     = makeIcon('M8 7V3m8 4V3m-9 8h10M5 21h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v12a2 2 0 002 2z')
const LeaveIcon   = makeIcon('M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2')
const PayIcon     = makeIcon('M17 9V7a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2m2 4h10a2 2 0 002-2v-6a2 2 0 00-2-2H9a2 2 0 00-2 2v6a2 2 0 002 2zm7-5a2 2 0 11-4 0 2 2 0 014 0z')
const ChevronIcon = makeIcon('M15 19l-7-7 7-7')
const MoonIcon    = makeIcon('M21 12.8A9 9 0 1111.2 3 7 7 0 0021 12.8z')
const SunIcon     = makeIcon('M12 3v2m0 14v2m9-9h-2M5 12H3m15.364 6.364-1.414-1.414M7.05 7.05 5.636 5.636m0 12.728L7.05 16.95M16.95 7.05l1.414-1.414M12 8a4 4 0 100 8 4 4 0 000-8z')
const SettingsIcon = makeIcon('M10.325 4.317c.426-1.756 2.924-1.756 3.35 0a1.724 1.724 0 002.573 1.066c1.543-.94 3.31.826 2.37 2.37a1.724 1.724 0 001.065 2.572c1.756.426 1.756 2.924 0 3.35a1.724 1.724 0 00-1.066 2.573c.94 1.543-.826 3.31-2.37 2.37a1.724 1.724 0 00-2.572 1.065c-.426 1.756-2.924 1.756-3.35 0a1.724 1.724 0 00-2.573-1.066c-1.543.94-3.31-.826-2.37-2.37a1.724 1.724 0 00-1.065-2.572c-1.756-.426-1.756-2.924 0-3.35a1.724 1.724 0 001.066-2.573c-.94-1.543.826-3.31 2.37-2.37.996.608 2.296.07 2.572-1.065z M15 12a3 3 0 11-6 0 3 3 0 016 0z')
const MenuIcon = makeIcon('M4 6h16M4 12h16M4 18h16')
const XIcon = makeIcon('M6 18L18 6M6 6l12 12')
const SalaryIcon = makeIcon('M9 7h6m0 10v-3m-3 3h.01M9 17h.01M9 14h.01M12 14h.01M15 11h.01M12 11h.01M9 11h.01M7 21h10a2 2 0 002-2V5a2 2 0 00-2-2H7a2 2 0 00-2 2v14a2 2 0 002 2z')
const DeptIcon = makeIcon('M19 21V5a2 2 0 00-2-2H7a2 2 0 00-2 2v16m14 0h2m-2 0h-5m-9 0H3m2 0h5M9 7h1m-1 4h1m4-4h1m-1 4h1m-5 10v-5a1 1 0 011-1h2a1 1 0 011 1v5m-4 0h4')
const DesigIcon = makeIcon('M10 6H5a2 2 0 00-2 2v9a2 2 0 002 2h14a2 2 0 002-2V8a2 2 0 00-2-2h-5m-4 0V5a2 2 0 114 0v1m-4 0a2 2 0 104 0m-5 8a2 2 0 100-4 2 2 0 000 4zm0 0c1.306 0 2.417.835 2.83 2M9 14a3.001 3.001 0 00-2.83 2M15 11h3m-3 4h2')
const LeaveTypeIcon = makeIcon('M7 7h.01M7 3h5c.512 0 1.024.195 1.414.586l7 7a2 2 0 010 2.828l-7 7a2 2 0 01-2.828 0l-7-7A1.994 1.994 0 013 12V7a4 4 0 014-4z')

const navItems = [
  { path: '/', label: 'Dashboard', icon: GridIcon },
  { path: '/employees', label: 'Employees', icon: UsersIcon },
  { path: '/attendance', label: 'Attendance', icon: CalIcon },
  { path: '/leave', label: 'Leave', icon: LeaveIcon },
  { path: '/payroll', label: 'Payroll', icon: PayIcon },
  { path: '/salary-structures', label: 'Salary Structure', icon: SalaryIcon },
  { path: '/departments', label: 'Departments', icon: DeptIcon },
  { path: '/designations', label: 'Designations', icon: DesigIcon },
  { path: '/leave-types', label: 'Leave Types', icon: LeaveTypeIcon },
  { path: '/settings',   label: 'Settings',   icon: SettingsIcon }
]

const titles = {
  '/': 'Dashboard',
  '/employees': 'Employees',
  '/attendance': 'Attendance',
  '/leave': 'Leave Management',
  '/payroll': 'Payroll',
  '/salary-structures': 'Salary Structures',
  '/departments': 'Departments',
  '/designations': 'Designations',
  '/leave-types': 'Leave Types',
  '/settings': 'User Management' 
}

const currentTitle = computed(() => {
  // Handle dynamic routes like /employees/:id
  if (route.path.startsWith('/employees/')) return 'Employee Detail'
  return titles[route.path] || 'HR Portal'
})
const currentDate = computed(() =>
  new Date().toLocaleDateString('en-IN', {
    weekday: 'long', year: 'numeric', month: 'long', day: 'numeric'
  })
)

// Theme classes
const appClass = computed(() => theme.value === 'dark' ? 'bg-slate-950 text-slate-100' : 'bg-slate-50 text-slate-900')
const surfaceClass = computed(() => theme.value === 'dark' ? 'bg-slate-950/80 text-slate-100' : 'bg-white/80 text-slate-900')
const borderClass = computed(() => theme.value === 'dark' ? 'border-slate-800/80' : 'border-slate-200/80')
const sidebarClass = computed(() => [
  'fixed inset-y-0 left-0 z-40 flex h-screen flex-col border-r backdrop-blur-xl transition-all duration-300',
  theme.value === 'dark' ? 'bg-slate-950/90 text-slate-100' : 'bg-white/90 text-slate-900',
  borderClass.value
].join(' '))
const headerClass = computed(() => theme.value === 'dark' ? 'bg-slate-950/75' : 'bg-white/75')
const textPrimaryClass = computed(() => theme.value === 'dark' ? 'text-slate-100' : 'text-slate-900')
const textMutedClass = computed(() => theme.value === 'dark' ? 'text-slate-400' : 'text-slate-500')
const toggleButtonClass = computed(() =>
  theme.value === 'dark' ? 'border-slate-800 bg-slate-900/80 text-slate-200 hover:bg-slate-800' : 'border-slate-200 bg-white text-slate-500 hover:bg-slate-50'
)
const chipClass = computed(() => theme.value === 'dark' ? 'bg-violet-500/20 text-violet-200' : 'bg-violet-50 text-violet-700')
const activeNavClass = computed(() => theme.value === 'dark' ? 'bg-violet-500/15 text-violet-200' : 'bg-violet-50 text-violet-700')
const inactiveNavClass = computed(() =>
  theme.value === 'dark' ? 'text-slate-400 hover:bg-slate-900 hover:text-slate-100' : 'text-slate-500 hover:bg-slate-50 hover:text-slate-700'
)
const sidebarWidthClass = computed(() =>
  isDesktop.value ? (sidebarOpen.value ? 'w-72' : 'w-[5.25rem]') : 'w-72'
)
const sidebarVisibilityClass = computed(() =>
  isDesktop.value ? 'translate-x-0' : (sidebarOpen.value ? 'translate-x-0' : '-translate-x-full')
)
const contentOffsetClass = computed(() =>
  isDesktop.value ? (sidebarOpen.value ? 'lg:pl-72' : 'lg:pl-[5.25rem]') : ''
)
</script>

<style scoped>
.fade-enter-active, .fade-leave-active { transition: opacity 0.2s ease; }
.fade-enter-from, .fade-leave-to { opacity: 0; }

.slide-up-enter-active {
  transition: all 0.25s cubic-bezier(0.4, 0, 0.2, 1);
}
.slide-up-leave-active {
  transition: all 0.15s ease-in;
}
.slide-up-enter-from {
  opacity: 0;
  transform: translateY(12px);
}
.slide-up-leave-to {
  opacity: 0;
  transform: translateY(-6px);
}
</style>
