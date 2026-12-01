<script setup lang="ts">
const route = useRoute()
const id = route.params.id as string

const { data, refresh } = await useFetch(`/api/meetings/${id}`)

const meeting = computed(() => (data.value as { meeting?: Record<string, unknown> } | null)?.meeting ?? {})
const agendaItems = computed(() => (data.value as { agendaItems?: { id: number; text: string }[] } | null)?.agendaItems ?? [])
const attendees = computed(() => (data.value as { attendees?: { id: number; username: string }[] } | null)?.attendees ?? [])

const tab = ref<'agenda' | 'minutes' | 'attendees' | 'resolution'>('agenda')

const minutes = ref('')
const resolution = ref('')
const attendeeInput = ref('')
const saving = ref(false)
const newAgendaText = ref('')

watch(data, () => {
  minutes.value = (meeting.value.minutes as string) ?? ''
  resolution.value = (meeting.value.resolution as string) ?? ''
  attendeeInput.value = attendees.value.map(a => a.username).join('\n')
}, { immediate: true })

async function saveMinutes() {
  saving.value = true
  await $fetch(`/api/meetings/${id}`, {
    method: 'PATCH',
    body: { minutes: minutes.value },
  })
  saving.value = false
}

async function saveResolution() {
  saving.value = true
  await $fetch(`/api/meetings/${id}`, {
    method: 'PATCH',
    body: { resolution: resolution.value },
  })
  saving.value = false
}

async function saveAttendees() {
  saving.value = true
  const usernames = attendeeInput.value.split('\n').map(s => s.trim()).filter(Boolean)
  await $fetch(`/api/meetings/${id}`, {
    method: 'PATCH',
    body: { attendees: usernames },
  })
  saving.value = false
  await refresh()
}

async function addAgendaItem() {
  const text = newAgendaText.value.trim()
  if (!text) return
  await $fetch(`/api/meetings/${id}/agenda`, {
    method: 'POST',
    body: { text },
  })
  newAgendaText.value = ''
  await refresh()
}

async function conclude() {
  if (!confirm('Mark this meeting as concluded?')) return
  await $fetch(`/api/meetings/${id}`, {
    method: 'PATCH',
    body: { status: 'concluded' },
  })
  await refresh()
}

function formatDate(iso: string) {
  if (!iso) return ''
  return new Date(iso).toLocaleString(undefined, { dateStyle: 'full', timeStyle: 'short' })
}
</script>

<template>
  <div class="max-w-2xl">
    <div class="flex items-center gap-3 mb-2">
      <NuxtLink to="/meetings" class="text-gray-400 hover:text-gray-600">
        <svg class="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2">
          <path stroke-linecap="round" stroke-linejoin="round" d="M15 19l-7-7 7-7" />
        </svg>
      </NuxtLink>
      <h1 class="text-xl font-bold text-gray-900">{{ meeting.title }}</h1>
      <span
        class="inline-block px-2 py-0.5 rounded text-xs font-medium"
        :class="meeting.status === 'concluded' ? 'bg-gray-100 text-gray-500' : 'bg-blue-50 text-blue-700'"
      >
        {{ meeting.status }}
      </span>
    </div>

    <p class="text-sm text-gray-400 mb-6 ml-8">{{ formatDate(meeting.scheduled_at as string) }}</p>

    <!-- Tabs -->
    <div class="flex border-b border-gray-200 mb-6">
      <button
        v-for="t in ['agenda', 'minutes', 'attendees', 'resolution'] as const"
        :key="t"
        class="px-4 py-2 text-sm font-medium capitalize transition-colors"
        :class="tab === t
          ? 'text-blue-700 border-b-2 border-blue-600 -mb-px'
          : 'text-gray-500 hover:text-gray-700'"
        @click="tab = t"
      >
        {{ t }}
      </button>
    </div>

    <!-- Agenda tab -->
    <div v-if="tab === 'agenda'">
      <ol v-if="agendaItems.length" class="space-y-2 mb-4">
        <li
          v-for="(item, i) in agendaItems"
          :key="item.id"
          class="flex gap-3 text-sm text-gray-700"
        >
          <span class="text-gray-400 shrink-0">{{ i + 1 }}.</span>
          {{ item.text }}
        </li>
      </ol>
      <p v-else class="text-sm text-gray-400 mb-4">No agenda items yet.</p>

      <div v-if="meeting.status !== 'concluded'" class="flex gap-2">
        <input
          v-model="newAgendaText"
          type="text"
          placeholder="Add agenda item..."
          class="flex-1 text-sm border-gray-200 rounded"
          @keydown.enter.prevent="addAgendaItem"
        />
        <button
          class="px-3 py-1.5 text-xs font-medium bg-gray-100 text-gray-700 rounded hover:bg-gray-200"
          @click="addAgendaItem"
        >
          Add
        </button>
      </div>
    </div>

    <!-- Minutes tab -->
    <div v-else-if="tab === 'minutes'">
      <MarkdownEditor v-model="minutes" placeholder="Record meeting minutes in Markdown..." />
      <div class="mt-3 flex gap-3">
        <button
          class="px-4 py-2 text-sm font-medium bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:opacity-50"
          :disabled="saving"
          @click="saveMinutes"
        >
          {{ saving ? 'Saving...' : 'Save minutes' }}
        </button>
      </div>
    </div>

    <!-- Attendees tab -->
    <div v-else-if="tab === 'attendees'">
      <label class="block text-sm font-medium text-gray-700 mb-2">Attendees (one per line)</label>
      <textarea
        v-model="attendeeInput"
        rows="8"
        placeholder="@username&#10;@another"
        class="w-full text-sm border-gray-200 rounded-md font-mono"
      />
      <button
        class="mt-3 px-4 py-2 text-sm font-medium bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:opacity-50"
        :disabled="saving"
        @click="saveAttendees"
      >
        {{ saving ? 'Saving...' : 'Save attendees' }}
      </button>
    </div>

    <!-- Resolution tab -->
    <div v-else-if="tab === 'resolution'">
      <MarkdownEditor v-model="resolution" placeholder="Record resolutions and action items..." />
      <div class="mt-3 flex gap-3">
        <button
          class="px-4 py-2 text-sm font-medium bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:opacity-50"
          :disabled="saving"
          @click="saveResolution"
        >
          {{ saving ? 'Saving...' : 'Save resolution' }}
        </button>
        <button
          v-if="meeting.status !== 'concluded'"
          class="px-4 py-2 text-sm font-medium bg-gray-700 text-white rounded-lg hover:bg-gray-900"
          @click="conclude"
        >
          Mark concluded
        </button>
      </div>
    </div>
  </div>
</template>
