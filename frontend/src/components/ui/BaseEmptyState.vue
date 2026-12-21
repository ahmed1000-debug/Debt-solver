<script setup lang="ts">
defineProps<{ title: string; body?: string }>()
</script>

<template>
  <div class="flex flex-col items-center gap-2 px-4 py-10 text-center">
    <div v-if="$slots.icon" class="text-gold" aria-hidden="true"><slot name="icon" /></div>
    <h3 class="text-base font-bold text-ink">{{ title }}</h3>
    <p v-if="body" class="max-w-sm text-sm text-ink2">{{ body }}</p>
    <div class="mt-2"><slot /></div>
  </div>
</template>
