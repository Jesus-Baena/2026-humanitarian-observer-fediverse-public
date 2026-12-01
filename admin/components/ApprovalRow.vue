<script setup lang="ts">
interface Account {
  id: string
  username: string
  display_name: string
  created_at: string
  invite_request?: string | null
}

const props = defineProps<{ account: Account }>()
const emit = defineEmits<{ approved: [id: string]; rejected: [id: string] }>()

const loading = ref<'approve' | 'reject' | null>(null)

async function act(action: 'approve' | 'reject') {
  loading.value = action
  try {
    await $fetch(`/api/governance/approvals/${props.account.id}`, {
      method: 'POST',
      body: { action },
    })
    emit(action === 'approve' ? 'approved' : 'rejected', props.account.id)
  } finally {
    loading.value = null
  }
}

function formatDate(iso: string) {
  return new Date(iso).toLocaleDateString(undefined, { dateStyle: 'medium' })
}
</script>

<template>
  <tr class="hover:bg-gray-50">
    <td class="py-3 px-4">
      <div class="font-medium text-sm text-gray-900">@{{ account.username }}</div>
      <div v-if="account.display_name" class="text-xs text-gray-400">{{ account.display_name }}</div>
    </td>
    <td class="py-3 px-4 text-xs text-gray-500 max-w-xs">
      <span v-if="account.invite_request" class="italic">{{ account.invite_request }}</span>
      <span v-else class="text-gray-300">—</span>
    </td>
    <td class="py-3 px-4 text-xs text-gray-400">{{ formatDate(account.created_at) }}</td>
    <td class="py-3 px-4">
      <div class="flex gap-2">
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
    </td>
  </tr>
</template>
