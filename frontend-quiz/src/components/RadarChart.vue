<script setup lang="ts">
import { onMounted, ref, watch } from 'vue'
import * as echarts from 'echarts/core'
import { RadarChart } from 'echarts/charts'
import { TooltipComponent } from 'echarts/components'
import { CanvasRenderer } from 'echarts/renderers'

echarts.use([RadarChart, TooltipComponent, CanvasRenderer])

const props = defineProps<{ labels: string[]; values: number[] }>()
const el = ref<HTMLDivElement>()
let chart: echarts.ECharts | null = null

function render() {
  if (!el.value) return
  if (!chart) chart = echarts.init(el.value)
  const max = Math.max(100, ...props.values)
  chart.setOption({
    tooltip: {},
    radar: {
      indicator: props.labels.map((name) => ({ name, max })),
      radius: '65%',
      splitArea: { areaStyle: { color: ['#fff8ef', '#ffeede'] } },
      axisName: { color: '#5a4a42', fontWeight: 700, fontSize: 13 },
      splitLine: { lineStyle: { color: '#ffd9b3' } },
      axisLine: { lineStyle: { color: '#ffd9b3' } }
    },
    series: [
      {
        type: 'radar',
        data: [
          {
            value: props.values,
            areaStyle: { color: 'rgba(255,140,66,0.35)' },
            lineStyle: { color: '#ff8c42', width: 3 },
            itemStyle: { color: '#ff8c42' }
          }
        ]
      }
    ]
  })
}

onMounted(render)
watch(() => [props.labels, props.values], render, { deep: true })
</script>

<template>
  <div ref="el" style="width: 100%; height: 300px"></div>
</template>
