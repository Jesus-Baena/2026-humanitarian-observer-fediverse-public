<script setup lang="ts">
definePageMeta({ layout: false })
</script>

<template>
  <div class="min-h-screen bg-gray-50 flex items-center justify-center px-4">
    <div class="bg-white rounded-xl border border-gray-200 shadow-sm p-8 w-full max-w-md text-center">
      <h1 class="text-2xl font-bold text-gray-900 mb-1">humanitarian.observer</h1>
      <p class="text-sm text-gray-500 mb-8">Community moderation &amp; governance</p>

      <p class="text-sm text-gray-600 mb-8 leading-relaxed">
        Help keep our Mastodon instance safe and welcoming. Apply to join the
        moderation team, or sign in to the portal if you're already approved.
      </p>

      <div class="space-y-3">
        <NuxtLink
          to="/apply"
          class="inline-flex items-center justify-center w-full px-4 py-2.5 bg-blue-600 text-white text-sm font-medium rounded-lg hover:bg-blue-700 transition-colors"
        >
          Apply for moderator role
        </NuxtLink>

        <NuxtLink
          to="/portal"
          class="inline-flex items-center justify-center w-full px-4 py-2.5 bg-white text-gray-800 text-sm font-medium rounded-lg border border-gray-300 hover:bg-gray-50 transition-colors"
        >
          Enter the moderation portal
        </NuxtLink>
      </div>

      <p class="mt-8 text-xs text-gray-400">
        The moderation portal requires a Moderator, Admin, or Owner role.
      </p>
    </div>
  </div>
</template>
