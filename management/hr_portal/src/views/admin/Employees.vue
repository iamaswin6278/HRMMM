<template>
  <div class="p-2 sm:p-6 space-y-4">

    <!-- Header + Add button -->
    <div class="flex flex-wrap items-center justify-between gap-3">
      <div class="flex flex-wrap items-center gap-2 sm:gap-3">
        <input v-model="search" @input="debounceSearch" type="text" placeholder="Search..."
          class="w-36 sm:w-56 text-sm px-3 sm:px-4 py-2 rounded-xl border border-slate-200 bg-white focus:outline-none focus:ring-2 focus:ring-violet-300 focus:border-violet-400 transition-all"/>
        <select v-model="filterDept" @change="loadEmployees(1)"
          class="text-sm px-2 sm:px-3 py-2 rounded-xl border border-slate-200 bg-white focus:outline-none focus:ring-2 focus:ring-violet-300 transition-all">
          <option value="">All Depts</option>
          <option v-for="d in departments" :key="d" :value="d">{{ d }}</option>
        </select>
      </div>
      <button @click="showModal = true"
        class="flex items-center gap-2 px-3 sm:px-4 py-2 bg-violet-600 hover:bg-violet-700 text-white text-sm font-medium rounded-xl transition-all duration-150 hover:shadow-md active:scale-95">
        <svg class="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2"><path stroke-linecap="round" stroke-linejoin="round" d="M12 4v16m8-8H4"/></svg>
        <span class="hidden sm:inline">Add Employee</span>
      </button>
    </div>

    <!-- Table with scrollbars -->
    <div class="bg-white rounded-2xl border border-slate-100 overflow-hidden">
      <div class="overflow-auto max-h-[70vh]">
        <table class="w-full text-sm min-w-[700px]">
          <thead class="sticky top-0 z-10">
            <tr class="border-b border-slate-100 bg-slate-50">
              <th class="text-left px-5 py-3 font-medium text-slate-500 text-xs uppercase tracking-wide">Employee</th>
              <th class="text-left px-4 py-3 font-medium text-slate-500 text-xs uppercase tracking-wide">Department</th>
              <th class="text-left px-4 py-3 font-medium text-slate-500 text-xs uppercase tracking-wide">Designation</th>
              <th class="text-left px-4 py-3 font-medium text-slate-500 text-xs uppercase tracking-wide">Joined</th>
              <th class="text-left px-4 py-3 font-medium text-slate-500 text-xs uppercase tracking-wide">Salary</th>
              <th class="text-left px-4 py-3 font-medium text-slate-500 text-xs uppercase tracking-wide">Status</th>
              <th class="text-center px-4 py-3 font-medium text-slate-500 text-xs uppercase tracking-wide">Actions</th>
            </tr>
          </thead>
          <tbody>
            <template v-if="loading">
              <tr v-for="i in 6" :key="i" class="border-b border-slate-50">
                <td class="px-5 py-4"><div class="h-4 bg-slate-100 rounded animate-pulse w-32"></div></td>
                <td class="px-4 py-4"><div class="h-4 bg-slate-100 rounded animate-pulse w-24"></div></td>
                <td class="px-4 py-4"><div class="h-4 bg-slate-100 rounded animate-pulse w-20"></div></td>
                <td class="px-4 py-4"><div class="h-4 bg-slate-100 rounded animate-pulse w-20"></div></td>
                <td class="px-4 py-4"><div class="h-4 bg-slate-100 rounded animate-pulse w-16"></div></td>
                <td class="px-4 py-4"><div class="h-5 bg-slate-100 rounded-full animate-pulse w-14"></div></td>
                <td class="px-4 py-4"></td>
              </tr>
            </template>
            <template v-else>
              <tr v-for="emp in employees" :key="emp.name"
                class="border-b border-slate-50 hover:bg-violet-50 transition-colors group">
                <td class="px-5 py-4 cursor-pointer" @click="$router.push(`/employees/${emp.name}`)">
                  <div class="flex items-center gap-3">
                    <div class="w-8 h-8 rounded-full bg-violet-100 flex items-center justify-center flex-shrink-0">
                      <span class="text-violet-700 text-xs font-semibold">{{ initials(emp.employee_name) }}</span>
                    </div>
                    <div>
                      <p class="font-medium text-slate-800 group-hover:text-violet-700 transition-colors">{{ emp.employee_name }}</p>
                      <p class="text-xs text-slate-400">{{ emp.name }}</p>
                    </div>
                  </div>
                </td>
                <td class="px-4 py-4 text-slate-600">{{ emp.department }}</td>
                <td class="px-4 py-4 text-slate-600">{{ emp.designation }}</td>
                <td class="px-4 py-4 text-slate-500 text-xs">{{ formatDate(emp.joining_date) }}</td>
                <td class="px-4 py-4 font-medium text-slate-700">{{ formatINR(emp.basic_salary) }}</td>
                <td class="px-4 py-4">
                  <span :class="['inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium',
                                 emp.status === 'Active' ? 'bg-emerald-50 text-emerald-700' : 'bg-slate-100 text-slate-500']">
                    {{ emp.status }}
                  </span>
                </td>
                <td class="px-4 py-4">
                  <div class="flex items-center justify-center gap-1">
                    <button @click.stop="openEdit(emp)"
                      class="p-2 rounded-lg text-slate-400 hover:text-violet-600 hover:bg-violet-50 transition-all"
                      title="Edit">
                      <svg class="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2"><path stroke-linecap="round" stroke-linejoin="round" d="M11 5H6a2 2 0 00-2 2v11a2 2 0 002 2h11a2 2 0 002-2v-5m-1.414-9.414a2 2 0 112.828 2.828L11.828 15H9v-2.828l8.586-8.586z"/></svg>
                    </button>
                    <button @click.stop="confirmDelete(emp)"
                      class="p-2 rounded-lg text-slate-400 hover:text-red-600 hover:bg-red-50 transition-all"
                      title="Delete">
                      <svg class="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2"><path stroke-linecap="round" stroke-linejoin="round" d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16"/></svg>
                    </button>
                  </div>
                </td>
              </tr>
              <tr v-if="!employees.length">
                <td colspan="7" class="px-5 py-12 text-center text-slate-400 text-sm">No employees found</td>
              </tr>
            </template>
          </tbody>
        </table>
      </div>

      <!-- Pagination -->
      <div class="flex items-center justify-between px-5 py-3 border-t border-slate-100">
        <span class="text-xs text-slate-400">{{ total }} employees</span>
        <div class="flex gap-2">
          <button @click="loadEmployees(page - 1)" :disabled="page <= 1"
            class="px-3 py-1.5 text-xs rounded-lg border border-slate-200 disabled:opacity-30 hover:bg-slate-50 transition-colors">Prev</button>
          <button @click="loadEmployees(page + 1)" :disabled="page * pageSize >= total"
            class="px-3 py-1.5 text-xs rounded-lg border border-slate-200 disabled:opacity-30 hover:bg-slate-50 transition-colors">Next</button>
        </div>
      </div>
    </div>

    <!-- Add Employee Modal -->
    <div v-if="showModal" class="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/40 backdrop-blur-sm"
      @click.self="showModal = false">
      <div class="bg-white rounded-2xl shadow-xl w-full max-w-lg mx-4 p-6 animate-modal max-h-[90vh] overflow-y-auto">
        <div class="flex items-center justify-between mb-5">
          <h2 class="text-base font-semibold text-slate-800">Add New Employee</h2>
          <button @click="showModal = false" class="text-slate-400 hover:text-slate-600 transition-colors">
            <svg class="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2"><path stroke-linecap="round" stroke-linejoin="round" d="M6 18L18 6M6 6l12 12"/></svg>
          </button>
        </div>
        <form @submit.prevent="submitEmployee" class="space-y-4">
          <div class="grid grid-cols-2 gap-3">
            <div class="col-span-2">
              <label class="text-xs font-medium text-slate-600 mb-1 block">Full Name *</label>
              <input v-model="form.employee_name" required placeholder="e.g. Arjun Kumar"
                class="w-full text-sm px-3 py-2.5 rounded-xl border border-slate-200 focus:outline-none focus:ring-2 focus:ring-violet-300 transition-all"/>
            </div>
            <div>
              <label class="text-xs font-medium text-slate-600 mb-1 block">Department *</label>
              <select v-model="form.department" required class="w-full text-sm px-3 py-2.5 rounded-xl border border-slate-200 focus:outline-none focus:ring-2 focus:ring-violet-300 transition-all">
                <option value="">Select</option>
                <option v-for="d in departments" :key="d" :value="d">{{ d }}</option>
              </select>
            </div>
            <div>
              <label class="text-xs font-medium text-slate-600 mb-1 block">Designation *</label>
              <select v-model="form.designation" required class="w-full text-sm px-3 py-2.5 rounded-xl border border-slate-200 focus:outline-none focus:ring-2 focus:ring-violet-300 transition-all">
                <option value="">Select</option>
                <option v-for="d in designations" :key="d" :value="d">{{ d }}</option>
              </select>
            </div>
            <div>
              <label class="text-xs font-medium text-slate-600 mb-1 block">Joining Date *</label>
              <input v-model="form.joining_date" type="date" required
                class="w-full text-sm px-3 py-2.5 rounded-xl border border-slate-200 focus:outline-none focus:ring-2 focus:ring-violet-300 transition-all"/>
            </div>
            <div>
              <label class="text-xs font-medium text-slate-600 mb-1 block">Basic Salary *</label>
              <input v-model="form.basic_salary" type="number" required placeholder="35000"
                class="w-full text-sm px-3 py-2.5 rounded-xl border border-slate-200 focus:outline-none focus:ring-2 focus:ring-violet-300 transition-all"/>
            </div>
            <div>
              <label class="text-xs font-medium text-slate-600 mb-1 block">Email</label>
              <input v-model="form.email" type="email" placeholder="name@company.com"
                class="w-full text-sm px-3 py-2.5 rounded-xl border border-slate-200 focus:outline-none focus:ring-2 focus:ring-violet-300 transition-all"/>
            </div>
            <div>
              <label class="text-xs font-medium text-slate-600 mb-1 block">Phone</label>
              <input v-model="form.phone" placeholder="9876543210"
                class="w-full text-sm px-3 py-2.5 rounded-xl border border-slate-200 focus:outline-none focus:ring-2 focus:ring-violet-300 transition-all"/>
            </div>
          </div>
          <div class="flex gap-3 pt-2">
            <button type="button" @click="showModal = false"
              class="flex-1 px-4 py-2.5 text-sm rounded-xl border border-slate-200 text-slate-600 hover:bg-slate-50 transition-all">Cancel</button>
            <button type="submit" :disabled="saving"
              class="flex-1 px-4 py-2.5 text-sm rounded-xl bg-violet-600 hover:bg-violet-700 text-white font-medium transition-all disabled:opacity-60 active:scale-95">
              {{ saving ? 'Saving…' : 'Save Employee' }}
            </button>
          </div>
        </form>
      </div>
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
              <label class="text-xs font-medium text-slate-600 mb-1 block">Department *</label>
              <select v-model="editForm.department" required class="w-full text-sm px-3 py-2.5 rounded-xl border border-slate-200 focus:outline-none focus:ring-2 focus:ring-violet-300 transition-all">
                <option value="">Select</option>
                <option v-for="d in departments" :key="d" :value="d">{{ d }}</option>
              </select>
            </div>
            <div>
              <label class="text-xs font-medium text-slate-600 mb-1 block">Designation *</label>
              <select v-model="editForm.designation" required class="w-full text-sm px-3 py-2.5 rounded-xl border border-slate-200 focus:outline-none focus:ring-2 focus:ring-violet-300 transition-all">
                <option value="">Select</option>
                <option v-for="d in designations" :key="d" :value="d">{{ d }}</option>
              </select>
            </div>
            <div>
              <label class="text-xs font-medium text-slate-600 mb-1 block">Joining Date *</label>
              <input v-model="editForm.joining_date" type="date" required
                class="w-full text-sm px-3 py-2.5 rounded-xl border border-slate-200 focus:outline-none focus:ring-2 focus:ring-violet-300 transition-all"/>
            </div>
            <div>
              <label class="text-xs font-medium text-slate-600 mb-1 block">Basic Salary *</label>
              <input v-model="editForm.basic_salary" type="number" required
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
              <select v-model="editForm.status" class="w-full text-sm px-3 py-2.5 rounded-xl border border-slate-200 focus:outline-none focus:ring-2 focus:ring-violet-300 transition-all">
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
              {{ saving ? 'Saving…' : 'Update Employee' }}
            </button>
          </div>
        </form>
      </div>
    </div>

  </div>
