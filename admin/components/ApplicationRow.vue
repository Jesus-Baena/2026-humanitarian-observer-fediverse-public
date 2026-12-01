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

const props = defineProps<{ application: Application }>()
const emit = defineEmits<{ reviewed: [id: number, status: string] }>()

const loading = ref<'approve' | 'reject' | null>(null)

async function act(action: 'approve' | 'reject') {
  loading.value = action
  try {
    const res = await $fetch<{ application: Application }>(`/api/applications/${props.application.id}`, {
      method: 'POST',
      body: { action },
    })
    emit('reviewed', props.application.id, res.application.status)
  } finally {
    loading.value = null
  }
}

function formatDate(iso: string) {
  return new Date(iso.replace(' ', 'T') + 'Z').toLocaleDateString(undefined, { dateStyle: 'medium' })
}

const statusClass: Record<string, string> = {
  pending: 'bg-amber-50 text-amber-700',
  approved: 'bg-green-50 text-green-700',
  rejected: 'bg-red-50 text-red-600',
}
</script>

<template>
  <div class="bg-white rounded-lg border border-gray-200 p-4">
    <div class="flex items-start justify-between gap-4">
      <div>
        <div class="font-medium text-sm text-gray-900">{{ application.name }}</div>
        <div class="text-xs text-gray-500">
          <a :href="`mailto:${application.contact_email}`" class="hover:underline">{{ application.contact_email }}</a>
          <span v-if="application.mastodon_handle"> · {{ application.mastodon_handle }}</span>
        </div>
      </div>
      <span
        class="shrink-0 px-2 py-0.5 text-xs font-medium rounded-full"
        :class="statusClass[application.status] ?? 'bg-gray-100 text-gray-600'"
      >
        {{ application.status }}
      </span>
    </div>

    <p class="mt-3 text-sm text-gray-700 whitespace-pre-line">{{ application.motivation }}</p>
    <p v-if="application.experience" class="mt-2 text-xs text-gray-500 whitespace-pre-line">
      <span class="font-medium text-gray-600">Experience:</span> {{ application.experience }}
    </p>

    <div class="mt-4 flex items-center justify-between">
      <span class="text-xs text-gray-400">
        Applied {{ formatDate(application.created_at) }}
        <template v-if="application.reviewed_by"> · reviewed by @{{ application.reviewed_by }}</template>
      </span>
      <div v-if="application.status === 'pending'" class="flex gap-2">
        <button
          class="px-3 py-1 text-xs font-medium rounded bg-green-50 text-green-700 hover:bg-green-100 disabled:opacity-50 transition-colors"
          :disabled="loading !== null"
          @click="act('approve')"
        >
          {{ loading === 'approve' ? '...' : 'Approve' }}
        </button>
        <button
          class="px-3 py-1 text-xs font-medium rounded bg-red-50 text-red-600 hover:bg-red-100 disabled:opacity-50 transition-colors"
          :disabled="loading !== null"
          @click="act('reject')"
        >
          {{ loading === 'reject' ? '...' : 'Reject' }}
        </button>
      </div>
    </div>
  </div>
</template>
