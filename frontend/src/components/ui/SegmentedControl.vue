<script setup lang="ts" generic="T extends string">
defineProps<{ modelValue: T; options: { value: T; label: string }[]; label: string }>()
defineEmits<{ 'update:modelValue': [value: T] }>()
</script>

<template>
  <div class="inline-flex rounded-lg bg-hover p-0.5" role="radiogroup" :aria-label="label">
    <button
      v-for="option in options"
      :key="option.value"
      type="button"
      role="radio"
      :aria-checked="modelValue === option.value"
      :class="[
        'rounded-md px-3.5 py-1.5 text-[13px]',
        modelValue === option.value ? 'bg-card text-ink' : 'text-ink2 hover:text-ink',
      ]"
      @click="$emit('update:modelValue', option.value)"
    >
      {{ option.label }}
    </button>
  </div>
</template>
