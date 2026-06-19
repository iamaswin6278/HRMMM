<!-- ATTENDANCE VIEW -->
<template>
  <div class="p-2 sm:p-6 space-y-4">
    <div class="flex flex-wrap items-center justify-between gap-3">
      <div class="flex flex-wrap items-center gap-2 sm:gap-3">
        <select v-model="filterEmp" @change="load(1)" class="text-sm px-2 sm:px-3 py-2 rounded-xl border border-slate-200 bg-white focus:outline-none focus:ring-2 focus:ring-emerald-300 transition-all w-36 sm:w-48">
          <option value="">All Employees</option>
          <option v-for="e in employees" :key="e.name" :value="e.name">{{ e.employee_name }}</option>
        </select>
        <input v-model="filterMonth" type="month" @change="load(1)"
          class="text-sm px-2 sm:px-3 py-2 rounded-xl border border-slate-200 bg-white focus:outline-none focus:ring-2 focus:ring-emerald-300 transition-all"/>
      </div>
      <button @click="showMark = true"
        class="flex items-center gap-2 px-3 sm:px-4 py-2 bg-emerald-600 hover:bg-emerald-700 text-white text-sm font-medium rounded-xl transition-all hover:shadow-md active:scale-95">
        <svg class="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2"><path stroke-linecap="round" stroke-linejoin="round" d="M12 4v16m8-8H4"/></svg>
        <span class="hidden sm:inline">Mark Attendance</span>
      </button>
    </div>

    <div class="bg-white rounded-2xl border border-slate-100 overflow-hidden">
      <div class="overflow-auto max-h-[70vh]">
        <table class="w-full text-sm min-w-[500px]">
          <thead class="sticky top-0 z-10">
            <tr class="border-b border-slate-100 bg-slate-50">
              <th class="text-left px-5 py-3 font-medium text-slate-500 text-xs uppercase tracking-wide">Employee</th>
              <th class="text-left px-4 py-3 font-medium text-slate-500 text-xs uppercase tracking-wide">Date</th>
              <th class="text-left px-4 py-3 font-medium text-slate-500 text-xs uppercase tracking-wide">Status</th>
            </tr>
          </thead>
          <tbody>
            <template v-if="loading">
              <tr v-for="i in 5" :key="i" class="border-b border-slate-50">
                <td class="px-5 py-4"><div class="h-4 bg-slate-100 rounded animate-pulse w-32"></div></td>
                <td class="px-4 py-4"><div class="h-4 bg-slate-100 rounded animate-pulse w-20"></div></td>
                <td class="px-4 py-4"><div class="h-5 bg-slate-100 rounded-full animate-pulse w-16"></div></td>
              </tr>
            </template>
            <template v-else>
              <tr v-for="row in records" :key="row.name" class="border-b border-slate-50 hover:bg-slate-50 transition-colors">
                <td class="px-5 py-4">
                  <p class="font-medium text-slate-800">{{ row.employee_name }}</p>
                  <p class="text-xs text-slate-400">{{ row.employee }}</p>
                </td>
                <td class="px-4 py-4 text-slate-600 text-xs">{{ formatDate(row.date) }}</td>
                <td class="px-4 py-4">
                  <span :class="['inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium',
                    row.status === 'Present'  ? 'bg-emerald-50 text-emerald-700' :
                    row.status === 'Absent'   ? 'bg-red-50 text-red-600' :
                                                'bg-amber-50 text-amber-700']">
                    {{ row.status }}
                  </span>
                </td>
              </tr>
              <tr v-if="!records.length">
                <td colspan="3" class="px-5 py-12 text-center text-slate-400 text-sm">No attendance records</td>
              </tr>
            </template>
          </tbody>
        </table>
      </div>
      <div class="flex items-center justify-between px-5 py-3 border-t border-slate-100">
        <span class="text-xs text-slate-400">{{ total }} records</span>
        <div class="flex gap-2">
          <button @click="load(page-1)" :disabled="page<=1" class="px-3 py-1.5 text-xs rounded-lg border border-slate-200 disabled:opacity-30 hover:bg-slate-50">Prev</button>
          <button @click="load(page+1)" :disabled="page*20>=total" class="px-3 py-1.5 text-xs rounded-lg border border-slate-200 disabled:opacity-30 hover:bg-slate-50">Next</button>
        </div>
      </div>
    </div>

    <!-- Mark Modal -->
    <div v-if="showMark" class="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/40 backdrop-blur-sm" @click.self="showMark=false">
      <div class="bg-white rounded-2xl shadow-xl w-full max-w-sm mx-4 p-6 animate-modal">
        <h2 class="text-base font-semibold text-slate-800 mb-4">Mark Attendance</h2>
        <form @submit.prevent="submitMark" class="space-y-3">
          <div>
            <label class="text-xs font-medium text-slate-600 mb-1 block">Employee *</label>
            <select v-model="markForm.employee" required class="w-full text-sm px-3 py-2.5 rounded-xl border border-slate-200 focus:outline-none focus:ring-2 focus:ring-emerald-300">
              <option value="">Select Employee</option>
              <option v-for="e in employees" :key="e.name" :value="e.name">{{ e.employee_name }}</option>
            </select>
          </div>
          <div>
            <label class="text-xs font-medium text-slate-600 mb-1 block">Date *</label>
            <input v-model="markForm.date" type="date" required class="w-full text-sm px-3 py-2.5 rounded-xl border border-slate-200 focus:outline-none focus:ring-2 focus:ring-emerald-300"/>
          </div>
          <div>
            <label class="text-xs font-medium text-slate-600 mb-1 block">Status *</label>
            <div class="flex gap-2">
              <button v-for="s in ['Present','Absent','Half Day']" :key="s" type="button"
                @click="markForm.status = s"
                :class="['flex-1 py-2 text-xs font-medium rounded-lg border transition-all',
                  markForm.status === s
                    ? s==='Present' ? 'bg-emerald-500 text-white border-emerald-500'
                      : s==='Absent' ? 'bg-red-500 text-white border-red-500'
                      : 'bg-amber-500 text-white border-amber-500'
                    : 'border-slate-200 text-slate-600 hover:bg-slate-50']">
                {{ s }}
              </button>
            </div>
          </div>
          <div class="flex gap-3 pt-2">
            <button type="button" @click="showMark=false" class="flex-1 px-4 py-2.5 text-sm rounded-xl border border-slate-200 text-slate-600 hover:bg-slate-50">Cancel</button>
            <button type="submit" :disabled="saving" class="flex-1 px-4 py-2.5 text-sm rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white font-medium transition-all disabled:opacity-60 active:scale-95">
              {{ saving ? 'Saving…' : 'Mark' }}
            </button>
          </div>
        </form>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, inject } from 'vue'
