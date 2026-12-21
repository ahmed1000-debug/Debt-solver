<script setup lang="ts">
import { useI18n } from 'vue-i18n'

import logo from '@/assets/logo.webp'
import TopBar from '@/components/layout/TopBar.vue'

const { t } = useI18n()
</script>

<template>
  <div class="gold-glow flex min-h-dvh flex-col bg-page">
    <div class="flex justify-end px-5 py-3"><TopBar /></div>
    <div class="flex flex-1 items-center justify-center px-4 pb-10">
      <div class="w-full max-w-sm">
        <div class="mb-6 flex flex-col items-center gap-2 text-center">
          <img :src="logo" alt="" class="size-16" />
          <h1 class="text-2xl font-bold text-ink">Dahab AI</h1>
          <p class="text-sm text-ink2">{{ t('auth.tagline') }}</p>
        </div>
        <div class="rounded-2xl border border-line bg-card p-5"><slot /></div>
      </div>
    </div>
  </div>
</template>
