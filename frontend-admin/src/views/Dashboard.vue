<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { api } from '../api'

const stats = ref<any>(null)

onMounted(async () => {
  stats.value = await api.dashboard()
})

function pct(part: number, total: number) {
  if (!total) return '0%'
  return Math.round((part / total) * 100) + '%'
}
</script>

<template>
  <div v-if="stats">
    <h2>数据看板</h2>
    <el-row :gutter="16">
      <el-col :span="6"><el-card><div class="stat">{{ stats.total_sessions }}</div><div class="lbl">总答题数</div></el-card></el-col>
      <el-col :span="6"><el-card><div class="stat">{{ stats.completed_reports }}</div><div class="lbl">报告生成</div></el-card></el-col>
      <el-col :span="6"><el-card><div class="stat">{{ stats.claimed }}</div><div class="lbl">公众号领取</div></el-card></el-col>
      <el-col :span="6"><el-card><div class="stat">{{ pct(stats.claimed, stats.total_sessions) }}</div><div class="lbl">领取转化率</div></el-card></el-col>
    </el-row>

    <el-card style="margin-top: 16px">
      <h3 style="margin-top: 0">转化漏斗</h3>
      <div class="funnel-row">
        <span>答完测验</span>
        <el-progress :percentage="100" :stroke-width="20" color="#ff8c42" />
        <span>{{ stats.funnel.started }}</span>
      </div>
      <div class="funnel-row">
        <span>报告就绪</span>
        <el-progress :percentage="stats.funnel.started ? Math.round(stats.funnel.report_ready/stats.funnel.started*100) : 0" :stroke-width="20" color="#ffb27a" />
        <span>{{ stats.funnel.report_ready }}</span>
      </div>
      <div class="funnel-row">
        <span>扫码领取</span>
        <el-progress :percentage="stats.funnel.started ? Math.round(stats.funnel.claimed/stats.funnel.started*100) : 0" :stroke-width="20" color="#ffd9b3" />
        <span>{{ stats.funnel.claimed }}</span>
      </div>
    </el-card>

    <el-card style="margin-top: 16px">
      <h3 style="margin-top: 0">套卷热度</h3>
      <el-table :data="stats.quiz_popularity">
        <el-table-column prop="title" label="套卷" />
        <el-table-column prop="count" label="答题数" width="120" />
      </el-table>
    </el-card>
  </div>
</template>

<style scoped>
.stat { font-size: 32px; font-weight: 800; color: #ff8c42; }
.lbl { color: #999; margin-top: 4px; }
.funnel-row { display: grid; grid-template-columns: 80px 1fr 60px; align-items: center; gap: 12px; margin: 10px 0; }
</style>