import { getAttendance, markAttendance, getActiveEmployees } from '../../api'

const toast    = inject('toast')
const records  = ref([])
const employees= ref([])
const loading  = ref(true)
const showMark = ref(false)
const saving   = ref(false)
const filterEmp  = ref('')
const filterMonth= ref('')
const page     = ref(1)
const total    = ref(0)
const markForm = ref({ employee:'', date: new Date().toISOString().slice(0,10), status:'Present' })

async function load(p=1) {
  loading.value = true
  page.value = p
  const [y,m] = filterMonth.value ? filterMonth.value.split('-') : ['','']
  try {
    const res = await getAttendance({ employee: filterEmp.value, month: m, year: y, page: p })
    records.value = res.data || []
    total.value   = res.total || 0
  } finally { loading.value = false }
}

async function submitMark() {
  saving.value = true
  try {
    await markAttendance(markForm.value.employee, markForm.value.date, markForm.value.status)
    toast('Attendance marked successfully', 'success')
    showMark.value = false
    load(1)
  } catch(e) { toast(e.message, 'error') }
  finally { saving.value = false }
}

const formatDate = d => d ? new Date(d).toLocaleDateString('en-IN', { day:'2-digit', month:'short', year:'numeric' }) : '—'

onMounted(async () => {
  const [,e] = await Promise.all([load(), getActiveEmployees()])
  employees.value = e || []
})
</script>

<style scoped>
@keyframes modal-in { from { opacity:0; transform:scale(0.95) translateY(10px); } to { opacity:1; transform:scale(1) translateY(0); } }
.animate-modal { animation: modal-in 0.2s cubic-bezier(0.4,0,0.2,1); }
</style>