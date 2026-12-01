<script setup lang="ts">
const { data, refresh } = await useFetch('/api/meetings')

const upcoming = computed(() => (data.value as { upcoming?: unknown[] } | null)?.upcoming ?? [])
const past = computed(() => (data.value as { past?: unknown[] } | null)?.past ?? [])
</script>

<template>
  <div>
    <div class="flex items-center justify-between mb-6">
      <h1 class="text-xl font-bold text-gray-900">Meetings</h1>
      <NuxtLink
        to="/meetings/new"
        class="px-4 py-2 text-sm font-medium bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors"
      >
        New meeting
      </NuxtLink>
    </div>

    <div class="mb-8">
      <h2 class="text-sm font-semibold text-gray-500 uppercase tracking-wide mb-3">Upcoming</h2>
      <div v-if="upcoming.length" class="space-y-2">
        <MeetingCard
          v-for="m in upcoming"
          :key="(m as { id: number }).id"
          :meeting="m as { id: number; title: string; scheduled_at: string; status: string }"
        />
      </div>
      <p v-else class="text-sm text-gray-400">No upcoming meetings scheduled.</p>
    </div>

    <div>
      <h2 class="text-sm font-semibold text-gray-500 uppercase tracking-wide mb-3">Past</h2>
      <div v-if="past.length" class="space-y-2">
        <MeetingCard
          v-for="m in past"
          :key="(m as { id: number }).id"
          :meeting="m as { id: number; title: string; scheduled_at: string; status: string }"
        />
      </div>
      <p v-else class="text-sm text-gray-400">No past meetings.</p>
    </div>
  </div>
</template>
