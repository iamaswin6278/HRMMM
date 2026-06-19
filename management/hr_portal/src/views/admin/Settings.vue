<template>
  <div class="space-y-4">
    <div class="flex items-center justify-between">
      <input v-model="search" @input="debounceSearch" type="text" placeholder="Search users..."
        class="w-64 rounded-xl border border-slate-200 bg-white px-4 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-violet-300"/>
    </div>

    <div class="overflow-hidden rounded-2xl border border-slate-100 bg-white">
      <div class="overflow-auto max-h-[70vh]">
      <table class="w-full text-sm min-w-[700px]">
        <thead>
          <tr class="border-b border-slate-100 bg-slate-50 sticky top-0 z-10">
            <th class="px-5 py-3 text-left text-xs font-medium uppercase tracking-wide text-slate-500">User</th>
            <th class="px-4 py-3 text-left text-xs font-medium uppercase tracking-wide text-slate-500">Roles</th>
            <th class="px-4 py-3 text-left text-xs font-medium uppercase tracking-wide text-slate-500">Last Login</th>
            <th class="px-4 py-3 text-left text-xs font-medium uppercase tracking-wide text-slate-500">Status</th>
            <th class="px-4 py-3 text-right text-xs font-medium uppercase tracking-wide text-slate-500">Actions</th>
          </tr>
        </thead>
        <tbody>
          <tr v-if="loading"><td colspan="5" class="py-10 text-center text-slate-400">Loading…</td></tr>
          <tr v-else-if="!users.length"><td colspan="5" class="py-10 text-center text-slate-400">No users found</td></tr>
          <tr v-else v-for="u in users" :key="u.name" class="border-b border-slate-50 transition-colors hover:bg-slate-50">
            <td class="px-5 py-3">
              <p class="font-medium text-slate-800">{{ u.full_name || u.name }}</p>
              <p class="text-xs text-slate-400">{{ u.email }}</p>
            </td>
            <td class="px-4 py-3">
              <div class="flex flex-wrap gap-1">
                <span v-for="r in displayRoles(u.roles)" :key="r"
                  :class="['rounded-full px-2 py-0.5 text-[10px] font-medium',
                    r === 'HR Manager' ? 'bg-violet-100 text-violet-700' :
                    r === 'HR User' ? 'bg-blue-100 text-blue-700' :
                    r === 'System Manager' ? 'bg-rose-100 text-rose-700' :
                    'bg-emerald-100 text-emerald-700']">
                  {{ r }}
                </span>
              </div>
            </td>
            <td class="px-4 py-3 text-xs text-slate-500">{{ formatDate(u.last_login) }}</td>
            <td class="px-4 py-3">
              <span :class="['inline-flex rounded-full px-2.5 py-0.5 text-xs font-medium',
                u.enabled ? 'bg-emerald-50 text-emerald-700' : 'bg-slate-100 text-slate-500']">
                {{ u.enabled ? 'Active' : 'Disabled' }}
              </span>
            </td>
            <td class="px-4 py-3 text-right">
              <div class="flex justify-end gap-2">
                <button @click="editRoles(u)"
                  class="rounded-lg bg-violet-50 px-2.5 py-1 text-xs font-medium text-violet-700 hover:bg-violet-100">
                  Roles
                </button>
                <button @click="resetPwd(u)"
                  class="rounded-lg bg-amber-50 px-2.5 py-1 text-xs font-medium text-amber-700 hover:bg-amber-100">
                  Reset
                </button>
                <button @click="toggleStatus(u)"
                  :class="['rounded-lg px-2.5 py-1 text-xs font-medium',
                    u.enabled ? 'bg-red-50 text-red-600 hover:bg-red-100' : 'bg-emerald-50 text-emerald-700 hover:bg-emerald-100']">
                  {{ u.enabled ? 'Disable' : 'Enable' }}
                </button>
              </div>
            </td>
          </tr>
        </tbody>
      </table>
      </div>
    </div>

    <!-- Roles Modal -->
    <div v-if="editing" class="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/40 backdrop-blur-sm" @click.self="editing = null">
      <div class="mx-4 w-full max-w-md rounded-2xl bg-white p-6 shadow-xl">
        <h2 class="mb-1 text-base font-semibold text-slate-800">Edit Roles</h2>
        <p class="mb-4 text-xs text-slate-500">{{ editing.full_name }} · {{ editing.email }}</p>

        <div class="space-y-2">
          <label v-for="role in availableRoles" :key="role"
            class="flex cursor-pointer items-center gap-3 rounded-xl border border-slate-200 p-3 transition-colors hover:bg-slate-50">
            <input type="checkbox" :value="role" v-model="selectedRoles"
              class="h-4 w-4 rounded text-violet-600 focus:ring-violet-500"/>
            <div>
              <p class="text-sm font-medium text-slate-700">{{ role }}</p>
              <p class="text-xs text-slate-400">{{ roleDescriptions[role] }}</p>
            </div>
          </label>
        </div>

        <div class="mt-5 flex gap-3">
          <button @click="editing = null"
            class="flex-1 rounded-xl border border-slate-200 px-4 py-2.5 text-sm text-slate-600 hover:bg-slate-50">
            Cancel
          </button>
          <button @click="saveRoles" :disabled="saving"
            class="flex-1 rounded-xl bg-violet-600 px-4 py-2.5 text-sm font-medium text-white transition-all hover:bg-violet-700 disabled:opacity-60">
            {{ saving ? 'Saving…' : 'Save' }}
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, inject } from 'vue'
import { listPortalUsers, updateUserRoles, toggleUserStatus, resetUserPassword } from '../../api'

