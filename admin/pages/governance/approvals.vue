<script setup lang="ts">
interface Account {
  id: string
  username: string
  display_name: string
  created_at: string
  invite_request?: string | null
}

const { data, refresh } = await useFetch('/api/governance/approvals')
const accounts = ref<Account[]>([])

watch(data, (val) => {
  accounts.value = (val as { accounts?: Account[] } | null)?.accounts ?? []
}, { immediate: true })

function onApproved(id: string) {
  accounts.value = accounts.value.filter(a => a.id !== id)
}

function onRejected(id: string) {
  accounts.value = accounts.value.filter(a => a.id !== id)
}
</script>

<template>
  <div>
    <h1 class="text-xl font-bold text-gray-900 mb-6">Pending approvals</h1>

    <div v-if="accounts.length" class="bg-white rounded-lg border border-gray-200 overflow-hidden">
      <table class="w-full">
        <thead class="bg-gray-50 border-b border-gray-200">
          <tr>
            <th class="text-left text-xs font-medium text-gray-500 uppercase px-4 py-3">Account</th>
            <th class="text-left text-xs font-medium text-gray-500 uppercase px-4 py-3">Application</th>
            <th class="text-left text-xs font-medium text-gray-500 uppercase px-4 py-3">Joined</th>
            <th class="px-4 py-3" />
          </tr>
        </thead>
        <tbody class="divide-y divide-gray-100">
          <ApprovalRow
            v-for="account in accounts"
            :key="account.id"
            :account="account"
            @approved="onApproved"
            @rejected="onRejected"
          />
        </tbody>
      </table>
    </div>

    <div v-else class="text-center py-16 text-gray-400">
      <svg class="h-10 w-10 mx-auto mb-3 text-gray-200" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="1.5">
        <path stroke-linecap="round" stroke-linejoin="round" d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
      </svg>
      <p class="text-sm">No pending applications</p>
    </div>
  </div>
</template>
