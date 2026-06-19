<template>
  <div class="space-y-4">
    <div class="flex items-center justify-between">
      <div class="flex gap-2">
        <button v-for="s in ['', 'Pending', 'Approved', 'Rejected']" :key="s"
          @click="filterStatus = s; load()"
          :class="['rounded-lg border px-3 py-1.5 text-xs font-medium transition-all',
            filterStatus === s ? 'border-emerald-600 bg-emerald-600 text-white' : 'border-slate-200 text-slate-500 hover:bg-slate-50']">
          {{ s || 'All' }}
        </button>
      </div>
      <button @click="showApply = true"
        class="flex items-center gap-2 rounded-xl bg-emerald-600 px-4 py-2 text-sm font-medium text-white transition-all hover:bg-emerald-700 hover:shadow-md active:scale-95">
        <svg class="h-4 w-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2">
          <path stroke-linecap="round" stroke-linejoin="round" d="M12 4v16m8-8H4"/>
        </svg>
        Apply Leave
      </button>
    </div>

    <div class="overflow-hidden rounded-2xl border border-slate-100 bg-white">
      <table class="w-full text-sm">
        <thead>
          <tr class="border-b border-slate-100 bg-slate-50">
            <th class="px-5 py-3 text-left text-xs font-medium uppercase tracking-wide text-slate-500">Type</th>
            <th class="px-4 py-3 text-left text-xs font-medium uppercase tracking-wide text-slate-500">Duration</th>
            <th class="px-4 py-3 text-left text-xs font-medium uppercase tracking-wide text-slate-500">Days</th>
            <th class="px-4 py-3 text-left text-xs font-medium uppercase tracking-wide text-slate-500">Status</th>
          </tr>
        </thead>
        <tbody>
          <tr v-if="loading"><td colspan="4" class="py-10 text-center text-slate-400">Loading…</td></tr>
          <tr v-else-if="!records.length"><td colspan="4" class="py-10 text-center text-slate-400">No leave requests yet</td></tr>
          <tr v-else v-for="row in records" :key="row.name" class="border-b border-slate-50 transition-colors hover:bg-slate-50">
            <td class="px-5 py-3 font-medium text-slate-700">{{ row.leave_type }}</td>
            <td class="px-4 py-3 text-xs text-slate-500">{{ formatDate(row.from_date) }} → {{ formatDate(row.to_date) }}</td>
            <td class="px-4 py-3 font-medium text-slate-700">{{ row.total_days }}d</td>
            <td class="px-4 py-3">
              <span :class="['inline-flex rounded-full px-2.5 py-0.5 text-xs font-medium',
                row.status === 'Approved' ? 'bg-emerald-50 text-emerald-700' :
                row.status === 'Rejected' ? 'bg-red-50 text-red-600' :
                                             'bg-amber-50 text-amber-700']">
                {{ row.status }}
              </span>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <!-- Apply modal -->
    <div v-if="showApply" class="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/40 backdrop-blur-sm" @click.self="showApply = false">
      <div class="mx-4 w-full max-w-sm rounded-2xl bg-white p-6 shadow-xl">
        <h2 class="mb-4 text-base font-semibold text-slate-800">Apply for Leave</h2>
        <form @submit.prevent="submitLeave" class="space-y-3">
          <div>
            <label class="mb-1 block text-xs font-medium text-slate-600">Leave Type *</label>
            <select v-model="form.leave_type" required class="w-full rounded-xl border border-slate-200 px-3 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-emerald-300">
              <option value="">Select</option>
              <option v-for="l in leaveTypes" :key="l.leave_name" :value="l.leave_name">{{ l.leave_name }} ({{ l.allowed_days }}d)</option>
            </select>
          </div>
          <div class="grid grid-cols-2 gap-3">
            <div>
              <label class="mb-1 block text-xs font-medium text-slate-600">From *</label>
              <input v-model="form.from_date" type="date" required class="w-full rounded-xl border border-slate-200 px-3 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-emerald-300"/>
            </div>
            <div>
              <label class="mb-1 block text-xs font-medium text-slate-600">To *</label>
              <input v-model="form.to_date" type="date" required class="w-full rounded-xl border border-slate-200 px-3 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-emerald-300"/>
            </div>
          </div>
          <div v-if="calcDays > 0" class="rounded-xl bg-emerald-50 px-3 py-2 text-xs font-medium text-emerald-700">
            Total: {{ calcDays }} day(s)
          </div>
          <div>
            <label class="mb-1 block text-xs font-medium text-slate-600">Reason</label>
            <textarea v-model="form.reason" rows="2" class="w-full resize-none rounded-xl border border-slate-200 px-3 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-emerald-300"></textarea>
          </div>
          <div class="flex gap-3 pt-1">
            <button type="button" @click="showApply = false" class="flex-1 rounded-xl border border-slate-200 px-4 py-2.5 text-sm text-slate-600 hover:bg-slate-50">Cancel</button>
            <button type="submit" :disabled="saving" class="flex-1 rounded-xl bg-emerald-600 px-4 py-2.5 text-sm font-medium text-white transition-all hover:bg-emerald-700 active:scale-95 disabled:opacity-60">
              {{ saving ? 'Applying…' : 'Apply' }}
            </button>
          </div>
        </form>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, inject } from 'vue'
import { useAuthStore } from '../../store/auth'
import { getLeaveApplications, applyLeave, getLeaveTypes, getMySummary } from '../../api'

const auth = useAuthStore()
const toast = inject('toast', () => {})
const records = ref([])
const leaveTypes = ref([])
const loading = ref(true)
const showApply = ref(false)
const saving = ref(false)
const filterStatus = ref('')
const empId = ref('')

const form = ref({ leave_type: '', from_date: '', to_date: '', reason: '' })

const calcDays = computed(() => {
  if (!form.value.from_date || !form.value.to_date) return 0
  const diff = (new Date(form.value.to_date) - new Date(form.value.from_date)) / 86400000
  return diff >= 0 ? diff + 1 : 0
})

async function load() {
  loading.value = true
  try {
    const res = await getLeaveApplications({ status: filterStatus.value, page_size: 50 })
    records.value = res.data || []
  } finally {
    loading.value = false
  }
}

async function submitLeave() {
  saving.value = true
  try {
    await applyLeave({ ...form.value, employee: empId.value })
    toast?.('Leave request submitted', 'success')
    showApply.value = false
    form.value = { leave_type: '', from_date: '', to_date: '', reason: '' }
    load()
  } catch (e) {
    toast?.(e.message, 'error')
  } finally {
    saving.value = false
  }
}

const formatDate = d => new Date(d).toLocaleDateString('en-IN', { day: '2-digit', month: 'short' })

onMounted(async () => {
  const [, types, summary] = await Promise.all([load(), getLeaveTypes(), getMySummary()])
  leaveTypes.value = types || []
  empId.value = summary.employee_id
})
</script>