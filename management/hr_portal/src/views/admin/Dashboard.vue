<template>
  <div class="space-y-6 p-2 sm:p-4 md:p-6">

    <!-- Stat cards -->
    <div class="grid grid-cols-2 gap-3 sm:gap-4 xl:grid-cols-5">
      <div v-for="(card, i) in statCards" :key="card.label"
        :class="['bg-white rounded-2xl border border-slate-100 p-4 sm:p-5 flex flex-col gap-2 sm:gap-3 transition-all duration-300',
                 loading ? 'animate-pulse' : 'hover:shadow-md hover:-translate-y-0.5']"
        :style="{ animationDelay: `${i * 60}ms` }"
      >
        <div :class="['w-8 h-8 sm:w-9 sm:h-9 rounded-xl flex items-center justify-center', card.iconBg]">
          <component :is="card.icon" :class="['w-4 h-4 sm:w-5 sm:h-5', card.iconColor]" />
        </div>
        <div>
          <p class="text-lg sm:text-2xl font-semibold text-slate-800">
            {{ loading ? '—' : card.format ? card.format(card.value) : card.value }}
          </p>
          <p class="text-[10px] sm:text-xs text-slate-400 mt-0.5">{{ card.label }}</p>
        </div>
      </div>
    </div>

    <!-- Charts row -->
    <div class="grid grid-cols-1 gap-4 lg:grid-cols-2">

      <!-- Department bar chart -->
      <div class="bg-white rounded-2xl border border-slate-100 p-5">
        <h3 class="text-sm font-semibold text-slate-700 mb-4">Employees by Department</h3>
        <div v-if="loading" class="space-y-2">
          <div v-for="i in 4" :key="i" class="h-8 bg-slate-100 rounded animate-pulse"></div>
        </div>
          <div v-else class="space-y-3">
          <div v-for="dept in stats.dept_chart" :key="dept.department" class="flex flex-col gap-2 sm:flex-row sm:items-center sm:gap-3">
            <span class="w-full truncate text-xs text-slate-500 sm:w-24">{{ dept.department }}</span>
            <div class="h-2 flex-1 rounded-full bg-slate-100">
              <div class="bg-violet-500 h-2 rounded-full transition-all duration-700"
                :style="{ width: `${(dept.count / maxDept) * 100}%` }"></div>
            </div>
            <span class="w-full text-right text-xs font-medium text-slate-600 sm:w-5">{{ dept.count }}</span>
          </div>
        </div>
      </div>

      <!-- Monthly payroll line chart -->
      <div class="overflow-hidden rounded-2xl border border-slate-100 bg-white p-5">
        <h3 class="text-sm font-semibold text-slate-700 mb-4">Monthly Payroll (₹)</h3>
        <div v-if="loading" class="h-40 bg-slate-100 rounded animate-pulse"></div>
        <div v-else-if="stats.monthly_chart?.length" class="relative h-40">
          <svg class="w-full h-full" viewBox="0 0 400 140" preserveAspectRatio="none">
            <defs>
              <linearGradient id="areaGrad" x1="0" y1="0" x2="0" y2="1">
                <stop offset="0%" stop-color="#7c3aed" stop-opacity="0.15"/>
                <stop offset="100%" stop-color="#7c3aed" stop-opacity="0"/>
              </linearGradient>
            </defs>
            <path :d="areaPath" fill="url(#areaGrad)"/>
            <path :d="linePath" fill="none" stroke="#7c3aed" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
            <circle v-for="(pt, i) in chartPoints" :key="i"
              :cx="pt.x" :cy="pt.y" r="3" fill="#7c3aed"/>
          </svg>
          <div class="flex justify-between mt-1">
            <span v-for="pt in chartPoints" :key="pt.month"
              class="text-[10px] text-slate-400">{{ pt.month.slice(0,3) }}</span>
          </div>
        </div>
        <div v-else class="h-40 flex items-center justify-center text-sm text-slate-400">
          No payroll data yet
        </div>
      </div>
    </div>

    <!-- Quick actions - 2x2 grid on mobile -->
    <div class="overflow-hidden rounded-2xl border border-slate-100 bg-white p-4 sm:p-5">
      <h3 class="text-sm font-semibold text-slate-700 mb-4">Quick Actions</h3>
      <div class="grid grid-cols-2 gap-3 xl:grid-cols-4">
        <router-link v-for="action in quickActions" :key="action.label"
          :to="action.to"
          :class="['flex items-center gap-2 px-3 sm:px-4 py-3 rounded-xl text-sm font-medium border transition-all duration-150 hover:shadow-sm hover:-translate-y-0.5', action.cls]"
        >
          <component :is="action.icon" class="w-4 h-4 flex-shrink-0" />
          <span class="hidden sm:inline">{{ action.label }}</span>
          <span class="sm:hidden text-xs">{{ action.short }}</span>
        </router-link>
      </div>
    </div>

  </div>
</template>

<script setup>
import { ref, computed, onMounted, defineComponent, h } from 'vue'
import { getDashboardStats } from '../../api'

