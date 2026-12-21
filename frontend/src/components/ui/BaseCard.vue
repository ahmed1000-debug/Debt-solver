<script setup lang="ts">
defineProps<{ title?: string }>()
</script>

<template>
  <section class="flex min-w-0 flex-col rounded-2xl border border-line bg-card px-3.5 py-3">
    <header v-if="title || $slots.action" class="mb-2 flex items-center justify-between gap-2">
      <h3 class="text-sm font-bold text-ink">{{ title }}</h3>
      <slot name="action" />
    </header>
    <slot />
  </section>
</template>
