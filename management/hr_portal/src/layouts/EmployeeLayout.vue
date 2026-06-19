<template>
  <div class="min-h-screen overflow-x-hidden" :data-theme="theme" :class="appClass">
    <button
      v-if="sidebarOpen && !isDesktop"
      class="fixed inset-0 z-30 bg-slate-950/40 backdrop-blur-sm lg:hidden"
      @click="sidebarOpen = false"
      aria-label="Close sidebar"
    />

    <!-- Left nav -->
    <aside :class="[sidebarClass, sidebarVisibilityClass]">
      <div :class="['flex items-center gap-3 border-b px-5 py-6', borderClass]">
        <div class="flex h-10 w-10 items-center justify-center rounded-2xl bg-gradient-to-br from-emerald-500 to-teal-500 text-white shadow-lg shadow-emerald-500/25">
          <UserIcon class="h-5 w-5" />
        </div>
        <div v-if="sidebarOpen" class="min-w-0">
          <p class="text-[11px] uppercase tracking-[0.28em] text-slate-400">Self Service</p>
          <p class="truncate text-sm font-semibold" :class="textPrimaryClass">My Portal</p>
        </div>
      </div>

      <nav class="flex-1 space-y-1 px-3 py-4">
        <router-link
          v-for="item in navItems"
          :key="item.path"
          :to="item.path"
          @click="closeSidebarOnMobile"
          :class="[
            'flex items-center gap-3 rounded-2xl px-3 py-2.5 text-sm font-medium transition-all',
            $route.path === item.path ? activeNavClass : inactiveNavClass
          ]"
        >
          <component :is="item.icon" class="h-5 w-5 flex-shrink-0" />
          <span v-if="sidebarOpen" class="whitespace-nowrap">{{ item.label }}</span>
        </router-link>
      </nav>

      <div :class="['border-t p-3', borderClass]">
        <button
          @click="toggleTheme"
          :class="['flex w-full items-center justify-between rounded-2xl border px-3 py-2.5 text-sm transition-all', surfaceClass, borderClass]"
        >
          <div class="flex items-center gap-3">
            <component :is="theme === 'dark' ? SunIcon : MoonIcon" class="h-5 w-5 text-emerald-500" />
            <div v-if="sidebarOpen" class="text-left">
              <p class="text-sm font-medium" :class="textPrimaryClass">Theme</p>
              <p class="text-xs" :class="textMutedClass">{{ theme === 'dark' ? 'Dark' : 'Light' }}</p>
            </div>
          </div>
        </button>
      </div>
    </aside>

    <!-- Main -->
    <main :class="['flex min-h-screen flex-1 flex-col transition-[padding] duration-300', contentOffsetClass]">
      <header :class="['sticky top-0 z-20 border-b backdrop-blur-xl', headerClass, borderClass]">
        <div class="mx-auto flex w-full max-w-5xl items-start justify-between gap-4 px-4 py-4 sm:px-6">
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
              <p class="hidden text-[11px] uppercase tracking-[0.32em] text-slate-400 sm:block">Employee Self-Service</p>
              <h1 class="mt-1 text-xl font-semibold tracking-tight sm:text-2xl" :class="textPrimaryClass">
              {{ currentTitle }}
            </h1>
            </div>
          </div>

          <div class="flex items-center gap-3">
            <div class="relative user-menu-wrapper">
              <button
                @click.stop="userMenuOpen = !userMenuOpen"
                :class="['flex items-center gap-3 rounded-2xl border px-3 py-2 shadow-sm transition-all hover:-translate-y-0.5', surfaceClass, borderClass]"
              >
                <div class="flex h-9 w-9 items-center justify-center rounded-xl bg-gradient-to-br from-emerald-500 to-teal-500 text-sm font-semibold text-white">
                  {{ auth.initials }}
                </div>
                <div class="hidden sm:block text-left">
                  <p class="text-sm font-semibold" :class="textPrimaryClass">{{ auth.fullName || 'User' }}</p>
                  <p class="text-xs" :class="textMutedClass">Employee</p>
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
        <div class="mx-auto w-full max-w-5xl px-4 py-4 sm:px-6 sm:py-6">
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
  document.documentElement.dataset.theme = nextTheme
  document.documentElement.style.colorScheme = nextTheme
  localStorage.setItem('hr-portal-theme', nextTheme)
}

onMounted(() => {
  const saved = localStorage.getItem('hr-portal-theme')
  if (saved === 'dark' || saved === 'light') theme.value = saved
  updateViewport()
  window.addEventListener('resize', updateViewport)
})

onBeforeUnmount(() => {
  if (typeof window !== 'undefined') {
    window.removeEventListener('resize', updateViewport)
  }
})

watch(theme, syncTheme, { immediate: true })

