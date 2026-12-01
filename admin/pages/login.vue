<script setup lang="ts">
definePageMeta({ layout: false })

const config = useRuntimeConfig()
</script>

<template>
  <div class="min-h-screen bg-gray-50 flex items-center justify-center">
    <div class="bg-white rounded-xl border border-gray-200 shadow-sm p-8 w-full max-w-sm text-center">
      <h1 class="text-xl font-bold text-gray-900 mb-1">humanitarian.observer</h1>
      <p class="text-sm text-gray-500 mb-8">Admin Governance Dashboard</p>

      <a
        href="/api/auth/login"
        class="inline-flex items-center justify-center w-full px-4 py-2.5 bg-blue-600 text-white text-sm font-medium rounded-lg hover:bg-blue-700 transition-colors"
      >
        Log in with your Mastodon account
      </a>

      <p class="mt-4 text-xs text-gray-400">
        Requires a Moderator, Admin, or Owner role on<br>
        {{ config.public.mastodonBaseUrl }}
      </p>
    </div>
  </div>
</template>
