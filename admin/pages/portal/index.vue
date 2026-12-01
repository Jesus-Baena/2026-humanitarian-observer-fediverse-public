<script setup lang="ts">
const { data: stats } = await useFetch('/api/governance/stats')
const { data: meetings } = await useFetch('/api/meetings')

const upcomingCount = computed(() => (meetings.value as { upcoming?: unknown[] } | null)?.upcoming?.length ?? 0)
</script>

<template>
  <div>
    <h1 class="text-xl font-bold text-gray-900 mb-6">Dashboard</h1>

    <div class="grid grid-cols-2 gap-4 mb-8 lg:grid-cols-4">
      <StatCard
        label="Active users (month)"
        :value="(stats as { activeUsersMonth?: number } | null)?.activeUsersMonth ?? null"
      />
      <StatCard
        label="Active users (6 months)"
        :value="(stats as { activeUsersHalfYear?: number } | null)?.activeUsersHalfYear ?? null"
      />
      <StatCard
        label="Pending approvals"
        :value="(stats as { pendingApprovals?: number } | null)?.pendingApprovals ?? null"
        description="Review in Approvals"
      />
      <StatCard
        label="Open reports"
        :value="(stats as { openReports?: number } | null)?.openReports ?? null"
      />
    </div>

    <div class="grid grid-cols-1 gap-6 lg:grid-cols-2 mb-8">
      <NuxtLink
        to="/governance/applications"
        class="block rounded-lg border border-gray-200 bg-white p-4 hover:border-blue-300 hover:bg-blue-50/40 transition-colors"
      >
        <h2 class="text-sm font-semibold text-gray-900">Moderator applications</h2>
        <p class="text-xs text-gray-500 mt-1">Review people who applied to join the moderation team.</p>
      </NuxtLink>
      <NuxtLink
        to="/resources"
        class="block rounded-lg border border-gray-200 bg-white p-4 hover:border-blue-300 hover:bg-blue-50/40 transition-colors"
      >
        <h2 class="text-sm font-semibold text-gray-900">Resources</h2>
        <p class="text-xs text-gray-500 mt-1">Tutorials, guides, and governance documents for moderators.</p>
      </NuxtLink>
    </div>

    <div class="grid grid-cols-1 gap-6 lg:grid-cols-2">
      <div>
        <div class="flex items-center justify-between mb-3">
          <h2 class="text-sm font-semibold text-gray-700">Upcoming meetings</h2>
          <NuxtLink to="/meetings" class="text-xs text-blue-600 hover:underline">View all</NuxtLink>
        </div>
        <div v-if="upcomingCount" class="space-y-2">
          <MeetingCard
            v-for="m in (meetings as { upcoming?: unknown[] } | null)?.upcoming?.slice(0, 3) ?? []"
            :key="(m as { id: number }).id"
            :meeting="m as { id: number; title: string; scheduled_at: string; status: string }"
          />
        </div>
        <p v-else class="text-sm text-gray-400">No upcoming meetings. <NuxtLink to="/meetings/new" class="text-blue-600 hover:underline">Schedule one</NuxtLink></p>
      </div>

      <BotStatusWidget />
    </div>
  </div>
</template>
