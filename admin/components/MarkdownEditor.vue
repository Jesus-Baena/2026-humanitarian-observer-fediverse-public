<script setup lang="ts">
import { marked } from 'marked'
import DOMPurify from 'dompurify'

const props = defineProps<{ modelValue: string; placeholder?: string }>()
const emit = defineEmits<{ 'update:modelValue': [value: string] }>()

const tab = ref<'edit' | 'preview'>('edit')
// The text is written by other portal users, so the rendered HTML is always
// sanitised. The preview only exists in the browser (DOMPurify needs a DOM).
const preview = computed(() => {
  if (!import.meta.client) return ''
  return DOMPurify.sanitize(marked.parse(props.modelValue || '') as string)
})
</script>

<template>
  <div class="border border-gray-200 rounded-md overflow-hidden">
    <div class="flex border-b border-gray-200 bg-gray-50">
      <button
        type="button"
        class="px-4 py-2 text-xs font-medium transition-colors"
        :class="tab === 'edit' ? 'text-blue-700 bg-white border-b-2 border-blue-600 -mb-px' : 'text-gray-500 hover:text-gray-700'"
        @click="tab = 'edit'"
      >
        Edit
      </button>
      <button
        type="button"
        class="px-4 py-2 text-xs font-medium transition-colors"
        :class="tab === 'preview' ? 'text-blue-700 bg-white border-b-2 border-blue-600 -mb-px' : 'text-gray-500 hover:text-gray-700'"
        @click="tab = 'preview'"
      >
        Preview
      </button>
    </div>

    <textarea
      v-if="tab === 'edit'"
      :value="modelValue"
      :placeholder="placeholder"
      rows="12"
      class="w-full border-0 text-sm font-mono focus:ring-0 resize-y p-3"
      @input="emit('update:modelValue', ($event.target as HTMLTextAreaElement).value)"
    />

    <div
      v-else
      class="prose prose-sm max-w-none p-4 min-h-[12rem]"
      v-html="preview"
    />
  </div>
</template>
