<script setup lang="ts">
import { IconSearch } from '@tabler/icons-vue'
import { computed } from 'vue'
import { useI18n } from 'vue-i18n'

const props = defineProps<{ name: string }>()
const { t, te } = useI18n()

const label = computed(() => (te(`tools.${props.name}`) ? t(`tools.${props.name}`) : t('tools.default')))
</script>

<template>
  <span class="inline-flex items-center gap-1.5 rounded-full bg-hover px-2.5 py-0.5 text-xs text-ink2">
    <IconSearch :size="13" aria-hidden="true" />
    {{ label }}
  </span>
</template>
