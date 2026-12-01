<script setup lang="ts">
definePageMeta({ layout: false })

const form = reactive({
  name: '',
  contactEmail: '',
  mastodonHandle: '',
  motivation: '',
  experience: '',
  website: '', // honeypot — hidden from people, filled by bots
})

const submitting = ref(false)
const submitted = ref(false)
const error = ref('')

async function submit() {
  error.value = ''
  submitting.value = true
  try {
    await $fetch('/api/applications', { method: 'POST', body: form })
    submitted.value = true
  } catch (e) {
    error.value = (e as { data?: { message?: string } })?.data?.message
      || 'Something went wrong. Please try again.'
  } finally {
    submitting.value = false
  }
}
</script>

<template>
  <div class="min-h-screen bg-gray-50 flex items-center justify-center px-4 py-12">
    <div class="bg-white rounded-xl border border-gray-200 shadow-sm p-8 w-full max-w-lg">
      <template v-if="!submitted">
        <h1 class="text-xl font-bold text-gray-900 mb-1">Apply for moderator role</h1>
        <p class="text-sm text-gray-500 mb-6">
          Tell us a little about yourself. The team will review your application
          and follow up by email.
        </p>

        <form class="space-y-4" @submit.prevent="submit">
          <div>
            <label class="block text-sm font-medium text-gray-700 mb-1">Name <span class="text-red-500">*</span></label>
            <input
              v-model="form.name"
              type="text"
              required
              class="block w-full rounded-md border-gray-300 text-sm focus:border-blue-500 focus:ring-blue-500"
            >
          </div>

          <div>
            <label class="block text-sm font-medium text-gray-700 mb-1">Contact email <span class="text-red-500">*</span></label>
            <input
              v-model="form.contactEmail"
              type="email"
              required
              class="block w-full rounded-md border-gray-300 text-sm focus:border-blue-500 focus:ring-blue-500"
            >
          </div>

          <div>
            <label class="block text-sm font-medium text-gray-700 mb-1">Mastodon handle</label>
            <input
              v-model="form.mastodonHandle"
              type="text"
              placeholder="@you@humanitarian.observer"
              class="block w-full rounded-md border-gray-300 text-sm focus:border-blue-500 focus:ring-blue-500"
            >
          </div>

          <div>
            <label class="block text-sm font-medium text-gray-700 mb-1">Why do you want to moderate? <span class="text-red-500">*</span></label>
            <textarea
              v-model="form.motivation"
              rows="4"
              required
              class="block w-full rounded-md border-gray-300 text-sm focus:border-blue-500 focus:ring-blue-500"
            />
          </div>

          <div>
            <label class="block text-sm font-medium text-gray-700 mb-1">Relevant experience</label>
            <textarea
              v-model="form.experience"
              rows="3"
              class="block w-full rounded-md border-gray-300 text-sm focus:border-blue-500 focus:ring-blue-500"
            />
          </div>

          <!-- Honeypot: kept out of sight and out of the tab order. -->
          <div class="absolute -left-[9999px]" aria-hidden="true">
            <label>Website <input v-model="form.website" type="text" tabindex="-1" autocomplete="off"></label>
          </div>

          <p v-if="error" class="text-sm text-red-600">{{ error }}</p>

          <div class="flex items-center justify-between pt-2">
            <NuxtLink to="/" class="text-sm text-gray-500 hover:text-gray-700">Back to home</NuxtLink>
            <button
              type="submit"
              :disabled="submitting"
              class="inline-flex items-center justify-center px-4 py-2.5 bg-blue-600 text-white text-sm font-medium rounded-lg hover:bg-blue-700 transition-colors disabled:opacity-50"
            >
              {{ submitting ? 'Submitting…' : 'Submit application' }}
            </button>
          </div>
        </form>
      </template>

      <div v-else class="text-center py-6">
        <div class="mx-auto mb-4 flex h-12 w-12 items-center justify-center rounded-full bg-green-100">
          <svg class="h-6 w-6 text-green-600" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2">
            <path stroke-linecap="round" stroke-linejoin="round" d="M5 13l4 4L19 7" />
          </svg>
        </div>
        <h2 class="text-lg font-semibold text-gray-900 mb-1">Application received</h2>
        <p class="text-sm text-gray-500 mb-6">
          Thanks for applying. The moderation team will review your application
          and get in touch by email.
        </p>
        <NuxtLink to="/" class="text-sm text-blue-600 hover:underline">Back to home</NuxtLink>
      </div>
    </div>
  </div>
</template>
