<!-- Employee detail VIEW -->
<template>
  <div class="p-2 sm:p-6">
    <div class="flex items-center justify-between mb-4 gap-3">
      <div class="min-w-0">
        <p class="text-xs uppercase tracking-wide text-slate-400">Employee Profile</p>
        <h2 class="text-xl sm:text-2xl font-semibold text-slate-800 mt-1 truncate">
          {{ loading ? 'Loading employee…' : employeeName }}
        </h2>
      </div>

      <div class="flex items-center gap-2">
        <button v-if="employee" @click="openEdit"
          class="p-2.5 rounded-xl border border-slate-200 text-violet-600 hover:bg-violet-50 transition-all"
          title="Edit Employee">
          <svg class="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2"><path stroke-linecap="round" stroke-linejoin="round" d="M11 5H6a2 2 0 00-2 2v11a2 2 0 002 2h11a2 2 0 002-2v-5m-1.414-9.414a2 2 0 112.828 2.828L11.828 15H9v-2.828l8.586-8.586z"/></svg>
        </button>
        <button v-if="employee" @click="confirmDelete"
          class="p-2.5 rounded-xl border border-slate-200 text-red-500 hover:bg-red-50 transition-all"
          title="Delete Employee">
          <svg class="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2"><path stroke-linecap="round" stroke-linejoin="round" d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16"/></svg>
        </button>
        <router-link
          to="/employees"
          class="p-2.5 rounded-xl border border-slate-200 text-sm font-medium text-slate-600 hover:bg-slate-50 transition-colors sm:px-4 sm:py-2"
        >
          <svg class="w-4 h-4 sm:hidden" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2"><path stroke-linecap="round" stroke-linejoin="round" d="M10 19l-7-7m0 0l7-7m-7 7h18"/></svg>
          <span class="hidden sm:inline">← Back</span>
        </router-link>
      </div>
    </div>

    <div v-if="loading" class="grid gap-4 md:grid-cols-2">
      <div v-for="i in 4" :key="i" class="bg-white rounded-2xl border border-slate-100 p-5 animate-pulse">
        <div class="h-4 w-24 bg-slate-100 rounded mb-3"></div>
        <div class="h-6 w-40 bg-slate-100 rounded"></div>
      </div>
    </div>

    <div v-else-if="error" class="bg-red-50 border border-red-200 text-red-700 rounded-2xl p-5">
      {{ error }}
    </div>

    <div v-else-if="employee" class="grid gap-4 lg:grid-cols-3">
      <div class="lg:col-span-1 bg-white rounded-2xl border border-slate-100 p-6">
        <div class="w-16 h-16 rounded-2xl bg-violet-100 flex items-center justify-center mb-4">
          <span class="text-violet-700 text-xl font-semibold">{{ initials(employeeName) }}</span>
        </div>
        <h3 class="text-xl font-semibold text-slate-800">{{ employeeName }}</h3>
        <p class="text-sm text-slate-400 mt-1">{{ employee.employee }}</p>

        <div class="mt-4">
          <span
            :class="[
              'inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium',
              employee.status === 'Active'
                ? 'bg-emerald-50 text-emerald-700'
                : 'bg-slate-100 text-slate-500'
            ]"
          >
            {{ employee.status || 'Unknown' }}
          </span>
        </div>
      </div>

      <div class="lg:col-span-2 grid gap-4 sm:grid-cols-2">
        <DetailCard label="Department" :value="employee.department" />
        <DetailCard label="Designation" :value="employee.designation" />
        <DetailCard label="Joining Date" :value="formatDate(employee.joining_date)" />
        <DetailCard label="Basic Salary" :value="formatINR(employee.basic_salary)" />
        <DetailCard label="Email" :value="employee.email" />
        <DetailCard label="Phone" :value="employee.phone" />
      </div>
    </div>

    <div v-else class="bg-white rounded-2xl border border-slate-100 p-5 text-slate-500">
      Employee record not found.
    </div>

    <!-- Edit Employee Modal -->
    <div v-if="showEdit" class="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/40 backdrop-blur-sm"
      @click.self="showEdit = false">
      <div class="bg-white rounded-2xl shadow-xl w-full max-w-lg mx-4 p-6 animate-modal max-h-[90vh] overflow-y-auto">
        <div class="flex items-center justify-between mb-5">
          <h2 class="text-base font-semibold text-slate-800">Edit Employee</h2>
          <button @click="showEdit = false" class="text-slate-400 hover:text-slate-600 transition-colors">
            <svg class="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2"><path stroke-linecap="round" stroke-linejoin="round" d="M6 18L18 6M6 6l12 12"/></svg>
          </button>
        </div>
        <form @submit.prevent="submitEdit" class="space-y-4">
          <div class="grid grid-cols-2 gap-3">
            <div class="col-span-2">
              <label class="text-xs font-medium text-slate-600 mb-1 block">Full Name *</label>
              <input v-model="editForm.employee_name" required
                class="w-full text-sm px-3 py-2.5 rounded-xl border border-slate-200 focus:outline-none focus:ring-2 focus:ring-violet-300 transition-all"/>
            </div>
            <div>
              <label class="text-xs font-medium text-slate-600 mb-1 block">Department</label>
              <input v-model="editForm.department"
                class="w-full text-sm px-3 py-2.5 rounded-xl border border-slate-200 focus:outline-none focus:ring-2 focus:ring-violet-300 transition-all"/>
            </div>
            <div>
              <label class="text-xs font-medium text-slate-600 mb-1 block">Designation</label>
              <input v-model="editForm.designation"
                class="w-full text-sm px-3 py-2.5 rounded-xl border border-slate-200 focus:outline-none focus:ring-2 focus:ring-violet-300 transition-all"/>
            </div>
            <div>
              <label class="text-xs font-medium text-slate-600 mb-1 block">Basic Salary</label>
              <input v-model="editForm.basic_salary" type="number"
                class="w-full text-sm px-3 py-2.5 rounded-xl border border-slate-200 focus:outline-none focus:ring-2 focus:ring-violet-300 transition-all"/>
            </div>
            <div>
              <label class="text-xs font-medium text-slate-600 mb-1 block">Email</label>
              <input v-model="editForm.email" type="email"
                class="w-full text-sm px-3 py-2.5 rounded-xl border border-slate-200 focus:outline-none focus:ring-2 focus:ring-violet-300 transition-all"/>
            </div>
            <div>
              <label class="text-xs font-medium text-slate-600 mb-1 block">Phone</label>
              <input v-model="editForm.phone"
                class="w-full text-sm px-3 py-2.5 rounded-xl border border-slate-200 focus:outline-none focus:ring-2 focus:ring-violet-300 transition-all"/>
            </div>
            <div>
              <label class="text-xs font-medium text-slate-600 mb-1 block">Status</label>
              <select v-model="editForm.status"
                class="w-full text-sm px-3 py-2.5 rounded-xl border border-slate-200 focus:outline-none focus:ring-2 focus:ring-violet-300 transition-all">
                <option value="Active">Active</option>
                <option value="Inactive">Inactive</option>
              </select>
            </div>
          </div>
          <div class="flex gap-3 pt-2">
            <button type="button" @click="showEdit = false"
              class="flex-1 px-4 py-2.5 text-sm rounded-xl border border-slate-200 text-slate-600 hover:bg-slate-50 transition-all">Cancel</button>
            <button type="submit" :disabled="saving"
              class="flex-1 px-4 py-2.5 text-sm rounded-xl bg-violet-600 hover:bg-violet-700 text-white font-medium transition-all disabled:opacity-60 active:scale-95">
              {{ saving ? 'Saving…' : 'Update' }}
            </button>
          </div>
        </form>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed, defineComponent, h, onMounted, ref, watch, inject } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { getEmployee, updateEmployee, deleteEmployee } from '../../api'

