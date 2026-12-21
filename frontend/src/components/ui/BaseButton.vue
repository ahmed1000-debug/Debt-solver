<script setup lang="ts">
import { computed } from 'vue'

const props = withDefaults(
  defineProps<{
    variant?: 'primary' | 'ghost' | 'danger'
    type?: 'button' | 'submit'
    loading?: boolean
    block?: boolean
  }>(),
  { variant: 'ghost', type: 'button', loading: false, block: false },
)

const classes = computed(() => [
  'inline-flex items-center justify-center gap-1.5 rounded-full px-4 py-2 text-[13px] font-bold transition-[filter,background-color] hover:brightness-95 disabled:cursor-not-allowed disabled:opacity-60',
  props.block && 'w-full',
  {
    primary: 'bg-gold text-[#14213d]',
    ghost: 'bg-active text-ink hover:bg-line',
    danger: 'bg-bad-bg text-bad-fg',
  }[props.variant],
])
</script>

<template>
  <button :type="type" :class="classes" :disabled="loading" :aria-busy="loading">
    <span
      v-if="loading"
      class="size-3.5 animate-spin rounded-full border-2 border-current border-t-transparent"
      aria-hidden="true"
    />
    <slot />
  </button>
</template>