const toast = inject('toast', () => {})
const users = ref([])
const loading = ref(true)
const search = ref('')
const editing = ref(null)
const selectedRoles = ref([])
const saving = ref(false)

const availableRoles = ['HR Manager', 'HR User', 'Employee Self Service', 'System Manager']
const roleDescriptions = {
  'HR Manager': 'Full HR access — manage employees, payroll, leave',
  'HR User': 'Limited HR access — view-only for most modules',
  'Employee Self Service': 'Access own profile, attendance, leave, payslips',
  'System Manager': 'Full system administration access'
}

let timer = null
function debounceSearch() {
  clearTimeout(timer)
  timer = setTimeout(load, 400)
}

async function load() {
  loading.value = true
  try {
    const res = await listPortalUsers({ search: search.value })
    users.value = res.data || []
  } finally {
    loading.value = false
  }
}

function displayRoles(roles) {
  // Only show HR-related roles for cleanliness
  return (roles || []).filter(r =>
    ['HR Manager', 'HR User', 'Employee Self Service', 'System Manager'].includes(r)
  )
}

function editRoles(user) {
  editing.value = user
  selectedRoles.value = [...(user.roles || [])].filter(r =>
    availableRoles.includes(r)
  )
}

async function saveRoles() {
  saving.value = true
  try {
    // Preserve non-HR roles
    const existing = editing.value.roles || []
    const nonManaged = existing.filter(r => !availableRoles.includes(r))
    const finalRoles = [...new Set([...nonManaged, ...selectedRoles.value])]

    await updateUserRoles(editing.value.name, finalRoles)
    toast?.('Roles updated successfully', 'success')
    editing.value = null
    load()
  } catch (e) {
    toast?.(e.message, 'error')
  } finally {
    saving.value = false
  }
}

async function toggleStatus(user) {
  try {
    await toggleUserStatus(user.name, user.enabled ? 0 : 1)
    toast?.(`User ${user.enabled ? 'disabled' : 'enabled'}`, 'success')
    load()
  } catch (e) {
    toast?.(e.message, 'error')
  }
}

async function resetPwd(user) {
  if (!confirm(`Reset password for ${user.full_name}? They will receive an email with a new temporary password.`)) return
  try {
    await resetUserPassword(user.name)
    toast?.('Password reset successfully — user notified by email', 'success')
  } catch (e) {
    toast?.(e.message, 'error')
  }
}

const formatDate = d => d ? new Date(d).toLocaleDateString('en-IN', { day: '2-digit', month: 'short', hour: '2-digit', minute: '2-digit' }) : 'Never'

onMounted(load)
</script>