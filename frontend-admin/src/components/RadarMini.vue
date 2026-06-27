<script setup lang="ts">
import { onMounted, ref, watch } from 'vue'
import * as echarts from 'echarts/core'
import { RadarChart } from 'echarts/charts'
import { TooltipComponent } from 'echarts/components'
import { CanvasRenderer } from 'echarts/renderers'

echarts.use([RadarChart, TooltipComponent, CanvasRenderer])

const props = defineProps<{ labels: string[]; values: any[] }>()
const el = ref<HTMLDivElement>()
let chart: echarts.ECharts | null = null

function render() {
  if (!el.value) return
  if (!chart) chart = echarts.init(el.value)
  const vals = props.values.map((v) => Number(v))
  const max = Math.max(100, ...vals)
  chart.setOption({
    radar: { indicator: props.labels.map((name) => ({ name, max })), radius: '60%' },
    series: [{ type: 'radar', data: [{ value: vals, areaStyle: { color: 'rgba(255,140,66,0.3)' }, lineStyle: { color: '#ff8c42' } }] }]
  })
}
onMounted(render)
watch(() => [props.labels, props.values], render, { deep: true })
</script>

<template>
  <div ref="el" style="width: 100%; height: 260px"></div>
</template>
