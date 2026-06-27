<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { useRoute } from 'vue-router'
import { api } from '../api'
import Guorong from '../components/Guorong.vue'
import RadarChart from '../components/RadarChart.vue'

const route = useRoute()
const loading = ref(true)
const error = ref('')
const data = ref<any>(null)

onMounted(async () => {
  const token = (route.query.token as string) || ''
  if (!token) {
    error.value = '缺少报告参数'
    loading.value = false
    return
  }
  try {
    data.value = await api.report(token)
  } catch (e: any) {
    error.value = e.message
  } finally {
    loading.value = false
  }
})

function verdictEmotion(v: string) {
  if (v?.includes('适合') && !v.includes('暂')) return 'laugh'
  if (v?.includes('暂')) return 'bunny'
  return 'wink'
}
</script>

<template>
  <div class="page">
    <div v-if="loading" class="center-col" style="padding-top: 80px">
      <Guorong emotion="popcorn" :size="120" />
      <div class="spinner" style="margin-top: 20px"></div>
    </div>

    <div v-else-if="error" class="center-col" style="padding-top: 60px">
      <Guorong emotion="cry" :size="120" />
      <div class="title">{{ error }}</div>
    </div>

    <template v-else-if="data?.report">
      <!-- 头部 -->
      <div class="center-col">
        <Guorong emotion="love" :size="110" />
        <div class="title" style="margin-bottom: 4px">
          {{ data.child_nickname || '宝贝' }} 的成长报告
        </div>
        <p class="subtitle">{{ data.quiz_title }}</p>
      </div>

      <!-- 总结 -->
      <div class="cta-card" style="margin-bottom: 16px">
        <p style="font-size: 18px; font-weight: 700; margin: 0; line-height: 1.6">
          {{ data.report.summary }}
        </p>
      </div>

      <!-- 雷达图 -->
      <div class="card" v-if="data.report.radar?.labels?.length">
        <div class="field-label" style="margin-top: 0">能力雷达图 🌟</div>
        <RadarChart :labels="data.report.radar.labels" :values="data.report.radar.values" />
      </div>

      <!-- 各维度 -->
      <div class="card">
        <div class="field-label" style="margin-top: 0">
          <Guorong emotion="focus" :size="36" style="display: inline-block; vertical-align: middle" />
          能力分析
        </div>
        <div v-for="d in data.report.dimensions" :key="d.name" class="dim-bar-wrap">
          <div class="dim-bar-label">
            <span>{{ d.name }}</span><span>{{ d.score }}</span>
          </div>
          <div class="dim-bar">
            <div class="dim-bar-fill" :style="{ width: Math.min(d.score, 100) + '%' }"></div>
          </div>
          <p class="muted" style="margin: 6px 0 0">{{ d.comment }}</p>
        </div>
      </div>

      <!-- 是否适合 Scratch -->
      <div class="card" v-if="data.report.fit_for_scratch">
        <div class="field-label" style="margin-top: 0">
          <Guorong :emotion="verdictEmotion(data.report.fit_for_scratch.verdict)" :size="36"
            style="display: inline-block; vertical-align: middle" />
          关于 Scratch 编程学习
        </div>
        <div class="verdict-chip">{{ data.report.fit_for_scratch.verdict }}</div>
        <p style="line-height: 1.7">{{ data.report.fit_for_scratch.why }}</p>

        <template v-if="data.report.fit_for_scratch.if_fit?.how_to_learn">
          <p style="font-weight: 700; margin-bottom: 4px">怎么开始学？</p>
          <p class="muted" style="margin-top: 0">{{ data.report.fit_for_scratch.if_fit.how_to_learn }}</p>
          <p style="font-weight: 700; margin-bottom: 4px">能带来什么成长？</p>
          <p class="muted" style="margin-top: 0">{{ data.report.fit_for_scratch.if_fit.benefits }}</p>
        </template>
        <template v-if="data.report.fit_for_scratch.if_not_fit?.how_to_improve">
          <p style="font-weight: 700; margin-bottom: 4px">先这样培养更好</p>
          <p class="muted" style="margin-top: 0">{{ data.report.fit_for_scratch.if_not_fit.how_to_improve }}</p>
          <p class="muted" style="margin-top: 0">{{ data.report.fit_for_scratch.if_not_fit.bridge_path }}</p>
        </template>
      </div>

      <!-- 插画/建议清单 -->
      <div class="card" v-for="(ill, i) in data.report.illustrations" :key="i">
        <div class="field-label" style="margin-top: 0">💡 {{ ill.title }}</div>
        <ul style="padding-left: 20px; line-height: 1.9; margin: 0">
          <li v-for="(it, j) in ill.items" :key="j">{{ it }}</li>
        </ul>
      </div>

      <!-- CTA -->
      <div class="cta-card">
        <Guorong emotion="love" :size="90" />
        <p style="font-size: 17px; font-weight: 700; line-height: 1.6; margin: 12px 0">
          {{ data.report.next_step }}
        </p>
        <button class="btn" style="margin-top: 8px">了解果绒 Scratch 课程 ➜</button>
        <p class="muted" style="margin-top: 10px">回复公众号「顾问」，和果绒成长老师聊聊吧～</p>
      </div>
    </template>
  </div>
</template>
