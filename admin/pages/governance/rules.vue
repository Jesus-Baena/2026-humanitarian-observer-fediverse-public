<script setup lang="ts">
interface Rule {
  id: string
  text: string
  hint: string
}

const { data } = await useFetch('/api/governance/rules')
const rules = computed(() => (data.value as { rules?: Rule[] } | null)?.rules ?? [])
</script>

<template>
  <div class="max-w-2xl">
    <h1 class="text-xl font-bold text-gray-900 mb-2">Instance rules</h1>
    <p class="text-sm text-gray-400 mb-6">
      Rules are managed in the
      <a href="https://humanitarian.observer/admin/rules" target="_blank" class="text-blue-600 hover:underline">Mastodon admin panel</a>.
    </p>

    <ol v-if="rules.length" class="space-y-4">
      <li
        v-for="(rule, i) in rules"
        :key="rule.id"
        class="bg-white rounded-lg border border-gray-200 p-4"
      >
        <div class="flex gap-3">
          <span class="text-sm font-bold text-gray-300 shrink-0">{{ i + 1 }}</span>
          <div>
            <p class="text-sm font-medium text-gray-900">{{ rule.text }}</p>
            <p v-if="rule.hint" class="mt-1 text-xs text-gray-400">{{ rule.hint }}</p>
          </div>
        </div>
      </li>
    </ol>

    <p v-else class="text-sm text-gray-400">No rules found.</p>
  </div>
</template>
