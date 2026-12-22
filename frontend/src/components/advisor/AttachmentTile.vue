<script setup lang="ts">
import { IconLoader2, IconX } from '@tabler/icons-vue'
import { useI18n } from 'vue-i18n'

import type { PendingFile } from '@/composables/useAttachments'

defineProps<{ file: PendingFile }>()
defineEmits<{ remove: [] }>()
const { t } = useI18n()
</script>

<template>
  <li
    class="group relative flex h-[104px] w-[112px] flex-none flex-col justify-between overflow-hidden rounded-2xl bg-hover p-3 text-start"
    :style="file.preview ? { backgroundImage: `url(${file.preview})`, backgroundSize: 'cover', backgroundPosition: 'center' } : undefined"
  >
    <span :class="['w-fit rounded-md px-1.5 py-0.5 text-[11px] font-bold', file.preview ? 'bg-black/55 text-white' : 'text-ink2']">
      {{ file.label }}
    </span>
    <span :class="['line-clamp-2 break-all text-[12px] leading-snug', file.preview ? 'rounded-md bg-black/55 px-1.5 py-0.5 text-white' : 'text-ink']" dir="auto">
      {{ file.name }}
    </span>
    <span v-if="file.status === 'uploading'" class="absolute inset-0 flex items-center justify-center bg-card/60">
      <IconLoader2 :size="22" class="animate-spin text-ink2" :aria-label="t('common.loading')" />
    </span>
    <button
      type="button"
      class="absolute end-1.5 top-1.5 flex size-5 items-center justify-center rounded-full bg-black/60 text-white opacity-0 transition-opacity focus-visible:opacity-100 group-hover:opacity-100"
      :aria-label="t('chat.removeFile', { name: file.name })"
      @click="$emit('remove')"
    >
      <IconX :size="12" />
    </button>
  </li>
</template>
