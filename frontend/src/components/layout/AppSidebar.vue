<script setup lang="ts">
import { IconCalendarEvent, IconEdit, IconLayoutDashboard, IconLayoutSidebar, IconSettings } from '@tabler/icons-vue'
import { computed } from 'vue'
import { useI18n } from 'vue-i18n'
import { useRoute } from 'vue-router'

import logo from '@/assets/logo.webp'
import SidebarChatList from '@/components/layout/SidebarChatList.vue'
import SidebarNavItem from '@/components/layout/SidebarNavItem.vue'
import { useAdvisorStore } from '@/stores/advisor'
import { useAuthStore } from '@/stores/auth'

defineProps<{ collapsed: boolean }>()
defineEmits<{ toggle: [] }>()

const { t } = useI18n()
const route = useRoute()
const advisor = useAdvisorStore()
const auth = useAuthStore()

const onChat = computed(() => route.name === 'chat' || route.name === 'conversation')
const initial = computed(() => auth.user?.name?.charAt(0).toUpperCase() ?? '?')
</script>

<template>
  <aside
    :class="[
      'flex flex-none flex-col border-e border-line bg-side py-3.5',
      collapsed ? 'w-[60px] items-center px-2' : 'w-[200px] px-2.5',
    ]"
  >
    <div :class="['mb-3.5 flex items-center gap-2', collapsed ? 'justify-center' : 'px-2']">
      <button
        type="button"
        class="shrink-0"
        :aria-label="collapsed ? t('nav.expand') : undefined"
        :tabindex="collapsed ? 0 : -1"
        @click="collapsed && $emit('toggle')"
      >
        <img :src="logo" alt="Dahab AI" class="size-8" />
      </button>
      <template v-if="!collapsed">
        <span class="flex-1 text-lg font-extrabold text-ink">Dahab AI</span>
        <button
          type="button"
          class="rounded-md p-1 text-ink2 hover:bg-hover"
          :aria-label="t('nav.collapse')"
          @click="$emit('toggle')"
        >
          <IconLayoutSidebar :size="18" class="rtl:-scale-x-100" />
        </button>
      </template>
    </div>

    <SidebarNavItem
      :to="{ name: 'chat' }"
      :icon="IconEdit"
      :label="t('nav.newChat')"
      :active="onChat"
      :collapsed="collapsed"
      @click="advisor.reset()"
    />
    <SidebarNavItem
      :to="{ name: 'dashboard' }"
      :icon="IconLayoutDashboard"
      :label="t('nav.dashboard')"
      :active="route.name === 'dashboard'"
      :collapsed="collapsed"
    />
    <SidebarNavItem
      :to="{ name: 'calendar' }"
      :icon="IconCalendarEvent"
      :label="t('nav.calendar')"
      :active="route.name === 'calendar'"
      :collapsed="collapsed"
    />

    <SidebarChatList v-if="!collapsed" />
    <div v-else class="flex-1" />

    <div :class="['mt-2 flex items-center gap-2', collapsed ? 'flex-col' : 'px-1.5']">
      <div
        v-if="!collapsed"
        class="flex size-7 items-center justify-center rounded-full bg-[#14213d] text-xs text-[#e8c873]"
        aria-hidden="true"
      >
        {{ initial }}
      </div>
      <span v-if="!collapsed" class="flex-1 truncate text-[13px]">{{ auth.user?.name }}</span>
      <RouterLink
        :to="{ name: 'settings' }"
        :aria-label="t('nav.settings')"
        :class="[
          'flex size-8 items-center justify-center rounded-lg text-ink2 hover:bg-hover',
          route.name === 'settings' && 'bg-active',
        ]"
      >
        <IconSettings :size="18" />
      </RouterLink>
    </div>
  </aside>
</template>
