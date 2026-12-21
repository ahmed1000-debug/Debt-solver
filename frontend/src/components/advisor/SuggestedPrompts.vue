<script setup lang="ts">
import { IconCirclePlus, IconPercentage, IconRoute } from '@tabler/icons-vue'
import { useI18n } from 'vue-i18n'

defineEmits<{ pick: [text: string] }>()
const { t } = useI18n()

const prompts = [
  { icon: IconPercentage, key: 'chat.suggestCost' },
  { icon: IconRoute, key: 'chat.suggestFast' },
  { icon: IconCirclePlus, key: 'chat.suggestAdd' },
]
</script>

<template>
  <ul class="flex flex-col gap-0.5">
    <li v-for="prompt in prompts" :key="prompt.key">
      <button
        type="button"
        class="flex w-full items-center gap-3 rounded-lg px-3 py-2.5 text-start hover:bg-hover"
        @click="$emit('pick', t(prompt.key))"
      >
        <component :is="prompt.icon" :size="18" class="text-gold" />
        {{ t(prompt.key) }}
      </button>
    </li>
  </ul>
</template>
