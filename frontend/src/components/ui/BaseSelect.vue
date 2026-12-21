<script setup lang="ts">
import { useId } from 'vue'

defineProps<{
  modelValue: string
  label: string
  options: { value: string; label: string }[]
}>()
defineEmits<{ 'update:modelValue': [value: string] }>()

const id = useId()
</script>

<template>
  <div>
    <label :for="id" class="mb-1 block text-xs text-ink2">{{ label }}</label>
    <select
      :id="id"
      :value="modelValue"
      class="h-10 w-full rounded-lg border border-line bg-page px-2 text-sm text-ink outline-none focus:border-gold"
      @change="$emit('update:modelValue', ($event.target as HTMLSelectElement).value)"
    >
      <option v-for="option in options" :key="option.value" :value="option.value">
        {{ option.label }}
      </option>
    </select>
  </div>
</template>
