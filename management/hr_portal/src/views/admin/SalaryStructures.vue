<template>
  <div class="p-2 sm:p-6 space-y-4">
    <div class="flex flex-wrap items-center justify-between gap-3">
      <p class="text-sm text-slate-500">Manage salary structure for employees</p>
      <button @click="openAdd"
        class="flex items-center gap-2 px-3 sm:px-4 py-2 bg-violet-600 hover:bg-violet-700 text-white text-sm font-medium rounded-xl transition-all hover:shadow-md active:scale-95">
        <svg class="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2"><path stroke-linecap="round" stroke-linejoin="round" d="M12 4v16m8-8H4"/></svg>
        <span class="hidden sm:inline">Add Structure</span>
      </button>
    </div>

    <div class="bg-white rounded-2xl border border-slate-100 overflow-hidden">
      <div class="overflow-auto max-h-[70vh]">
        <table class="w-full text-sm min-w-[800px]">
          <thead class="sticky top-0 z-10">
            <tr class="border-b border-slate-100 bg-slate-50">
              <th class="text-left px-5 py-3 font-medium text-slate-500 text-xs uppercase tracking-wide">Employee</th>
              <th class="text-right px-4 py-3 font-medium text-slate-500 text-xs uppercase tracking-wide">Basic</th>
              <th class="text-right px-4 py-3 font-medium text-slate-500 text-xs uppercase tracking-wide">HRA %</th>
              <th class="text-right px-4 py-3 font-medium text-slate-500 text-xs uppercase tracking-wide">DA %</th>
              <th class="text-right px-4 py-3 font-medium text-slate-500 text-xs uppercase tracking-wide">PF %</th>
              <th class="text-right px-4 py-3 font-medium text-slate-500 text-xs uppercase tracking-wide">Tax %</th>
              <th class="text-center px-4 py-3 font-medium text-slate-500 text-xs uppercase tracking-wide">Actions</th>
            </tr>
          </thead>
          <tbody>
            <tr v-if="loading"><td colspan="7" class="py-10 text-center text-slate-400">Loading…</td></tr>
            <tr v-else-if="!structures.length"><td colspan="7" class="py-10 text-center text-slate-400">No salary structures found</td></tr>
            <tr v-else v-for="s in structures" :key="s.name" class="border-b border-slate-50 hover:bg-slate-50 transition-colors">
              <td class="px-5 py-4">
                <p class="font-medium text-slate-800">{{ s.employee_name || s.employee }}</p>
                <p class="text-xs text-slate-400">{{ s.name }}</p>
              </td>
              <td class="px-4 py-4 text-right text-slate-700 font-medium">{{ fmt(s.basic_salary) }}</td>
              <td class="px-4 py-4 text-right text-slate-600">{{ s.hra_percent }}%</td>
              <td class="px-4 py-4 text-right text-slate-600">{{ s.da_percent }}%</td>
              <td class="px-4 py-4 text-right text-slate-600">{{ s.pf_percent }}%</td>
              <td class="px-4 py-4 text-right text-slate-600">{{ s.tax_percent }}%</td>
              <td class="px-4 py-4">
                <div class="flex items-center justify-center gap-1">
                  <button @click="openEditModal(s)" class="p-2 rounded-lg text-slate-400 hover:text-violet-600 hover:bg-violet-50 transition-all" title="Edit">
                    <svg class="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2"><path stroke-linecap="round" stroke-linejoin="round" d="M11 5H6a2 2 0 00-2 2v11a2 2 0 002 2h11a2 2 0 002-2v-5m-1.414-9.414a2 2 0 112.828 2.828L11.828 15H9v-2.828l8.586-8.586z"/></svg>
                  </button>
                  <button @click="handleDelete(s)" class="p-2 rounded-lg text-slate-400 hover:text-red-600 hover:bg-red-50 transition-all" title="Delete">
                    <svg class="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2"><path stroke-linecap="round" stroke-linejoin="round" d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16"/></svg>
                  </button>
                </div>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <!-- Add/Edit Modal -->
    <div v-if="showModal" class="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/40 backdrop-blur-sm" @click.self="showModal=false">
      <div class="bg-white rounded-2xl shadow-xl w-full max-w-md mx-4 p-6 animate-modal">
        <h2 class="text-base font-semibold text-slate-800 mb-4">{{ editing ? 'Edit' : 'Add' }} Salary Structure</h2>
        <form @submit.prevent="submitForm" class="space-y-3">
          <div v-if="!editing">
            <label class="text-xs font-medium text-slate-600 mb-1 block">Employee *</label>
            <select v-model="form.employee" required class="w-full text-sm px-3 py-2.5 rounded-xl border border-slate-200 focus:outline-none focus:ring-2 focus:ring-violet-300">
              <option value="">Select Employee</option>
              <option v-for="e in employees" :key="e.name" :value="e.name">{{ e.employee_name }}</option>
            </select>
          </div>
          <div>
            <label class="text-xs font-medium text-slate-600 mb-1 block">Basic Salary *</label>
            <input v-model="form.basic_salary" type="number" required class="w-full text-sm px-3 py-2.5 rounded-xl border border-slate-200 focus:outline-none focus:ring-2 focus:ring-violet-300"/>
          </div>
          <div class="grid grid-cols-2 gap-3">
            <div>
              <label class="text-xs font-medium text-slate-600 mb-1 block">HRA %</label>
              <input v-model="form.hra_percent" type="number" step="0.01" class="w-full text-sm px-3 py-2.5 rounded-xl border border-slate-200 focus:outline-none focus:ring-2 focus:ring-violet-300"/>
            </div>
            <div>
              <label class="text-xs font-medium text-slate-600 mb-1 block">DA %</label>
              <input v-model="form.da_percent" type="number" step="0.01" class="w-full text-sm px-3 py-2.5 rounded-xl border border-slate-200 focus:outline-none focus:ring-2 focus:ring-violet-300"/>
            </div>
            <div>
              <label class="text-xs font-medium text-slate-600 mb-1 block">PF %</label>
              <input v-model="form.pf_percent" type="number" step="0.01" class="w-full text-sm px-3 py-2.5 rounded-xl border border-slate-200 focus:outline-none focus:ring-2 focus:ring-violet-300"/>
            </div>
            <div>
              <label class="text-xs font-medium text-slate-600 mb-1 block">Tax %</label>
              <input v-model="form.tax_percent" type="number" step="0.01" class="w-full text-sm px-3 py-2.5 rounded-xl border border-slate-200 focus:outline-none focus:ring-2 focus:ring-violet-300"/>
            </div>
          </div>

          <!-- Live Preview -->
          <div v-if="form.basic_salary" class="rounded-xl border border-violet-100 bg-violet-50/50 p-3 text-xs space-y-1">
            <p class="font-semibold text-violet-700 mb-2">💡 Salary Preview</p>
            <div class="flex justify-between"><span class="text-slate-600">HRA</span><span class="text-emerald-600">+ {{ fmt(form.basic_salary * (form.hra_percent||0) / 100) }}</span></div>
            <div class="flex justify-between"><span class="text-slate-600">DA</span><span class="text-emerald-600">+ {{ fmt(form.basic_salary * (form.da_percent||0) / 100) }}</span></div>
            <div class="flex justify-between font-medium border-t border-violet-200 pt-1 mt-1"><span>Gross</span><span>{{ fmt(grossPreview) }}</span></div>
            <div class="flex justify-between"><span class="text-slate-600">PF</span><span class="text-red-500">- {{ fmt(form.basic_salary * (form.pf_percent||0) / 100) }}</span></div>
            <div class="flex justify-between"><span class="text-slate-600">Tax</span><span class="text-red-500">- {{ fmt(grossPreview * (form.tax_percent||0) / 100) }}</span></div>
            <div class="flex justify-between font-bold border-t border-violet-200 pt-1 mt-1 text-emerald-700"><span>Net</span><span>{{ fmt(netPreview) }}</span></div>
          </div>

          <div class="flex gap-3 pt-1">
            <button type="button" @click="showModal=false" class="flex-1 px-4 py-2.5 text-sm rounded-xl border border-slate-200 text-slate-600 hover:bg-slate-50">Cancel</button>
            <button type="submit" :disabled="saving" class="flex-1 px-4 py-2.5 text-sm rounded-xl bg-violet-600 hover:bg-violet-700 text-white font-medium transition-all disabled:opacity-60">
              {{ saving ? 'Saving…' : editing ? 'Update' : 'Create' }}
            </button>
          </div>
        </form>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, inject } from 'vue'
