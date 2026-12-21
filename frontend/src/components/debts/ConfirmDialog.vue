<script setup lang="ts">
import { useI18n } from 'vue-i18n'

import BaseButton from '@/components/ui/BaseButton.vue'
import BaseModal from '@/components/ui/BaseModal.vue'

defineProps<{ open: boolean; title: string; body: string; confirmLabel: string; loading?: boolean }>()
defineEmits<{ confirm: []; close: [] }>()
const { t } = useI18n()
</script>

<template>
  <BaseModal :open="open" :title="title" @close="$emit('close')">
    <p class="text-sm text-ink2">{{ body }}</p>
    <div class="mt-4 flex justify-end gap-2">
      <BaseButton @click="$emit('close')">{{ t('common.cancel') }}</BaseButton>
      <BaseButton variant="danger" :loading="loading" @click="$emit('confirm')">{{ confirmLabel }}</BaseButton>
    </div>
  </BaseModal>
</template>
