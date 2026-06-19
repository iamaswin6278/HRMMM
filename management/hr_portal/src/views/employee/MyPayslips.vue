<template>
  <div class="space-y-4">
    <div class="overflow-hidden rounded-2xl border border-slate-100 bg-white">
      <table class="w-full text-sm">
        <thead>
          <tr class="border-b border-slate-100 bg-slate-50">
            <th class="px-5 py-3 text-left text-xs font-medium uppercase tracking-wide text-slate-500">Period</th>
            <th class="px-4 py-3 text-right text-xs font-medium uppercase tracking-wide text-slate-500">Basic</th>
            <th class="px-4 py-3 text-right text-xs font-medium uppercase tracking-wide text-slate-500">Gross</th>
            <th class="px-4 py-3 text-right text-xs font-medium uppercase tracking-wide text-slate-500">Deductions</th>
            <th class="px-5 py-3 text-right text-xs font-medium uppercase tracking-wide text-slate-500">Net</th>
          </tr>
        </thead>
        <tbody>
          <tr v-if="loading"><td colspan="5" class="py-10 text-center text-slate-400">Loading…</td></tr>
          <tr v-else-if="!slips.length"><td colspan="5" class="py-10 text-center text-slate-400">No payslips generated yet</td></tr>
          <tr v-else v-for="slip in slips" :key="slip.name"
            @click="selected = slip"
            class="cursor-pointer border-b border-slate-50 transition-colors hover:bg-slate-50">
            <td class="px-5 py-3">
              <p class="font-medium text-slate-800">{{ slip.month }} {{ slip.year }}</p>
              <p class="text-xs text-slate-400">{{ slip.name }}</p>
            </td>
            <td class="px-4 py-3 text-right text-slate-600">{{ fmt(slip.basic_salary) }}</td>
            <td class="px-4 py-3 text-right font-medium text-slate-700">{{ fmt(slip.gross_salary) }}</td>
            <td class="px-4 py-3 text-right text-red-500">{{ fmt(slip.deduction) }}</td>
            <td class="px-5 py-3 text-right font-semibold text-emerald-700">{{ fmt(slip.net_salary) }}</td>
          </tr>
        </tbody>
      </table>
    </div>

    <!-- Detail Modal -->
    <div v-if="selected" class="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/40 backdrop-blur-sm" @click.self="selected = null">
      <div class="mx-4 w-full max-w-sm rounded-2xl bg-white p-6 shadow-xl">
        <div class="mb-4 flex items-center justify-between">
          <div>
            <h2 class="text-base font-semibold text-slate-800">Salary Slip</h2>
            <p class="text-xs text-slate-400">{{ selected.month }} {{ selected.year }}</p>
          </div>
          <button @click="selected = null" class="text-slate-400 hover:text-slate-600">
            <svg class="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2">
              <path stroke-linecap="round" stroke-linejoin="round" d="M6 18L18 6M6 6l12 12"/>
            </svg>
          </button>
        </div>
        <div class="space-y-2 text-sm">
          <Row label="Basic Salary" :value="fmt(selected.basic_salary)" />
          <Row label="HRA" :value="'+ ' + fmt(selected.hra)" color="emerald" />
          <Row label="DA" :value="'+ ' + fmt(selected.da)" color="emerald" />
          <div class="my-2 border-t border-slate-100"></div>
          <Row label="Gross Salary" :value="fmt(selected.gross_salary)" bold />
          <Row label="PF" :value="'- ' + fmt(selected.pf)" color="red" />
          <Row label="Tax" :value="'- ' + fmt(selected.tax)" color="red" />
          <div class="mt-3 flex justify-between rounded-xl bg-emerald-50 px-3 py-2.5">
            <span class="font-semibold text-emerald-800">Net Salary</span>
            <span class="text-base font-bold text-emerald-700">{{ fmt(selected.net_salary) }}</span>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, defineComponent, h } from 'vue'
import { getSalarySlips } from '../../api'

const slips = ref([])
const loading = ref(true)
const selected = ref(null)

const fmt = n => '₹' + Number(n || 0).toLocaleString('en-IN', { minimumFractionDigits: 2, maximumFractionDigits: 2 })

onMounted(async () => {
  try {
    const res = await getSalarySlips({ page_size: 24 })
    slips.value = res.data || []
  } finally {
    loading.value = false
  }
})

const Row = defineComponent({
  props: ['label', 'value', 'color', 'bold'],
  setup(props) {
    const colorMap = { emerald: 'text-emerald-600', red: 'text-red-500' }
    return () => h('div', { class: 'flex items-center justify-between py-1' }, [
      h('span', { class: `text-slate-500 ${props.bold ? 'font-medium text-slate-700' : ''}` }, props.label),
      h('span', { class: `${colorMap[props.color] || ''} ${props.bold ? 'font-medium' : ''}` }, props.value)
    ])
  }
})
</script>