</template>

<script setup>
import { ref, onMounted, inject } from 'vue'
import { getEmployees, createEmployee, updateEmployee, deleteEmployee, getDepartments, getDesignations } from '../../api'

const toast        = inject('toast')
const employees    = ref([])
const departments  = ref([])
const designations = ref([])
const loading      = ref(true)
const showModal    = ref(false)
const showEdit     = ref(false)
const saving       = ref(false)
const search       = ref('')
const filterDept   = ref('')
const page         = ref(1)
const pageSize     = 10
const total        = ref(0)
const editId       = ref('')

const form = ref({ employee_name:'', department:'', designation:'', joining_date:'', basic_salary:'', email:'', phone:'', status:'Active' })
const editForm = ref({ employee_name:'', department:'', designation:'', joining_date:'', basic_salary:'', email:'', phone:'', status:'Active' })

let searchTimer = null
function debounceSearch() {
  clearTimeout(searchTimer)
  searchTimer = setTimeout(() => loadEmployees(1), 400)
}

async function loadEmployees(p = 1) {
  loading.value = true
  page.value = p
  try {
    const res = await getEmployees({ search: search.value, department: filterDept.value, page: p, page_size: pageSize })
    employees.value = res.data || []
    total.value     = res.total || 0
  } finally {
    loading.value = false
  }
}