import { getSalaryStructures, createSalaryStructure, updateSalaryStructure, deleteSalaryStructure, getActiveEmployees } from '../../api'

const toast = inject('toast')
const structures = ref([])
const employees = ref([])
const loading = ref(true)
const showModal = ref(false)
const saving = ref(false)
const editing = ref(null)

const defaultForm = { employee: '', basic_salary: '', hra_percent: 20, da_percent: 10, pf_percent: 12, tax_percent: 5 }
const form = ref({ ...defaultForm })

const grossPreview = computed(() => {
  const b = Number(form.value.basic_salary || 0)
  return b + b * (form.value.hra_percent || 0) / 100 + b * (form.value.da_percent || 0) / 100
})
const netPreview = computed(() => {
  const b = Number(form.value.basic_salary || 0)
  const g = grossPreview.value
  return g - b * (form.value.pf_percent || 0) / 100 - g * (form.value.tax_percent || 0) / 100
})

async function load() {
  loading.value = true
  try {
    const res = await getSalaryStructures()
    structures.value = res.data || []
  } finally { loading.value = false }
}

function openAdd() {
  editing.value = null
  form.value = { ...defaultForm }
  showModal.value = true
}

function openEditModal(s) {
  editing.value = s.name
  form.value = {
    employee: s.employee,
    basic_salary: s.basic_salary,
    hra_percent: s.hra_percent,
    da_percent: s.da_percent,
    pf_percent: s.pf_percent,
    tax_percent: s.tax_percent
  }
  showModal.value = true
}

async function submitForm() {
  saving.value = true
  try {
    if (editing.value) {
      await updateSalaryStructure(editing.value, form.value)
      toast('Salary structure updated', 'success')
    } else {
      await createSalaryStructure(form.value)
      toast('Salary structure created', 'success')
    }
    showModal.value = false
    load()
  } catch(e) { toast(e.message, 'error') }
  finally { saving.value = false }
}

async function handleDelete(s) {
  if (!confirm(`Delete salary structure for ${s.employee_name || s.employee}?`)) return
  try {
    await deleteSalaryStructure(s.name)
    toast('Deleted', 'success')
    load()
  } catch(e) { toast(e.message, 'error') }
}

const fmt = n => '₹' + Number(n||0).toLocaleString('en-IN', { minimumFractionDigits: 2, maximumFractionDigits: 2 })

onMounted(async () => {
  const [,e] = await Promise.all([load(), getActiveEmployees()])
  employees.value = e || []
})
</script>

<style scoped>
@keyframes modal-in { from { opacity:0; transform:scale(0.95) translateY(10px); } to { opacity:1; transform:scale(1) translateY(0); } }
.animate-modal { animation: modal-in 0.2s cubic-bezier(0.4,0,0.2,1); }
</style>
