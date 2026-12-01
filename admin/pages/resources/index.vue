<script setup lang="ts">
const docs = listResources()

function summary(raw: string): string {
  // First non-heading, non-empty paragraph as a short blurb.
  const line = raw
    .split('\n')
    .map(l => l.trim())
    .find(l => l && !l.startsWith('#') && !l.startsWith('---'))
  return line ?? ''
}
</script>

<template>
  <div>
    <h1 class="text-xl font-bold text-gray-900 mb-1">Resources</h1>
    <p class="text-sm text-gray-500 mb-6">
      Tutorials, guides, and governance documents for the moderation team.
    </p>

    <div class="grid grid-cols-1 gap-3 lg:grid-cols-2">
      <NuxtLink
        v-for="doc in docs"
        :key="doc.slug"
        :to="`/resources/${doc.slug}`"
        class="block rounded-lg border border-gray-200 bg-white p-4 hover:border-blue-300 hover:bg-blue-50/40 transition-colors"
      >
        <h2 class="text-sm font-semibold text-gray-900">{{ doc.title }}</h2>
        <p class="text-xs text-gray-500 mt-1 line-clamp-2">{{ summary(doc.raw) }}</p>
      </NuxtLink>
    </div>

    <div v-if="!docs.length" class="text-center py-16 text-gray-400 text-sm">
      No resources available yet.
    </div>
  </div>
</template>
