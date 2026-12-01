<script setup lang="ts">
interface Application {
  id: number
  name: string
  contact_email: string
  mastodon_handle: string | null
  motivation: string
  experience: string | null
  status: string
  review_notes: string | null
  reviewed_by: string | null
  created_at: string
}

const { data } = await useFetch('/api/applications')
const applications = ref<Application[]>([])

watch(data, (val) => {
  applications.value = (val as { applications?: Application[] } | null)?.applications ?? []
}, { immediate: true })

const pending = computed(() => applications.value.filter(a => a.status === 'pending'))
const reviewed = computed(() => applications.value.filter(a => a.status !== 'pending'))

function onReviewed(id: number, status: string) {
  const app = applications.value.find(a => a.id === id)
  if (app) app.status = status
}
</script>

<template>
  <div>
    <h1 class="text-xl font-bold text-gray-900 mb-1">Moderator applications</h1>
    <p class="text-sm text-gray-500 mb-6">
      Approving an application records the decision here. To grant moderation
      powers, assign the <span class="font-medium">Moderator</span> role to the
      account in Mastodon's admin settings.
    </p>

    <div v-if="pending.length" class="space-y-3 mb-8">
      <h2 class="text-sm font-semibold text-gray-700">Pending ({{ pending.length }})</h2>
      <ApplicationRow
        v-for="app in pending"
        :key="app.id"
        :application="app"
        @reviewed="onReviewed"
      />
    </div>

    <div v-if="reviewed.length" class="space-y-3">
      <h2 class="text-sm font-semibold text-gray-700">Reviewed</h2>
      <ApplicationRow
        v-for="app in reviewed"
        :key="app.id"
        :application="app"
        @reviewed="onReviewed"
      />
    </div>

    <div v-if="!applications.length" class="text-center py-16 text-gray-400">
      <svg class="h-10 w-10 mx-auto mb-3 text-gray-200" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="1.5">
        <path stroke-linecap="round" stroke-linejoin="round" d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z" />
      </svg>
      <p class="text-sm">No applications yet</p>
    </div>
  </div>
</template>
