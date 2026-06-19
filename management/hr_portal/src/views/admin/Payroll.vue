<template>
  <div class="p-2 sm:p-6 space-y-4">
    <div class="flex flex-wrap items-center justify-between gap-3">
      <p class="text-sm text-slate-500">Generate payroll and view salary slips</p>
      <button @click="showRun=true"
        class="flex items-center gap-2 px-3 sm:px-4 py-2 bg-blue-600 hover:bg-blue-700 text-white text-sm font-medium rounded-xl transition-all hover:shadow-md active:scale-95">
        <svg class="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2"><path stroke-linecap="round" stroke-linejoin="round" d="M13 10V3L4 14h7v7l9-11h-7z"/></svg>
        <span class="hidden sm:inline">Run Payroll</span>
      </button>
    </div>

    <!-- Salary Slips table -->
    <div class="bg-white rounded-2xl border border-slate-100 overflow-hidden">
      <div class="overflow-auto max-h-[70vh]">
        <table class="w-full text-sm min-w-[700px]">
          <thead class="sticky top-0 z-10">
            <tr class="border-b border-slate-100 bg-slate-50">
              <th class="text-left px-5 py-3 font-medium text-slate-500 text-xs uppercase tracking-wide">Employee</th>
              <th class="text-left px-4 py-3 font-medium text-slate-500 text-xs uppercase tracking-wide">Period</th>
              <th class="text-right px-4 py-3 font-medium text-slate-500 text-xs uppercase tracking-wide">Basic</th>
              <th class="text-right px-4 py-3 font-medium text-slate-500 text-xs uppercase tracking-wide">Gross</th>
              <th class="text-right px-4 py-3 font-medium text-slate-500 text-xs uppercase tracking-wide">Deduction</th>
              <th class="text-right px-5 py-3 font-medium text-slate-500 text-xs uppercase tracking-wide">Net Salary</th>
            </tr>
          </thead>
          <tbody>
            <template v-if="loading">
              <tr v-for="i in 5" :key="i" class="border-b border-slate-50">
                <td class="px-5 py-4"><div class="h-4 bg-slate-100 rounded animate-pulse w-28"></div></td>
                <td class="px-4 py-4"><div class="h-4 bg-slate-100 rounded animate-pulse w-20"></div></td>
                <td class="px-4 py-4"><div class="h-4 bg-slate-100 rounded animate-pulse w-16 ml-auto"></div></td>
                <td class="px-4 py-4"><div class="h-4 bg-slate-100 rounded animate-pulse w-16 ml-auto"></div></td>
                <td class="px-4 py-4"><div class="h-4 bg-slate-100 rounded animate-pulse w-16 ml-auto"></div></td>
                <td class="px-5 py-4"><div class="h-4 bg-slate-100 rounded animate-pulse w-20 ml-auto"></div></td>
              </tr>
            </template>
            <template v-else>
              <tr v-for="slip in slips" :key="slip.name"
                class="border-b border-slate-50 hover:bg-slate-50 transition-colors cursor-pointer"
                @click="selected = slip">
                <td class="px-5 py-4">
                  <p class="font-medium text-slate-800">{{ slip.employee_name }}</p>
                  <p class="text-xs text-slate-400">{{ slip.name }}</p>
                </td>
                <td class="px-4 py-4 text-slate-600 text-xs">{{ slip.month }} {{ slip.year }}</td>
                <td class="px-4 py-4 text-right text-slate-600">{{ fmt(slip.basic_salary) }}</td>
                <td class="px-4 py-4 text-right text-slate-700 font-medium">{{ fmt(slip.gross_salary) }}</td>
                <td class="px-4 py-4 text-right text-red-500">{{ fmt(slip.deduction) }}</td>
                <td class="px-5 py-4 text-right font-semibold text-emerald-700">{{ fmt(slip.net_salary) }}</td>
              </tr>
              <tr v-if="!slips.length"><td colspan="6" class="px-5 py-12 text-center text-slate-400 text-sm">No salary slips yet. Run payroll to generate.</td></tr>
            </template>
          </tbody>
        </table>
      </div>
    </div>

    <!-- Slip Detail Modal -->
    <div v-if="selected" class="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/40 backdrop-blur-sm" @click.self="selected=null">
      <div class="bg-white rounded-2xl shadow-xl w-full max-w-sm mx-4 p-6 animate-modal">
        <div class="flex items-center justify-between mb-4">
          <h2 class="text-base font-semibold text-slate-800">Salary Slip</h2>
          <button @click="selected=null" class="text-slate-400 hover:text-slate-600">
            <svg class="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2"><path stroke-linecap="round" stroke-linejoin="round" d="M6 18L18 6M6 6l12 12"/></svg>
          </button>
        </div>
        <div class="flex items-center gap-3 mb-4 pb-4 border-b border-slate-100">
          <div class="w-10 h-10 rounded-full bg-violet-100 flex items-center justify-center">
            <span class="text-violet-700 text-sm font-semibold">{{ initials(selected.employee_name) }}</span>
          </div>
          <div>
            <p class="font-medium text-slate-800">{{ selected.employee_name }}</p>
            <p class="text-xs text-slate-400">{{ selected.month }} {{ selected.year }}</p>
          </div>
        </div>
        <div class="space-y-2 text-sm">
          <div class="flex justify-between py-1.5 border-b border-slate-50">
            <span class="text-slate-500">Basic Salary</span>
            <span class="font-medium">{{ fmt(selected.basic_salary) }}</span>
          </div>
          <div class="flex justify-between py-1.5 border-b border-slate-50">
            <span class="text-slate-500">HRA</span>
            <span class="text-emerald-600">+ {{ fmt(selected.hra) }}</span>
          </div>
          <div class="flex justify-between py-1.5 border-b border-slate-50">
            <span class="text-slate-500">DA</span>
            <span class="text-emerald-600">+ {{ fmt(selected.da) }}</span>
          </div>
          <div class="flex justify-between py-1.5 border-b border-slate-100 font-medium">
            <span class="text-slate-700">Gross Salary</span>
            <span>{{ fmt(selected.gross_salary) }}</span>
          </div>
          <div class="flex justify-between py-1.5 border-b border-slate-50">
            <span class="text-slate-500">PF Deduction</span>
            <span class="text-red-500">- {{ fmt(selected.pf) }}</span>
          </div>
          <div class="flex justify-between py-1.5 border-b border-slate-50">
            <span class="text-slate-500">Tax</span>
            <span class="text-red-500">- {{ fmt(selected.tax) }}</span>
          </div>
          <div class="flex justify-between py-2 mt-2 bg-emerald-50 rounded-xl px-3">
            <span class="font-semibold text-emerald-800">Net Salary</span>
            <span class="font-bold text-emerald-700 text-base">{{ fmt(selected.net_salary) }}</span>
          </div>
        </div>
      </div>
    </div>

    <!-- Run Payroll Modal -->
    <div v-if="showRun" class="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/40 backdrop-blur-sm" @click.self="showRun=false">
      <div class="bg-white rounded-2xl shadow-xl w-full max-w-sm mx-4 p-6 animate-modal">
        <h2 class="text-base font-semibold text-slate-800 mb-4">Run Payroll</h2>
        <form @submit.prevent="submitPayroll" class="space-y-3">
          <div>
            <label class="text-xs font-medium text-slate-600 mb-1 block">Employee *</label>
            <select v-model="runForm.employee" required class="w-full text-sm px-3 py-2.5 rounded-xl border border-slate-200 focus:outline-none focus:ring-2 focus:ring-blue-300">
              <option value="">Select Employee</option>
              <option v-for="e in employees" :key="e.name" :value="e.name">{{ e.employee_name }}</option>
            </select>
          </div>
          <div class="grid grid-cols-2 gap-3">
            <div>
              <label class="text-xs font-medium text-slate-600 mb-1 block">Month *</label>
              <select v-model="runForm.month" required class="w-full text-sm px-3 py-2.5 rounded-xl border border-slate-200 focus:outline-none focus:ring-2 focus:ring-blue-300">
                <option v-for="m in months" :key="m" :value="m">{{ m }}</option>
              </select>
            </div>
            <div>
              <label class="text-xs font-medium text-slate-600 mb-1 block">Year *</label>
              <input v-model="runForm.year" type="number" required class="w-full text-sm px-3 py-2.5 rounded-xl border border-slate-200 focus:outline-none focus:ring-2 focus:ring-blue-300"/>
            </div>
          </div>
          <div class="grid grid-cols-2 gap-3">
            <div>
              <label class="text-xs font-medium text-slate-600 mb-1 block">Working Days *</label>
              <input v-model="runForm.working_days" type="number" required class="w-full text-sm px-3 py-2.5 rounded-xl border border-slate-200 focus:outline-none focus:ring-2 focus:ring-blue-300"/>
            </div>
            <div>
              <label class="text-xs font-medium text-slate-600 mb-1 block">Present Days *</label>
              <input v-model="runForm.present_days" type="number" required class="w-full text-sm px-3 py-2.5 rounded-xl border border-slate-200 focus:outline-none focus:ring-2 focus:ring-blue-300"/>
            </div>
          </div>
          <div class="flex gap-3 pt-1">
            <button type="button" @click="showRun=false" class="flex-1 px-4 py-2.5 text-sm rounded-xl border border-slate-200 text-slate-600 hover:bg-slate-50">Cancel</button>
            <button type="submit" :disabled="saving" class="flex-1 px-4 py-2.5 text-sm rounded-xl bg-blue-600 hover:bg-blue-700 text-white font-medium transition-all disabled:opacity-60 active:scale-95">
              {{ saving ? 'Processing…' : 'Generate' }}
            </button>
          </div>
        </form>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, inject } from 'vue'
