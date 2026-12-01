<script setup lang="ts">
interface Stage {
  stage: string
  successes: string
  failures: string
  last_run: string
}

const { data, error } = await useFetch<{ stages: Stage[]; error?: string }>('/api/governance/bot-status')

const stageLabel: Record<string, string> = {
  fetch: 'Fetch',
  ai_generation: 'AI Generation',
  mastodon_publish: 'Publish',
}

function formatDate(iso: string | null) {
  if (!iso) return 'never'
  return new Date(iso).toLocaleString(undefined, { dateStyle: 'short', timeStyle: 'short' })
}
</script>

<template>
  <div class="bg-white rounded-lg border border-gray-200 p-5">
    <h3 class="text-sm font-semibold text-gray-700 mb-3">Bot Pipeline (last 24h)</h3>

    <div v-if="error || data?.error" class="text-xs text-red-500">
      Could not reach bot database
    </div>

    <table v-else-if="data?.stages?.length" class="w-full text-xs">
      <thead>
        <tr class="text-gray-400 text-left">
          <th class="pb-1 font-medium">Stage</th>
          <th class="pb-1 font-medium text-right">Success</th>
          <th class="pb-1 font-medium text-right">Failed</th>
          <th class="pb-1 font-medium text-right">Last run</th>
        </tr>
      </thead>
      <tbody class="divide-y divide-gray-50">
        <tr v-for="row in data.stages" :key="row.stage" class="text-gray-700">
          <td class="py-1.5">{{ stageLabel[row.stage] ?? row.stage }}</td>
          <td class="py-1.5 text-right text-green-600 font-medium">{{ row.successes }}</td>
          <td class="py-1.5 text-right" :class="Number(row.failures) > 0 ? 'text-red-500 font-medium' : 'text-gray-400'">{{ row.failures }}</td>
          <td class="py-1.5 text-right text-gray-400">{{ formatDate(row.last_run) }}</td>
        </tr>
      </tbody>
    </table>

    <p v-else class="text-xs text-gray-400">No executions in the last 24 hours</p>
  </div>
</template>
