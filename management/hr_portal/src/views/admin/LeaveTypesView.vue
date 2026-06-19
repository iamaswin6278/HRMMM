<template>
  <div class="p-2 sm:p-6 space-y-4">
    <div class="flex flex-wrap items-center justify-between gap-3">
      <p class="text-sm text-slate-500">Manage leave categories and allowances</p>
      <button @click="openAdd"
        class="flex items-center gap-2 px-3 sm:px-4 py-2 bg-violet-600 hover:bg-violet-700 text-white text-sm font-medium rounded-xl transition-all hover:shadow-md active:scale-95">
        <svg class="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2"><path stroke-linecap="round" stroke-linejoin="round" d="M12 4v16m8-8H4"/></svg>
        <span class="hidden sm:inline">Add Leave Type</span>
      </button>
    </div>

    <div class="bg-white rounded-2xl border border-slate-100 overflow-hidden">
      <div class="overflow-auto max-h-[70vh]">
        <table class="w-full text-sm min-w-[500px]">
          <thead class="sticky top-0 z-10">
            <tr class="border-b border-slate-100 bg-slate-50">
              <th class="text-left px-5 py-3 font-medium text-slate-500 text-xs uppercase tracking-wide">Leave Type</th>
              <th class="text-center px-4 py-3 font-medium text-slate-500 text-xs uppercase tracking-wide">Allowed Days</th>
              <th class="text-center px-4 py-3 font-medium text-slate-500 text-xs uppercase tracking-wide w-28">Actions</th>
            </tr>
          </thead>
          <tbody>
            <tr v-if="loading"><td colspan="3" class="py-10 text-center text-slate-400">Loading…</td></tr>
            <tr v-else-if="!items.length"><td colspan="3" class="py-10 text-center text-slate-400">No leave types found</td></tr>
            <tr v-else v-for="item in items" :key="item.leave_name" class="border-b border-slate-50 hover:bg-slate-50 transition-colors">
              <td class="px-5 py-4">
                <div class="flex items-center gap-3">
                  <div class="w-8 h-8 rounded-lg bg-amber-100 flex items-center justify-center">
                    <svg class="w-4 h-4 text-amber-600" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2"><path stroke-linecap="round" stroke-linejoin="round" d="M7 7h.01M7 3h5c.512 0 1.024.195 1.414.586l7 7a2 2 0 010 2.828l-7 7a2 2 0 01-2.828 0l-7-7A1.994 1.994 0 013 12V7a4 4 0 014-4z"/></svg>
                  </div>
                  <span class="font-medium text-slate-800">{{ item.leave_name }}</span>
                </div>
              </td>
              <td class="px-4 py-4 text-center">
                <span class="inline-flex items-center px-3 py-1 rounded-full text-xs font-semibold bg-amber-50 text-amber-700">
                  {{ item.allowed_days }} days
                </span>
              </td>
              <td class="px-4 py-4">
                <div class="flex items-center justify-center gap-1">
                  <button @click="openEditModal(item)" class="p-2 rounded-lg text-slate-400 hover:text-violet-600 hover:bg-violet-50 transition-all" title="Edit">
                    <svg class="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2"><path stroke-linecap="round" stroke-linejoin="round" d="M11 5H6a2 2 0 00-2 2v11a2 2 0 002 2h11a2 2 0 002-2v-5m-1.414-9.414a2 2 0 112.828 2.828L11.828 15H9v-2.828l8.586-8.586z"/></svg>
                  </button>
                  <button @click="handleDelete(item.leave_name)" class="p-2 rounded-lg text-slate-400 hover:text-red-600 hover:bg-red-50 transition-all" title="Delete">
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
      <div class="bg-white rounded-2xl shadow-xl w-full max-w-sm mx-4 p-6 animate-modal">
        <h2 class="text-base font-semibold text-slate-800 mb-4">{{ editing ? 'Edit' : 'Add' }} Leave Type</h2>
        <form @submit.prevent="submitForm" class="space-y-3">
          <div>
            <label class="text-xs font-medium text-slate-600 mb-1 block">Leave Name *</label>
            <input v-model="form.leave_name" required :disabled="!!editing"
              :class="['w-full text-sm px-3 py-2.5 rounded-xl border border-slate-200 focus:outline-none focus:ring-2 focus:ring-violet-300', editing ? 'bg-slate-50 text-slate-500' : '']"/>
          </div>
          <div>
            <label class="text-xs font-medium text-slate-600 mb-1 block">Allowed Days *</label>
            <input v-model="form.allowed_days" type="number" required min="1"
              class="w-full text-sm px-3 py-2.5 rounded-xl border border-slate-200 focus:outline-none focus:ring-2 focus:ring-violet-300"/>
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
import { ref, onMounted, inject } from 'vue'
import { getLeaveTypes, createLeaveType, updateLeaveType, deleteLeaveType } from '../../api'

const toast = inject('toast')
const items = ref([])
const loading = ref(true)
const showModal = ref(false)
const saving = ref(false)
const editing = ref(null)

const form = ref({ leave_name: '', allowed_days: 15 })

async function load() {
  loading.value = true
  try { items.value = await getLeaveTypes() || [] }
  finally { loading.value = false }
}

function openAdd() {
  editing.value = null
  form.value = { leave_name: '', allowed_days: 15 }
  showModal.value = true
}

function openEditModal(item) {
  editing.value = item.leave_name
  form.value = { leave_name: item.leave_name, allowed_days: item.allowed_days }
  showModal.value = true
}

async function submitForm() {
  saving.value = true
  try {
    if (editing.value) {
      await updateLeaveType(form.value.leave_name, form.value.allowed_days)
      toast('Leave type updated', 'success')
    } else {
      await createLeaveType(form.value.leave_name, form.value.allowed_days)
      toast('Leave type created', 'success')
    }
    showModal.value = false
    load()
  } catch(e) { toast(e.message, 'error') }
  finally { saving.value = false }
}

async function handleDelete(name) {
  if (!confirm(`Delete leave type "${name}"?`)) return
  try {
    await deleteLeaveType(name)
    toast('Leave type deleted', 'success')
    load()
  } catch(e) { toast(e.message, 'error') }
}

onMounted(load)
</script>

<style scoped>
@keyframes modal-in { from { opacity:0; transform:scale(0.95) translateY(10px); } to { opacity:1; transform:scale(1) translateY(0); } }
.animate-modal { animation: modal-in 0.2s cubic-bezier(0.4,0,0.2,1); }
</style>