const route = useRoute()
const router = useRouter()
const toast = inject('toast', () => {})
const employee = ref(null)
const loading = ref(true)
const error = ref('')
const showEdit = ref(false)
const saving = ref(false)
const editForm = ref({})

const employeeName = computed(() => {
  return employee.value?.employee_name || employee.value?.name || 'Employee'
})

function initials(name) {
  return name?.split(' ').filter(Boolean).map(n => n[0]).join('').toUpperCase().slice(0, 2) || '?'
}

function formatDate(value) {
  return value ? new Date(value).toLocaleDateString('en-IN', { day: '2-digit', month: 'short', year: 'numeric' }) : '—'
}

function formatINR(value) {
  return value === null || value === undefined || value === '' ? '—' : '₹' + Number(value).toLocaleString('en-IN')
}

async function loadEmployee() {
  loading.value = true
  error.value = ''
  try {
    const res = await getEmployee(route.params.id)
    const emp = res?.employee || res?.data?.[0] || res?.data || res || null
    employee.value = emp
  } catch (e) {
    employee.value = null
    error.value = e?.message || 'Unable to load employee details.'
  } finally {
    loading.value = false
  }
}

function openEdit() {
  const e = employee.value
  editForm.value = {
    employee_name: e.employee_name || '',
    department: e.department || '',
    designation: e.designation || '',
    basic_salary: e.basic_salary || '',
    email: e.email || '',
    phone: e.phone || '',
    status: e.status || 'Active'
  }
  showEdit.value = true
}

async function submitEdit() {
  saving.value = true
  try {
    await updateEmployee(route.params.id, editForm.value)
    toast?.('Employee updated successfully', 'success')
    showEdit.value = false
    loadEmployee()
  } catch(e) {
    toast?.(e.message, 'error')
  } finally {
    saving.value = false
  }
}

async function confirmDelete() {
  if (!confirm(`Are you sure you want to delete ${employeeName.value}? This cannot be undone.`)) return
  try {
    await deleteEmployee(route.params.id)
    toast?.('Employee deleted', 'success')
    router.push('/employees')
  } catch(e) {
    toast?.(e.message, 'error')
  }
}

onMounted(loadEmployee)
watch(() => route.params.id, loadEmployee)

const DetailCard = defineComponent({
  name: 'DetailCard',
  props: {
    label: { type: String, required: true },
    value: { type: [String, Number], default: '—' }
  },
  setup(props) {
    return () =>
      h(
        'div',
        { class: 'bg-white rounded-2xl border border-slate-100 p-5' },
        [
          h('p', { class: 'text-xs uppercase tracking-wide text-slate-400' }, props.label),
          h('p', { class: 'text-sm font-medium text-slate-800 mt-2 break-words' }, props.value || '—')
        ]
      )
  }
})
</script>

<style scoped>
@keyframes modal-in {
  from { opacity: 0; transform: scale(0.95) translateY(10px); }
  to   { opacity: 1; transform: scale(1) translateY(0); }
}
.animate-modal { animation: modal-in 0.2s cubic-bezier(0.4,0,0.2,1); }
</style>
