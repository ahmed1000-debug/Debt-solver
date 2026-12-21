<script setup lang="ts">
import type { EChartsOption } from 'echarts'
import { LineChart } from 'echarts/charts'
import { GridComponent, TooltipComponent } from 'echarts/components'
import { use } from 'echarts/core'
import { CanvasRenderer } from 'echarts/renderers'
import { computed } from 'vue'
import { useI18n } from 'vue-i18n'
import VChart from 'vue-echarts'

import { useFormat } from '@/composables/useFormat'
import { useThemeColors } from '@/composables/useThemeColors'
import type { PayoffResult } from '@/types/api'

use([LineChart, GridComponent, TooltipComponent, CanvasRenderer])

const props = defineProps<{ avalanche: PayoffResult; snowball: PayoffResult }>()
const { t } = useI18n()
const { money, number } = useFormat()
const colors = useThemeColors()

/** Balance per month, padded with zeros once a plan is finished. */
function balances(result: PayoffResult, months: number): number[] {
  const values = result.timeline.map((point) => point.total_balance)
  while (values.length <= months) values.push(0)
  return values
}

const option = computed<EChartsOption>(() => {
  const months = Math.max(props.avalanche.months_to_debt_free, props.snowball.months_to_debt_free, 1)
  const series = (result: PayoffResult, color: string) => ({
    type: 'line' as const,
    smooth: true,
    showSymbol: false,
    data: balances(result, months),
    lineStyle: { width: 2.5, color },
    itemStyle: { color },
    areaStyle: { color, opacity: 0.12 },
  })
  return {
    animationDuration: 400,
    grid: { left: 4, right: 12, top: 10, bottom: 4, containLabel: true },
    tooltip: { trigger: 'axis', valueFormatter: (value) => money(Number(value)) },
    xAxis: {
      type: 'category',
      boundaryGap: false,
      data: Array.from({ length: months + 1 }, (_, i) => i),
      axisLine: { lineStyle: { color: colors.value.line } },
      axisLabel: { color: colors.value.muted },
    },
    yAxis: {
      type: 'value',
      axisLabel: {
        color: colors.value.muted,
        formatter: (v: number) => (v >= 1000 ? `${number(v / 1000)}k` : number(v)),
      },
      splitLine: { lineStyle: { type: 'dashed', color: colors.value.line } },
    },
    series: [series(props.snowball, colors.value.gold), series(props.avalanche, colors.value.navy)],
  }
})
</script>

<template>
  <div class="min-h-[190px] w-full flex-1">
    <VChart :option="option" autoresize class="size-full" role="img" :aria-label="t('dashboard.chartLabel')" />
  </div>
</template>