const loading = ref(true)
const stats   = ref({ stats: {}, dept_chart: [], monthly_chart: [] })

const formatINR = n => '₹' + Number(n || 0).toLocaleString('en-IN', { maximumFractionDigits: 0 })

const statCards = computed(() => [
  { label: 'Total Employees', value: stats.value.stats?.total_employees, iconBg: 'bg-violet-50', iconColor: 'text-violet-600', icon: UsersIcon },
  { label: 'Present Today',   value: stats.value.stats?.present_today,   iconBg: 'bg-emerald-50', iconColor: 'text-emerald-600', icon: CheckIcon },
  { label: 'Absent Today',    value: stats.value.stats?.absent_today,    iconBg: 'bg-red-50', iconColor: 'text-red-500', icon: XIcon },
  { label: 'Pending Leaves',  value: stats.value.stats?.pending_leaves,  iconBg: 'bg-amber-50', iconColor: 'text-amber-600', icon: ClockIcon },
  { label: 'Payroll This Month', value: stats.value.stats?.total_payroll, iconBg: 'bg-blue-50', iconColor: 'text-blue-600', icon: CoinIcon, format: formatINR },
])

const maxDept = computed(() => Math.max(...(stats.value.dept_chart?.map(d => d.count) || [1])))

const chartPoints = computed(() => {
  const data = stats.value.monthly_chart || []
  if (!data.length) return []
  const max = Math.max(...data.map(d => d.total), 1)
  return data.map((d, i) => ({
    x: (i / (data.length - 1 || 1)) * 380 + 10,
    y: 130 - (d.total / max) * 120,
    month: d.month,
    total: d.total
  }))
})

const linePath = computed(() => {
  const pts = chartPoints.value
  if (!pts.length) return ''
  return pts.map((p, i) => `${i === 0 ? 'M' : 'L'}${p.x},${p.y}`).join(' ')
})

const areaPath = computed(() => {
  const pts = chartPoints.value
  if (!pts.length) return ''
  const line = pts.map((p, i) => `${i === 0 ? 'M' : 'L'}${p.x},${p.y}`).join(' ')
  return `${line} L${pts[pts.length-1].x},140 L${pts[0].x},140 Z`
})

onMounted(async () => {
  try {
    stats.value = await getDashboardStats()
  } finally {
    loading.value = false
  }
})

const makeIcon = d =>
  defineComponent({
    name: 'InlineIcon',
    inheritAttrs: false,
    setup(_, { attrs }) {
      return () =>
        h(
          'svg',
          {
            ...attrs,
            fill: 'none',
            viewBox: '0 0 24 24',
            stroke: 'currentColor',
            'stroke-width': '1.8',
            xmlns: 'http://www.w3.org/2000/svg'
          },
          [h('path', { 'stroke-linecap': 'round', 'stroke-linejoin': 'round', d })]
        )
    }
  })

// Inline SVG icon components
const UsersIcon = makeIcon('M17 20h5v-2a3 3 0 00-5.356-1.857M17 20H7m10 0v-2c0-.656-.126-1.283-.356-1.857M7 20H2v-2a3 3 0 015.356-1.857M7 20v-2c0-.656.126-1.283.356-1.857m0 0a5.002 5.002 0 019.288 0M15 7a3 3 0 11-6 0 3 3 0 016 0z')
const CheckIcon = makeIcon('M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z')
const XIcon = makeIcon('M10 14l2-2m0 0l2-2m-2 2l-2-2m2 2l2 2m7-2a9 9 0 11-18 0 9 9 0 0118 0z')
const ClockIcon = makeIcon('M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z')
const CoinIcon = makeIcon('M12 8c-1.657 0-3 .895-3 2s1.343 2 3 2 3 .895 3 2-1.343 2-3 2m0-8c1.11 0 2.08.402 2.599 1M12 8V7m0 1v8m0 0v1m0-1c-1.11 0-2.08-.402-2.599-1M21 12a9 9 0 11-18 0 9 9 0 0118 0z')
const PlusIcon = makeIcon('M12 4v16m8-8H4')

const quickActions = [
  { label: 'Add Employee',    short: 'Employee',    to: '/employees',  icon: PlusIcon,  cls: 'bg-violet-50 text-violet-700 border-violet-100 hover:bg-violet-100' },
  { label: 'Mark Attendance', short: 'Attendance',  to: '/attendance', icon: CheckIcon, cls: 'bg-emerald-50 text-emerald-700 border-emerald-100 hover:bg-emerald-100' },
  { label: 'Apply Leave',     short: 'Leave',       to: '/leave',      icon: ClockIcon, cls: 'bg-amber-50 text-amber-700 border-amber-100 hover:bg-amber-100' },
  { label: 'Run Payroll',     short: 'Payroll',     to: '/payroll',    icon: CoinIcon,  cls: 'bg-blue-50 text-blue-700 border-blue-100 hover:bg-blue-100' },
]
</script>
