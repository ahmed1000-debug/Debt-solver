<script setup lang="ts">
defineProps<{ label: string; value: string; sub?: string }>()
</script>

<template>
  <section class="rounded-2xl border border-line bg-card px-3.5 py-3">
    <p class="text-xs text-ink2">{{ label }}</p>
    <p class="text-[21px] font-bold leading-tight text-ink">{{ value }}</p>
    <p v-if="sub" class="text-xs text-ink2">{{ sub }}</p>
  </section>
</template>
