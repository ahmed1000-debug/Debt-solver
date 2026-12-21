<script setup lang="ts">
import { useToast } from '@/composables/useToast'

const { toasts } = useToast()
</script>

<template>
  <div
    class="pointer-events-none fixed inset-x-0 bottom-4 z-[60] flex flex-col items-center gap-2"
    role="status"
    aria-live="polite"
  >
    <div
      v-for="toast in toasts"
      :key="toast.id"
      :class="[
        'rounded-full px-4 py-2 text-[13px] shadow-lg',
        toast.kind === 'error' ? 'bg-bad-fg text-white' : 'bg-[#14213d] text-[#f3e3b0]',
      ]"
    >
      {{ toast.message }}
    </div>
  </div>
</template>
