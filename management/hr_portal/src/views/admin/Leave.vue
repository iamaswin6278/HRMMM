<!-- LEAVE VIEW -->
<template>
  <div class="p-2 sm:p-6 space-y-4">
    <div class="flex flex-wrap items-center justify-between gap-3">
      <div class="flex flex-wrap gap-2">
        <button v-for="s in ['','Pending','Approved','Rejected']" :key="s"
          @click="filterStatus=s; load(1)"
          :class="['px-3 py-1.5 text-xs font-medium rounded-lg border transition-all',
            filterStatus===s ? 'bg-violet-600 text-white border-violet-600' : 'border-slate-200 text-slate-500 hover:bg-slate-50']">
          {{ s || 'All' }}
        </button>
      </div>
      <button @click="showApply=true"
        class="flex items-center gap-2 px-3 sm:px-4 py-2 bg-violet-600 hover:bg-violet-700 text-white text-sm font-medium rounded-xl transition-all hover:shadow-md active:scale-95">
        <svg class="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2"><path stroke-linecap="round" stroke-linejoin="round" d="M12 4v16m8-8H4"/></svg>
        <span class="hidden sm:inline">Apply Leave</span>
      </button>
    </div>

    <div class="bg-white rounded-2xl border border-slate-100 overflow-hidden">
      <div class="overflow-auto max-h-[70vh]">
        <table class="w-full text-sm min-w-[700px]">
          <thead class="sticky top-0 z-10">
            <tr class="border-b border-slate-100 bg-slate-50">
              <th class="text-left px-5 py-3 font-medium text-slate-500 text-xs uppercase tracking-wide">Employee</th>
              <th class="text-left px-4 py-3 font-medium text-slate-500 text-xs uppercase tracking-wide">Leave Type</th>
              <th class="text-left px-4 py-3 font-medium text-slate-500 text-xs uppercase tracking-wide">Duration</th>
              <th class="text-left px-4 py-3 font-medium text-slate-500 text-xs uppercase tracking-wide">Days</th>
              <th class="text-left px-4 py-3 font-medium text-slate-500 text-xs uppercase tracking-wide">Status</th>
              <th class="text-left px-4 py-3 font-medium text-slate-500 text-xs uppercase tracking-wide">Action</th>
            </tr>
          </thead>
          <tbody>
            <tr v-if="loading" v-for="i in 4" :key="i" class="border-b border-slate-50">
              <td class="px-5 py-4"><div class="h-4 bg-slate-100 rounded animate-pulse w-28"></div></td>
              <td class="px-4 py-4"><div class="h-4 bg-slate-100 rounded animate-pulse w-20"></div></td>
              <td class="px-4 py-4"><div class="h-4 bg-slate-100 rounded animate-pulse w-32"></div></td>
              <td class="px-4 py-4"><div class="h-4 bg-slate-100 rounded animate-pulse w-8"></div></td>
              <td class="px-4 py-4"><div class="h-5 bg-slate-100 rounded-full animate-pulse w-16"></div></td>
              <td class="px-4 py-4"></td>
            </tr>
            <template v-else>
              <tr v-for="row in records" :key="row.name" class="border-b border-slate-50 hover:bg-slate-50 transition-colors">
                <td class="px-5 py-4">
                  <p class="font-medium text-slate-800">{{ row.employee_name }}</p>
                  <p class="text-xs text-slate-400">{{ row.employee }}</p>
                </td>
                <td class="px-4 py-4 text-slate-600">{{ row.leave_type }}</td>
                <td class="px-4 py-4 text-slate-500 text-xs">{{ formatDate(row.from_date) }} → {{ formatDate(row.to_date) }}</td>
                <td class="px-4 py-4 font-medium text-slate-700">{{ row.total_days }}d</td>
                <td class="px-4 py-4">
                  <span :class="['inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium',
                    row.status==='Approved' ? 'bg-emerald-50 text-emerald-700' :
                    row.status==='Rejected' ? 'bg-red-50 text-red-600' :
                    row.status==='Pending'  ? 'bg-amber-50 text-amber-700' :
                                              'bg-slate-100 text-slate-500']">
                    {{ row.status }}
                  </span>
                </td>
                <td class="px-4 py-4">
                  <div v-if="row.status==='Pending'" class="flex gap-1">
                    <button @click="approve(row.name,'Approved')"
                      class="p-2 rounded-lg bg-emerald-50 text-emerald-700 hover:bg-emerald-100 transition-all" title="Approve">
                      <svg class="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2"><path stroke-linecap="round" stroke-linejoin="round" d="M5 13l4 4L19 7"/></svg>
                    </button>
                    <button @click="approve(row.name,'Rejected')"
                      class="p-2 rounded-lg bg-red-50 text-red-600 hover:bg-red-100 transition-all" title="Reject">
                      <svg class="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2"><path stroke-linecap="round" stroke-linejoin="round" d="M6 18L18 6M6 6l12 12"/></svg>
                    </button>
                  </div>
                </td>
              </tr>
              <tr v-if="!records.length"><td colspan="6" class="px-5 py-12 text-center text-slate-400 text-sm">No leave applications</td></tr>
            </template>
          </tbody>
        </table>
      </div>
    </div>

    <!-- Apply Leave Modal -->
    <div v-if="showApply" class="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/40 backdrop-blur-sm" @click.self="showApply=false">
      <div class="bg-white rounded-2xl shadow-xl w-full max-w-sm mx-4 p-6 animate-modal">
        <h2 class="text-base font-semibold text-slate-800 mb-4">Apply for Leave</h2>
        <form @submit.prevent="submitLeave" class="space-y-3">
          <div>
            <label class="text-xs font-medium text-slate-600 mb-1 block">Employee *</label>
            <select v-model="applyForm.employee" required class="w-full text-sm px-3 py-2.5 rounded-xl border border-slate-200 focus:outline-none focus:ring-2 focus:ring-violet-300">
              <option value="">Select</option>
              <option v-for="e in employees" :key="e.name" :value="e.name">{{ e.employee_name }}</option>
            </select>
          </div>
          <div>
            <label class="text-xs font-medium text-slate-600 mb-1 block">Leave Type *</label>
            <select v-model="applyForm.leave_type" required class="w-full text-sm px-3 py-2.5 rounded-xl border border-slate-200 focus:outline-none focus:ring-2 focus:ring-violet-300">
              <option value="">Select</option>
              <option v-for="l in leaveTypes" :key="l.leave_name" :value="l.leave_name">{{ l.leave_name }} ({{ l.allowed_days }}d)</option>
            </select>
          </div>
          <div class="grid grid-cols-2 gap-3">
            <div>
              <label class="text-xs font-medium text-slate-600 mb-1 block">From *</label>
              <input v-model="applyForm.from_date" type="date" required class="w-full text-sm px-3 py-2.5 rounded-xl border border-slate-200 focus:outline-none focus:ring-2 focus:ring-violet-300"/>
            </div>
            <div>
              <label class="text-xs font-medium text-slate-600 mb-1 block">To *</label>
              <input v-model="applyForm.to_date" type="date" required class="w-full text-sm px-3 py-2.5 rounded-xl border border-slate-200 focus:outline-none focus:ring-2 focus:ring-violet-300"/>
            </div>
          </div>
          <div v-if="applyForm.from_date && applyForm.to_date" class="bg-violet-50 rounded-xl px-3 py-2 text-xs text-violet-700 font-medium">
            Total days: {{ calcDays }} day(s)
          </div>
          <div>
            <label class="text-xs font-medium text-slate-600 mb-1 block">Reason</label>
            <textarea v-model="applyForm.reason" rows="2" placeholder="Optional reason…"
              class="w-full text-sm px-3 py-2.5 rounded-xl border border-slate-200 focus:outline-none focus:ring-2 focus:ring-violet-300 resize-none"></textarea>
          </div>
          <div class="flex gap-3 pt-1">
            <button type="button" @click="showApply=false" class="flex-1 px-4 py-2.5 text-sm rounded-xl border border-slate-200 text-slate-600 hover:bg-slate-50">Cancel</button>
            <button type="submit" :disabled="saving" class="flex-1 px-4 py-2.5 text-sm rounded-xl bg-violet-600 hover:bg-violet-700 text-white font-medium transition-all disabled:opacity-60 active:scale-95">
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
import { getLeaveApplications, applyLeave, updateLeaveStatus, getActiveEmployees, getLeaveTypes } from '../../api'

