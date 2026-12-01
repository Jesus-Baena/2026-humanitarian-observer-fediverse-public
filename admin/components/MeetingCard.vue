<script setup lang="ts">
defineProps<{
  meeting: {
    id: number
    title: string
    scheduled_at: string
    status: string
  }
}>()

function formatDate(iso: string) {
  return new Date(iso).toLocaleString(undefined, { dateStyle: 'medium', timeStyle: 'short' })
}
</script>

<template>
  <NuxtLink
    :to="`/meetings/${meeting.id}`"
    class="block bg-white rounded-lg border border-gray-200 p-4 hover:border-blue-300 transition-colors"
  >
    <div class="flex items-start justify-between gap-3">
      <span class="font-medium text-gray-900 text-sm">{{ meeting.title }}</span>
      <span
        class="shrink-0 inline-block px-2 py-0.5 rounded text-xs font-medium"
        :class="meeting.status === 'concluded' ? 'bg-gray-100 text-gray-500' : 'bg-blue-50 text-blue-700'"
      >
        {{ meeting.status }}
      </span>
    </div>
    <p class="mt-1 text-xs text-gray-400">{{ formatDate(meeting.scheduled_at) }}</p>
  </NuxtLink>
</template>
