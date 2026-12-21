<script setup lang="ts">
import { useId } from 'vue'

withDefaults(
  defineProps<{
    modelValue: string | number
    label: string
    type?: string
    error?: string
    hint?: string
    placeholder?: string
    autocomplete?: string
    min?: string | number
    step?: string | number
    list?: string
  }>(),
  { type: 'text' },
)
defineEmits<{ 'update:modelValue': [value: string] }>()

const id = useId()
</script>

<template>
  <div>
    <label :for="id" class="mb-1 block text-xs text-ink2">{{ label }}</label>
    <input
      :id="id"
      :value="modelValue"
      :type="type"
      :placeholder="placeholder"
      :autocomplete="autocomplete"
      :min="min"
      :step="step"
      :list="list"
      :aria-invalid="!!error"
      :aria-describedby="error ? `${id}-error` : undefined"
      class="h-10 w-full rounded-lg border border-line bg-page px-3 text-sm text-ink outline-none focus:border-gold"
      @input="$emit('update:modelValue', ($event.target as HTMLInputElement).value)"
    />
    <p v-if="hint && !error" class="mt-1 text-xs text-muted">{{ hint }}</p>
    <p v-if="error" :id="`${id}-error`" class="mt-1 text-xs text-bad-fg" role="alert">{{ error }}</p>
  </div>
</template>
