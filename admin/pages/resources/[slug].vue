<script setup lang="ts">
import { marked } from 'marked'

const route = useRoute()
const slug = route.params.slug as string
const doc = getResource(slug)

if (!doc) {
  throw createError({ statusCode: 404, statusMessage: 'Resource not found' })
}

// Trusted input: these documents are bundled from the repository's content/
// directory at build time, never from users.
const html = computed(() => marked.parse(doc!.raw) as string)
</script>

<template>
  <div>
    <NuxtLink to="/resources" class="text-xs text-blue-600 hover:underline">← All resources</NuxtLink>
    <article
      class="prose prose-sm max-w-none mt-4"
      v-html="html"
    />
  </div>
</template>
