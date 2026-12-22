<script setup lang="ts">
import { IconCheck } from '@tabler/icons-vue'
import { computed } from 'vue'
import { useI18n } from 'vue-i18n'

import DuckMascot from '@/components/advisor/DuckMascot.vue'

const props = defineProps<{ name: string; plain?: boolean }>()
const { t, te } = useI18n()

const label = computed(() => (te(`tools.${props.name}`) ? t(`tools.${props.name}`) : t('tools.default')))
</script>

<template>
  <li class="flex items-center gap-2 text-[13px] text-ink2">
    <IconCheck v-if="plain" :size="14" class="shrink-0 text-ok-fg" aria-hidden="true" />
    <DuckMascot v-else done />
    {{ label }}
  </li>
</template>
