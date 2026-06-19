<template>
  <div class="space-y-6">

    <!-- Profile card -->
    <div class="rounded-2xl border border-slate-100 bg-white p-6">
      <div class="flex items-center gap-4">
        <div class="flex h-16 w-16 items-center justify-center rounded-2xl bg-gradient-to-br from-emerald-500 to-teal-500 text-xl font-bold text-white shadow-lg shadow-emerald-500/25">
          {{ auth.initials }}
        </div>
        <div>
          <h2 class="text-xl font-semibold text-slate-800">{{ auth.fullName }}</h2>
          <p class="text-sm text-slate-500">{{ profile.designation }} · {{ profile.department }}</p>
        </div>
      </div>

      <div class="mt-6 grid gap-3 sm:grid-cols-2">
        <Info label="Employee ID" :value="empId" />
        <Info label="Email" :value="profile.email" />
        <Info label="Phone" :value="profile.phone" />
        <Info label="Joining Date" :value="formatDate(profile.joining_date)" />
      </div>
    </div>

    <!-- Change password -->
    <div class="rounded-2xl border border-slate-100 bg-white p-6">
      <h3 class="mb-4 text-sm font-semibold text-slate-700">Change Password</h3>
      <form @submit.prevent="submitPassword" class="grid gap-3 sm:grid-cols-2">
        <div class="sm:col-span-2">
          <label class="mb-1 block text-xs font-medium text-slate-600">Current Password</label>
          <input v-model="pwForm.old" type="password" required
            class="w-full rounded-xl border border-slate-200 px-3 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-emerald-300"/>
        </div>
        <div>
          <label class="mb-1 block text-xs font-medium text-slate-600">New Password</label>
          <input v-model="pwForm.new1" type="password" required minlength="6"
            class="w-full rounded-xl border border-slate-200 px-3 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-emerald-300"/>
        </div>
        <div>
          <label class="mb-1 block text-xs font-medium text-slate-600">Confirm New</label>
          <input v-model="pwForm.new2" type="password" required minlength="6"
            class="w-full rounded-xl border border-slate-200 px-3 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-emerald-300"/>
        </div>
        <div class="sm:col-span-2">
          <button type="submit" :disabled="saving"
            class="rounded-xl bg-emerald-600 px-5 py-2.5 text-sm font-medium text-white transition-all hover:bg-emerald-700 active:scale-95 disabled:opacity-60">
            {{ saving ? 'Updating…' : 'Update Password' }}
          </button>
        </div>
      </form>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, inject, defineComponent, h } from 'vue'
import { useAuthStore } from '../../store/auth'
import { getMySummary } from '../../api'
import { changePassword } from '../../api/auth'

const auth = useAuthStore()
const toast = inject('toast', () => {})
const profile = ref({})
const empId = ref('')
const saving = ref(false)
const pwForm = ref({ old: '', new1: '', new2: '' })

const formatDate = d => d ? new Date(d).toLocaleDateString('en-IN', { day: '2-digit', month: 'short', year: 'numeric' }) : '—'

async function submitPassword() {
  if (pwForm.value.new1 !== pwForm.value.new2) {
    toast?.('Passwords do not match', 'error')
    return
  }
  saving.value = true
  try {
    await changePassword(pwForm.value.old, pwForm.value.new1)
    toast?.('Password updated successfully', 'success')
    pwForm.value = { old: '', new1: '', new2: '' }
  } catch (e) {
    toast?.(e.message, 'error')
  } finally {
    saving.value = false
  }
}

onMounted(async () => {
  const data = await getMySummary()
  profile.value = data.profile || {}
  empId.value = data.employee_id
})

const Info = defineComponent({
  props: ['label', 'value'],
  setup(props) {
    return () => h('div', { class: 'rounded-xl border border-slate-100 px-4 py-3' }, [
      h('p', { class: 'text-xs text-slate-400' }, props.label),
      h('p', { class: 'mt-1 text-sm font-medium text-slate-800' }, props.value || '—')
    ])
  }
})
</script>