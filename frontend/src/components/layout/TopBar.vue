<script setup lang="ts">
import { IconMoon, IconSun } from '@tabler/icons-vue'
import { useI18n } from 'vue-i18n'

import { useUiStore } from '@/stores/ui'
import type { Locale } from '@/types/api'

const { t } = useI18n()
const ui = useUiStore()

const languages: { code: Locale; label: string }[] = [
  { code: 'en', label: 'EN' },
  { code: 'ar', label: 'ع' },
]
</script>

<template>
  <div class="flex items-center gap-1.5 text-xs">
    <button
      v-for="language in languages"
      :key="language.code"
      type="button"
      :aria-pressed="ui.locale === language.code"
      :class="[
        'rounded-full px-2.5 py-1',
        ui.locale === language.code ? 'bg-active text-ink' : 'text-ink2 hover:bg-hover',
      ]"
      @click="ui.locale = language.code"
    >
      {{ language.label }}
    </button>
    <button
      type="button"
      class="flex size-7 items-center justify-center rounded-full text-ink2 hover:bg-hover"
      :aria-label="t('theme.toggle')"
      @click="ui.toggleTheme()"
    >
      <IconMoon v-if="ui.theme === 'light'" :size="17" />
      <IconSun v-else :size="17" />
    </button>
  </div>
</template>
