<script setup lang="ts">
import type { Component } from 'vue'
import type { RouteLocationRaw } from 'vue-router'

defineProps<{ to: RouteLocationRaw; icon: Component; label: string; active: boolean; collapsed: boolean }>()
</script>

<template>
  <RouterLink
    :to="to"
    :title="collapsed ? label : undefined"
    :class="[
      'flex items-center gap-2.5 rounded-lg p-2 text-sm text-ink hover:bg-hover',
      collapsed ? 'justify-center' : 'px-2.5',
      active && 'bg-active',
    ]"
  >
    <component :is="icon" :size="18" class="shrink-0 text-ink2" />
    <span v-if="!collapsed">{{ label }}</span>
  </RouterLink>
</template>