const toast       = inject('toast')
const records     = ref([])
const employees   = ref([])
const leaveTypes  = ref([])
const loading     = ref(true)
const showApply   = ref(false)
const saving      = ref(false)
const filterStatus= ref('')
const page        = ref(1)
const applyForm   = ref({ employee:'', leave_type:'', from_date:'', to_date:'', reason:'' })

const calcDays = computed(() => {
  if (!applyForm.value.from_date || !applyForm.value.to_date) return 0
  const diff = (new Date(applyForm.value.to_date) - new Date(applyForm.value.from_date)) / 86400000
  return diff >= 0 ? diff + 1 : 0
})

async function load(p=1) {
  loading.value = true; page.value = p
  try {
    const res = await getLeaveApplications({ status: filterStatus.value, page: p })
    records.value = res.data || []
  } finally { loading.value = false }
}

async function approve(name, action) {
  try {
    await updateLeaveStatus(name, action)
    toast(`Leave ${action.toLowerCase()} successfully`, action==='Approved' ? 'success' : 'error')
    load(page.value)
  } catch(e) { toast(e.message, 'error') }
}

async function submitLeave() {
  saving.value = true
  try {
    await applyLeave(applyForm.value)
    toast('Leave application submitted', 'success')
    showApply.value = false
    applyForm.value = { employee:'', leave_type:'', from_date:'', to_date:'', reason:'' }
    load(1)
  } catch(e) { toast(e.message, 'error') }
  finally { saving.value = false }
}

const formatDate = d => d ? new Date(d).toLocaleDateString('en-IN', { day:'2-digit', month:'short' }) : '—'

onMounted(async () => {
  const [,e,l] = await Promise.all([load(), getActiveEmployees(), getLeaveTypes()])
  employees.value  = e || []
  leaveTypes.value = l || []
})
</script>

<style scoped>
@keyframes modal-in { from { opacity:0; transform:scale(0.95) translateY(10px); } to { opacity:1; transform:scale(1) translateY(0); } }
.animate-modal { animation: modal-in 0.2s cubic-bezier(0.4,0,0.2,1); }
</style>