<script setup lang="ts">
const title = ref('')
const scheduledAt = ref('')
const agendaItems = ref<string[]>([])
const submitting = ref(false)
const error = ref('')

async function submit() {
  if (!title.value.trim() || !scheduledAt.value) return
  submitting.value = true
  error.value = ''
  try {
    const { meeting } = await $fetch('/api/meetings', {
      method: 'POST',
      body: {
        title: title.value,
        scheduledAt: scheduledAt.value,
        agendaItems: agendaItems.value.filter(Boolean),
      },
    }) as { meeting: { id: number } }
    await navigateTo(`/meetings/${meeting.id}`)
  } catch (e: unknown) {
    error.value = (e as { statusMessage?: string })?.statusMessage ?? 'Something went wrong'
    submitting.value = false
  }
}
</script>

<template>
  <div class="max-w-xl">
    <div class="flex items-center gap-3 mb-6">
      <NuxtLink to="/meetings" class="text-gray-400 hover:text-gray-600">
        <svg class="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2">
          <path stroke-linecap="round" stroke-linejoin="round" d="M15 19l-7-7 7-7" />
        </svg>
      </NuxtLink>
      <h1 class="text-xl font-bold text-gray-900">New meeting</h1>
    </div>

    <form class="space-y-5" @submit.prevent="submit">
      <div>
        <label class="block text-sm font-medium text-gray-700 mb-1">Title</label>
        <input
          v-model="title"
          type="text"
          required
          placeholder="e.g. April governance meeting"
          class="w-full border-gray-200 rounded-md text-sm"
        />
      </div>

      <div>
        <label class="block text-sm font-medium text-gray-700 mb-1">Date & time</label>
        <input
          v-model="scheduledAt"
          type="datetime-local"
          required
          class="w-full border-gray-200 rounded-md text-sm"
        />
      </div>

      <div>
        <label class="block text-sm font-medium text-gray-700 mb-2">Agenda</label>
        <AgendaEditor v-model="agendaItems" />
      </div>

      <p v-if="error" class="text-sm text-red-500">{{ error }}</p>

      <div class="flex gap-3">
        <button
          type="submit"
          :disabled="submitting"
          class="px-4 py-2 text-sm font-medium bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:opacity-50 transition-colors"
        >
          {{ submitting ? 'Saving...' : 'Create meeting' }}
        </button>
        <NuxtLink
          to="/meetings"
          class="px-4 py-2 text-sm font-medium text-gray-600 hover:text-gray-900"
        >
          Cancel
        </NuxtLink>
      </div>
    </form>
  </div>
</template>
