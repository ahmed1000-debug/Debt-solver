<script setup lang="ts">
import { computed } from 'vue'

const props = withDefaults(defineProps<{ tone?: 'ok' | 'bad' | 'gold' | 'neutral' }>(), {
  tone: 'neutral',
})

const classes = computed(
  () =>
    ({
      ok: 'bg-ok-bg text-ok-fg',
      bad: 'bg-bad-bg text-bad-fg',
      gold: 'bg-gold-soft text-gold-ink',
      neutral: 'bg-active text-ink',
    })[props.tone],
)
</script>

<template>
  <span :class="['inline-block rounded-full px-2.5 py-0.5 text-xs', classes]"><slot /></span>
</template>
