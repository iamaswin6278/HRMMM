<template>
  <div class="space-y-6">

    <!-- Hero greeting -->
    <div class="relative overflow-hidden rounded-3xl bg-gradient-to-br from-emerald-500 via-teal-500 to-cyan-600 p-8 text-white shadow-xl shadow-emerald-500/20">
      <div class="absolute -right-12 -top-12 h-48 w-48 rounded-full bg-white/10 blur-3xl"></div>
      <div class="absolute -bottom-12 -left-12 h-48 w-48 rounded-full bg-white/10 blur-3xl"></div>

      <div class="relative z-10 flex items-center justify-between">
        <div>
          <p class="text-sm text-white/80">{{ greeting }},</p>
          <h2 class="mt-1 text-3xl font-bold">{{ firstName }} 👋</h2>
          <p class="mt-2 text-sm text-white/85">
            {{ summary.profile?.designation }} · {{ summary.profile?.department }}
          </p>
        </div>
        <div class="hidden md:block">
          <div class="flex h-20 w-20 items-center justify-center rounded-3xl bg-white/20 text-2xl font-bold backdrop-blur-sm">
            {{ initials }}
          </div>
        </div>
      </div>
    </div>

    <!-- Stat cards -->
    <div v-if="loading" class="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
      <div v-for="i in 4" :key="i" class="h-32 animate-pulse rounded-2xl border border-slate-100 bg-white p-5">
        <div class="h-4 w-24 rounded bg-slate-100"></div>
        <div class="mt-4 h-8 w-16 rounded bg-slate-100"></div>
      </div>
    </div>

    <div v-else class="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
      <StatCard
        label="Today's Status"
        :value="summary.today_status"
        icon="check"
        :color="summary.today_status === 'Present' ? 'emerald' : 'slate'"
      />
      <StatCard
        label="Days Present (Month)"
        :value="summary.month_present || 0"
        icon="calendar"
        color="violet"
      />
      <StatCard
        label="Pending Leave Requests"
        :value="summary.pending_leaves || 0"
        icon="clock"
        color="amber"
      />
      <StatCard
        label="Last Net Salary"
        :value="summary.last_slip ? '₹' + Number(summary.last_slip.net_salary).toLocaleString('en-IN') : '—'"
        icon="cash"
        color="blue"
      />
    </div>

    <!-- Quick actions -->
    <div class="rounded-2xl border border-slate-100 bg-white p-6">
      <h3 class="mb-4 text-sm font-semibold text-slate-700">Quick Actions</h3>
      <div class="grid gap-3 sm:grid-cols-3">
        <router-link to="/me/attendance"
          class="flex items-center gap-3 rounded-2xl border border-emerald-100 bg-emerald-50 px-4 py-3 text-sm font-medium text-emerald-700 transition-all hover:-translate-y-0.5 hover:shadow-sm">
          <span class="flex h-9 w-9 items-center justify-center rounded-xl bg-emerald-500/20 text-emerald-700">📅</span>
          View Attendance
        </router-link>
        <router-link to="/me/leave"
          class="flex items-center gap-3 rounded-2xl border border-amber-100 bg-amber-50 px-4 py-3 text-sm font-medium text-amber-700 transition-all hover:-translate-y-0.5 hover:shadow-sm">
          <span class="flex h-9 w-9 items-center justify-center rounded-xl bg-amber-500/20 text-amber-700">✈️</span>
          Apply for Leave
        </router-link>
        <router-link to="/me/payslips"
          class="flex items-center gap-3 rounded-2xl border border-blue-100 bg-blue-50 px-4 py-3 text-sm font-medium text-blue-700 transition-all hover:-translate-y-0.5 hover:shadow-sm">
          <span class="flex h-9 w-9 items-center justify-center rounded-xl bg-blue-500/20 text-blue-700">💰</span>
          View Payslips
        </router-link>
      </div>
    </div>

    <!-- Profile snippet -->
    <div class="rounded-2xl border border-slate-100 bg-white p-6">
      <div class="mb-4 flex items-center justify-between">
        <h3 class="text-sm font-semibold text-slate-700">My Information</h3>
        <router-link to="/me/profile" class="text-xs font-medium text-emerald-600 hover:underline">
          View Profile →
        </router-link>
      </div>
      <div class="grid gap-3 sm:grid-cols-2">
        <InfoRow label="Employee ID" :value="summary.employee_id" />
        <InfoRow label="Email" :value="summary.profile?.email" />
        <InfoRow label="Phone" :value="summary.profile?.phone" />
        <InfoRow label="Joined" :value="formatDate(summary.profile?.joining_date)" />
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, defineComponent, h } from 'vue'
import { useAuthStore } from '../../store/auth'
import { getMySummary } from '../../api'

const auth = useAuthStore()
const summary = ref({})
const loading = ref(true)

const firstName = computed(() => (auth.fullName || 'Friend').split(' ')[0])
const initials  = computed(() => auth.initials)

const greeting = computed(() => {
  const hr = new Date().getHours()
  if (hr < 12) return 'Good morning'
  if (hr < 17) return 'Good afternoon'
  return 'Good evening'
})

const formatDate = d => d ? new Date(d).toLocaleDateString('en-IN', { day: '2-digit', month: 'short', year: 'numeric' }) : '—'

onMounted(async () => {
  try {
    summary.value = await getMySummary()
  } catch (e) {
    console.error('Dashboard load failed:', e)
  } finally {
    loading.value = false
  }
})

const StatCard = defineComponent({
  props: ['label', 'value', 'color'],
  setup(props) {
    const colors = {
      emerald: 'bg-emerald-50 border-emerald-100 text-emerald-700',
      violet:  'bg-violet-50 border-violet-100 text-violet-700',
      amber:   'bg-amber-50 border-amber-100 text-amber-700',
      blue:    'bg-blue-50 border-blue-100 text-blue-700',
      slate:   'bg-slate-50 border-slate-100 text-slate-700'
    }
    return () => h('div', { class: `rounded-2xl border bg-white p-5 transition-all hover:-translate-y-0.5 hover:shadow-md` }, [
      h('div', { class: `inline-flex rounded-xl px-2.5 py-1 text-[10px] font-semibold uppercase tracking-wide ${colors[props.color]}` }, props.label),
      h('p', { class: 'mt-3 text-2xl font-bold text-slate-800' }, String(props.value))
    ])
  }
})

const InfoRow = defineComponent({
  props: ['label', 'value'],
  setup(props) {
    return () => h('div', { class: 'flex items-center justify-between rounded-xl border border-slate-100 px-4 py-2.5' }, [
      h('span', { class: 'text-xs text-slate-500' }, props.label),
      h('span', { class: 'text-sm font-medium text-slate-800' }, props.value || '—')
    ])
  }
})
</script>