function handleClickOutside(e) {
  if (!e.target.closest('.user-menu-wrapper')) userMenuOpen.value = false
}
onMounted(() => document.addEventListener('click', handleClickOutside))
onBeforeUnmount(() => document.removeEventListener('click', handleClickOutside))

// Icons
const makeIcon = d => defineComponent({
  name: 'InlineIcon',
  inheritAttrs: false,
  setup(_, { attrs }) {
    return () => h('svg', { ...attrs, fill: 'none', viewBox: '0 0 24 24', stroke: 'currentColor', 'stroke-width': '1.8' }, [
      h('path', { 'stroke-linecap': 'round', 'stroke-linejoin': 'round', d })
    ])
  }
})

const UserIcon    = makeIcon('M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z')
const GridIcon    = makeIcon('M4 6a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2H6a2 2 0 01-2-2V6zM14 6a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2h-2a2 2 0 01-2-2V6zM4 16a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2H6a2 2 0 01-2-2v-2zM14 16a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2h-2a2 2 0 01-2-2v-2z')
const CalIcon     = makeIcon('M8 7V3m8 4V3m-9 8h10M5 21h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v12a2 2 0 002 2z')
const LeaveIcon   = makeIcon('M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2')
const PayIcon     = makeIcon('M17 9V7a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2m2 4h10a2 2 0 002-2v-6a2 2 0 00-2-2H9a2 2 0 00-2 2v6a2 2 0 002 2zm7-5a2 2 0 11-4 0 2 2 0 014 0z')
const MoonIcon    = makeIcon('M21 12.8A9 9 0 1111.2 3 7 7 0 0021 12.8z')
const SunIcon     = makeIcon('M12 3v2m0 14v2m9-9h-2M5 12H3m15.364 6.364-1.414-1.414M7.05 7.05 5.636 5.636m0 12.728L7.05 16.95M16.95 7.05l1.414-1.414M12 8a4 4 0 100 8 4 4 0 000-8z')
const MenuIcon    = makeIcon('M4 6h16M4 12h16M4 18h16')

const navItems = [
  { path: '/me',            label: 'Dashboard',  icon: GridIcon },
  { path: '/me/attendance', label: 'Attendance', icon: CalIcon },
  { path: '/me/leave',      label: 'My Leave',   icon: LeaveIcon },
  { path: '/me/payslips',   label: 'Payslips',   icon: PayIcon },
  { path: '/me/profile',    label: 'Profile',    icon: UserIcon }   // ✅ NEW
]

const titles = {
  '/me': 'My Dashboard',
  '/me/attendance': 'My Attendance',
  '/me/leave': 'My Leave',
  '/me/payslips': 'My Payslips',
  '/me/profile': 'My Profile'      // ✅ NEW
}

const currentTitle = computed(() => titles[route.path] || 'My Portal')

// Theme
const appClass = computed(() => theme.value === 'dark' ? 'bg-slate-950 text-slate-100' : 'bg-slate-50 text-slate-900')
const surfaceClass = computed(() => theme.value === 'dark' ? 'bg-slate-950/80 text-slate-100' : 'bg-white/80 text-slate-900')
const borderClass = computed(() => theme.value === 'dark' ? 'border-slate-800/80' : 'border-slate-200/80')
const headerClass = computed(() => theme.value === 'dark' ? 'bg-slate-950/75' : 'bg-white/75')
const textPrimaryClass = computed(() => theme.value === 'dark' ? 'text-slate-100' : 'text-slate-900')
const textMutedClass = computed(() => theme.value === 'dark' ? 'text-slate-400' : 'text-slate-500')
const activeNavClass = computed(() => theme.value === 'dark' ? 'bg-emerald-500/15 text-emerald-200' : 'bg-emerald-50 text-emerald-700')
const inactiveNavClass = computed(() =>
  theme.value === 'dark' ? 'text-slate-400 hover:bg-slate-900 hover:text-slate-100' : 'text-slate-500 hover:bg-slate-50 hover:text-slate-700'
)
const toggleButtonClass = computed(() =>
  theme.value === 'dark' ? 'border-slate-800 bg-slate-900/80 text-slate-200 hover:bg-slate-800' : 'border-slate-200 bg-white text-slate-500 hover:bg-slate-50'
)
const sidebarVisibilityClass = computed(() =>
  isDesktop.value ? 'translate-x-0' : (sidebarOpen.value ? 'translate-x-0' : '-translate-x-full')
)
const sidebarClass = computed(() => [
  'fixed inset-y-0 left-0 z-40 flex h-screen w-64 flex-col border-r backdrop-blur-xl transition-transform duration-300',
  theme.value === 'dark' ? 'bg-slate-950/90 text-slate-100' : 'bg-white/90 text-slate-900',
  borderClass.value
].join(' '))
const contentOffsetClass = computed(() => (isDesktop.value ? 'lg:pl-64' : ''))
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
