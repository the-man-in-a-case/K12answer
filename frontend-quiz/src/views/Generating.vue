<script setup lang="ts">
import { onMounted, onUnmounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { api } from '../api'
import { store } from '../store'
import Guorong from '../components/Guorong.vue'

const router = useRouter()
if (!store.sessionId) router.replace('/')

const tips = [
  '果绒正在认真帮你分析…… 🧐',
  '果绒在偷偷数宝贝有多少闪光点 ✨',
  '果绒翻开了厚厚的成长小册子 📖',
  '马上就好啦，果绒先吃口爆米花 🍿',
  '宝贝真的好特别，果绒都看入迷了 🥰'
]
const tip = ref(tips[0])
let tipTimer: number
let pollTimer: number

onMounted(async () => {
  let i = 0
  tipTimer = window.setInterval(() => {
    i = (i + 1) % tips.length
    tip.value = tips[i]
  }, 2200)

  try {
    await api.submit(store.sessionId, store.answerList())
  } catch (e) {
    // 即便提交报错也继续轮询（可能已提交过）
  }
  poll()
})

function poll() {
  pollTimer = window.setInterval(async () => {
    try {
      const s = await api.status(store.sessionId)
      if (s.status === 'report_ready' || s.status === 'claimed') {
        clearInterval(pollTimer)
        router.push('/guide')
      }
    } catch {}
  }, 1500)
}

onUnmounted(() => {
  clearInterval(tipTimer)
  clearInterval(pollTimer)
})
</script>

<template>
  <div class="page center-col" style="padding-top: 80px">
    <Guorong emotion="focus" :size="150" />
    <div class="title" style="margin-top: 20px">果绒正在认真帮你分析…</div>
    <div class="spinner" style="margin-top: 20px"></div>
    <div class="loading-text">{{ tip }}</div>
  </div>
</template>
