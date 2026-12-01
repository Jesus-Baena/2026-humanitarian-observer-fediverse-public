<script setup lang="ts">
defineProps<{
  label: string
  value: number | string | null
  description?: string
}>()
</script>

<template>
  <div class="bg-white rounded-lg border border-gray-200 p-5">
    <p class="text-xs font-medium text-gray-500 uppercase tracking-wide">{{ label }}</p>
    <p class="mt-2 text-3xl font-bold text-gray-900">
      {{ value !== null ? value : '—' }}
    </p>
    <p v-if="description" class="mt-1 text-xs text-gray-400">{{ description }}</p>
  </div>
</template>