import { getSalarySlips, runPayroll, getActiveEmployees } from '../../api'
const toast     = inject('toast')
const slips     = ref([])
const employees = ref([])
const loading   = ref(true)
const showRun   = ref(false)
const saving    = ref(false)
const selected  = ref(null)

const months = ['January','February','March','April','May','June','July','August','September','October','November','December']

const now = new Date()
const runForm = ref({
  employee: '', month: months[now.getMonth()], year: now.getFullYear(),
  working_days: 26, present_days: 24
})

async function load() {
  loading.value = true
  try {
    const res = await getSalarySlips({ page_size: 20 })
    slips.value = res.data || []
  } finally { loading.value = false }
}

async function submitPayroll() {
  saving.value = true
  try {
    const res = await runPayroll(runForm.value)
    toast(`Salary Slip ${res.salary_slip} generated — Net: ${fmt(res.net_salary)}`, 'success')
    showRun.value = false
    load()
  } catch(e) { toast(e.message, 'error') }
  finally { saving.value = false }
}

const fmt      = n => '₹' + Number(n||0).toLocaleString('en-IN', { minimumFractionDigits: 2, maximumFractionDigits: 2 })
const initials = name => name?.split(' ').map(n=>n[0]).join('').toUpperCase().slice(0,2) || '?'

onMounted(async () => {
  const [,e] = await Promise.all([load(), getActiveEmployees()])
  employees.value = e || []
})
</script>

<style scoped>
@keyframes modal-in { from { opacity:0; transform:scale(0.95) translateY(10px); } to { opacity:1; transform:scale(1) translateY(0); } }
.animate-modal { animation: modal-in 0.2s cubic-bezier(0.4,0,0.2,1); }
</style>