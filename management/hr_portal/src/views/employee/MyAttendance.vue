<template>
  <div class="space-y-4">
    <div class="flex items-center justify-between">
      <input
        v-model="filterMonth"
        type="month"
        @change="load"
        class="rounded-xl border border-slate-200 bg-white px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-emerald-300"
      />
      <div class="flex gap-2 text-xs">
        <span class="rounded-full bg-emerald-50 px-3 py-1 font-medium text-emerald-700">
          Present: {{ count('Present') }}
        </span>
        <span class="rounded-full bg-red-50 px-3 py-1 font-medium text-red-700">
          Absent: {{ count('Absent') }}
        </span>
        <span class="rounded-full bg-amber-50 px-3 py-1 font-medium text-amber-700">
          Half Day: {{ count('Half Day') }}
        </span>
      </div>
    </div>

    <div class="overflow-hidden rounded-2xl border border-slate-100 bg-white">
      <table class="w-full text-sm">
        <thead>
          <tr class="border-b border-slate-100 bg-slate-50">
            <th class="px-5 py-3 text-left text-xs font-medium uppercase tracking-wide text-slate-500">Date</th>
            <th class="px-4 py-3 text-left text-xs font-medium uppercase tracking-wide text-slate-500">Day</th>
            <th class="px-4 py-3 text-left text-xs font-medium uppercase tracking-wide text-slate-500">Status</th>
          </tr>
        </thead>
        <tbody>
          <tr v-if="loading">
            <td colspan="3" class="py-10 text-center text-slate-400">Loading…</td>
          </tr>
          <tr v-else-if="!records.length">
            <td colspan="3" class="py-10 text-center text-slate-400">No attendance records for this month</td>
          </tr>
          <tr v-else v-for="row in records" :key="row.name" class="border-b border-slate-50 transition-colors hover:bg-slate-50">
            <td class="px-5 py-3 text-slate-700">{{ formatDate(row.date) }}</td>
            <td class="px-4 py-3 text-xs text-slate-500">{{ dayOfWeek(row.date) }}</td>
            <td class="px-4 py-3">
              <span :class="['inline-flex rounded-full px-2.5 py-0.5 text-xs font-medium',
                row.status === 'Present' ? 'bg-emerald-50 text-emerald-700' :
                row.status === 'Absent'  ? 'bg-red-50 text-red-600' :
                                            'bg-amber-50 text-amber-700']">
                {{ row.status }}
              </span>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { getAttendance } from '../../api'

const records = ref([])
const loading = ref(true)
const filterMonth = ref(new Date().toISOString().slice(0, 7))

async function load() {
  loading.value = true
  const [y, m] = filterMonth.value.split('-')
  try {
    const res = await getAttendance({ month: m, year: y, page_size: 50 })
    records.value = res.data || []
  } finally {
    loading.value = false
  }
}

const formatDate = d => new Date(d).toLocaleDateString('en-IN', { day: '2-digit', month: 'short', year: 'numeric' })
const dayOfWeek  = d => new Date(d).toLocaleDateString('en-IN', { weekday: 'long' })
const count = status => records.value.filter(r => r.status === status).length

onMounted(load)
</script>