<script setup lang="ts">
import { useI18n } from 'vue-i18n'

import duck from '@/assets/duck-hero.webp'
import logo from '@/assets/logo.webp'
import TopBar from '@/components/layout/TopBar.vue'

const { t } = useI18n()
</script>

<template>
  <div class="flex min-h-dvh bg-page text-ink">
    <!-- Brand panel: always navy and gold, whatever the theme. -->
    <aside class="relative hidden w-[44%] max-w-[640px] flex-none items-end justify-center overflow-hidden bg-[#14213d] lg:flex" aria-hidden="true">
      <div class="absolute inset-0 bg-[radial-gradient(circle_at_50%_38%,rgb(212_174_90/0.38),transparent_58%)]" />
      <div class="absolute inset-x-0 top-0 flex flex-col gap-3 p-10 text-start">
        <h2 class="max-w-[16ch] text-[34px] font-extrabold leading-tight text-[#f3e3b3]">{{ t('auth.heroTitle') }}</h2>
        <p class="max-w-[34ch] text-[15px] leading-relaxed text-[#c9d1e6]">{{ t('auth.heroBody') }}</p>
      </div>
      <img :src="duck" alt="" class="relative z-10 mt-40 max-h-[78vh] w-auto object-contain drop-shadow-[0_18px_30px_rgba(0,0,0,0.35)]" />
    </aside>

    <main class="gold-glow flex min-w-0 flex-1 flex-col">
      <div class="flex justify-end px-5 py-3"><TopBar /></div>
      <div class="flex flex-1 items-center justify-center px-4 pb-10">
        <div class="w-full max-w-sm">
          <div class="mb-7 flex flex-col items-center gap-2 text-center">
            <img :src="logo" alt="" class="size-14" />
            <h1 class="text-2xl font-extrabold text-ink">Dahab AI</h1>
            <p class="max-w-[30ch] text-sm text-ink2">{{ t('auth.tagline') }}</p>
          </div>
          <div class="rounded-3xl border border-line bg-card p-6 shadow-sm"><slot /></div>
        </div>
      </div>
    </main>
  </div>
</template>
