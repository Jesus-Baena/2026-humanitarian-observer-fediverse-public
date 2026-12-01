<script setup lang="ts">
const props = defineProps<{ modelValue: string[] }>()
const emit = defineEmits<{ 'update:modelValue': [items: string[]] }>()

const newItem = ref('')

function addItem() {
  const text = newItem.value.trim()
  if (!text) return
  emit('update:modelValue', [...props.modelValue, text])
  newItem.value = ''
}

function removeItem(index: number) {
  emit('update:modelValue', props.modelValue.filter((_, i) => i !== index))
}

function updateItem(index: number, value: string) {
  const updated = [...props.modelValue]
  updated[index] = value
  emit('update:modelValue', updated)
}
</script>

<template>
  <div class="space-y-2">
    <div
      v-for="(item, index) in modelValue"
      :key="index"
      class="flex items-center gap-2"
    >
      <span class="text-xs text-gray-400 w-5 shrink-0 text-right">{{ index + 1 }}.</span>
      <input
        :value="item"
        type="text"
        class="flex-1 text-sm border-gray-200 rounded"
        @input="updateItem(index, ($event.target as HTMLInputElement).value)"
      />
      <button
        type="button"
        class="text-gray-300 hover:text-red-400 transition-colors"
        @click="removeItem(index)"
      >
        <svg class="h-4 w-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2">
          <path stroke-linecap="round" stroke-linejoin="round" d="M6 18L18 6M6 6l12 12" />
        </svg>
      </button>
    </div>

    <div class="flex gap-2 mt-2">
      <input
        v-model="newItem"
        type="text"
        placeholder="Add agenda item..."
        class="flex-1 text-sm border-gray-200 rounded placeholder-gray-300"
        @keydown.enter.prevent="addItem"
      />
      <button
        type="button"
        class="px-3 py-1.5 text-xs font-medium bg-gray-100 text-gray-700 rounded hover:bg-gray-200 transition-colors"
        @click="addItem"
      >
        Add
      </button>
    </div>
  </div>
</template>
