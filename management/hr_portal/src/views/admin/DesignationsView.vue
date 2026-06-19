<template>
  <div class="p-2 sm:p-6 space-y-4">
    <div class="flex flex-wrap items-center justify-between gap-3">
      <p class="text-sm text-slate-500">Manage job designations / titles</p>
      <div class="flex items-center gap-2">
        <input v-model="newName" placeholder="Designation name" @keyup.enter="addItem"
          class="w-40 sm:w-56 text-sm px-3 py-2 rounded-xl border border-slate-200 bg-white focus:outline-none focus:ring-2 focus:ring-violet-300"/>
        <button @click="addItem" :disabled="!newName.trim() || saving"
          class="flex items-center gap-2 px-3 sm:px-4 py-2 bg-violet-600 hover:bg-violet-700 text-white text-sm font-medium rounded-xl transition-all hover:shadow-md active:scale-95 disabled:opacity-60">
          <svg class="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2"><path stroke-linecap="round" stroke-linejoin="round" d="M12 4v16m8-8H4"/></svg>
          <span class="hidden sm:inline">Add</span>
        </button>
      </div>
    </div>

    <div class="bg-white rounded-2xl border border-slate-100 overflow-hidden">
      <div class="overflow-auto max-h-[70vh]">
        <table class="w-full text-sm min-w-[400px]">
          <thead class="sticky top-0 z-10">
            <tr class="border-b border-slate-100 bg-slate-50">
              <th class="text-left px-5 py-3 font-medium text-slate-500 text-xs uppercase tracking-wide">Designation</th>
              <th class="text-center px-4 py-3 font-medium text-slate-500 text-xs uppercase tracking-wide w-24">Actions</th>
            </tr>
          </thead>
          <tbody>
            <tr v-if="loading"><td colspan="2" class="py-10 text-center text-slate-400">Loading…</td></tr>
            <tr v-else-if="!items.length"><td colspan="2" class="py-10 text-center text-slate-400">No designations found</td></tr>
            <tr v-else v-for="item in items" :key="item" class="border-b border-slate-50 hover:bg-slate-50 transition-colors">
              <td class="px-5 py-4">
                <div class="flex items-center gap-3">
                  <div class="w-8 h-8 rounded-lg bg-blue-100 flex items-center justify-center">
                    <svg class="w-4 h-4 text-blue-600" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2"><path stroke-linecap="round" stroke-linejoin="round" d="M10 6H5a2 2 0 00-2 2v9a2 2 0 002 2h14a2 2 0 002-2V8a2 2 0 00-2-2h-5m-4 0V5a2 2 0 114 0v1m-4 0a2 2 0 104 0m-5 8a2 2 0 100-4 2 2 0 000 4zm0 0c1.306 0 2.417.835 2.83 2M9 14a3.001 3.001 0 00-2.83 2M15 11h3m-3 4h2"/></svg>
                  </div>
                  <span class="font-medium text-slate-800">{{ item }}</span>
                </div>
              </td>
              <td class="px-4 py-4 text-center">
                <button @click="handleDelete(item)" class="p-2 rounded-lg text-slate-400 hover:text-red-600 hover:bg-red-50 transition-all" title="Delete">
                  <svg class="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2"><path stroke-linecap="round" stroke-linejoin="round" d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16"/></svg>
                </button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, inject } from 'vue'
import { getDesignations, createDesignation, deleteDesignation } from '../../api'

const toast = inject('toast')
const items = ref([])
const loading = ref(true)
const saving = ref(false)
const newName = ref('')

async function load() {
  loading.value = true
  try { items.value = await getDesignations() || [] }
  finally { loading.value = false }
}

async function addItem() {
  if (!newName.value.trim()) return
  saving.value = true
  try {
    await createDesignation(newName.value.trim())
    toast('Designation created', 'success')
    newName.value = ''
    load()
  } catch(e) { toast(e.message, 'error') }
  finally { saving.value = false }
}

async function handleDelete(name) {
  if (!confirm(`Delete designation "${name}"?`)) return
  try {
    await deleteDesignation(name)
    toast('Designation deleted', 'success')
    load()
  } catch(e) { toast(e.message, 'error') }
}

onMounted(load)
</script>