async function submitEmployee() {
  saving.value = true
  try {
    await createEmployee({ ...form.value, status: 'Active' })
    toast('Employee created successfully', 'success')
    showModal.value = false
    form.value = { employee_name:'', department:'', designation:'', joining_date:'', basic_salary:'', email:'', phone:'' }
    loadEmployees(1)
  } catch(e) {
    toast(e.message, 'error')
  } finally {
    saving.value = false
  }
}

function openEdit(emp) {
  editId.value = emp.name
  editForm.value = {
    employee_name: emp.employee_name || '',
    department: emp.department || '',
    designation: emp.designation || '',
    joining_date: emp.joining_date || '',
    basic_salary: emp.basic_salary || '',
    email: emp.email || '',
    phone: emp.phone || '',
    status: emp.status || 'Active'
  }
  showEdit.value = true
}

async function submitEdit() {
  saving.value = true
  try {
    await updateEmployee(editId.value, editForm.value)
    toast('Employee updated successfully', 'success')
    showEdit.value = false
    loadEmployees(page.value)
  } catch(e) {
    toast(e.message, 'error')
  } finally {
    saving.value = false
  }
}

async function confirmDelete(emp) {
  if (!confirm(`Are you sure you want to delete ${emp.employee_name}? This action cannot be undone.`)) return
  try {
    await deleteEmployee(emp.name)
    toast('Employee deleted successfully', 'success')
    loadEmployees(page.value)
  } catch(e) {
    toast(e.message, 'error')
  }
}

const initials  = name => name?.split(' ').map(n => n[0]).join('').toUpperCase().slice(0,2) || '?'
const formatINR = n => '₹' + Number(n||0).toLocaleString('en-IN')
const formatDate = d => d ? new Date(d).toLocaleDateString('en-IN', { day:'2-digit', month:'short', year:'numeric' }) : '—'

onMounted(async () => {
  const [,d,des] = await Promise.all([loadEmployees(), getDepartments(), getDesignations()])
  departments.value  = d  || []
  designations.value = des || []
})
</script>

<style scoped>
@keyframes modal-in {
  from { opacity: 0; transform: scale(0.95) translateY(10px); }
  to   { opacity: 1; transform: scale(1) translateY(0); }
}
.animate-modal { animation: modal-in 0.2s cubic-bezier(0.4,0,0.2,1); }
</style>