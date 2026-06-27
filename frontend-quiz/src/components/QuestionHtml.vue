<script setup lang="ts">
// html_animation / html_embed 题型：iframe sandbox 渲染，监听 postMessage 回传结果
import { onMounted, onUnmounted, ref } from 'vue'
import type { QuestionPublic } from '../api'

const props = defineProps<{ question: QuestionPublic }>()
const emit = defineEmits<{
  (e: 'answer', payload: { payload: Record<string, any>; dimension_scores: Record<string, number> }): void
}>()

const frame = ref<HTMLIFrameElement>()
const answered = ref(false)

// 约定协议：iframe 内 postMessage({type:'GR_QUIZ_ANSWER', questionId, payload, dimensionScores})
function onMessage(ev: MessageEvent) {
  const data = ev.data
  if (!data || data.type !== 'GR_QUIZ_ANSWER') return
  answered.value = true
  emit('answer', {
    payload: data.payload || {},
    dimension_scores: data.dimensionScores || data.dimension_scores || {}
  })
}

onMounted(() => window.addEventListener('message', onMessage))
onUnmounted(() => window.removeEventListener('message', onMessage))

// content.html: 内联 HTML；content.url: 外部整套题 URL
const srcdoc = props.question.content.html as string | undefined
const src = props.question.content.url as string | undefined
</script>

<template>
  <div>
    <div class="title">{{ question.title }}</div>
    <iframe
      ref="frame"
      class="iframe-quiz"
      sandbox="allow-scripts"
      :srcdoc="srcdoc"
      :src="!srcdoc ? src : undefined"
    ></iframe>
    <p class="muted" v-if="!answered" style="margin-top: 10px; text-align: center">
      和小游戏玩一玩，玩完就会自动记录哦～ 🎮
    </p>
    <p
      v-else
      style="margin-top: 10px; text-align: center; color: var(--peach-deep); font-weight: 700"
    >
      果绒收到啦！点下一步继续 ✨
    </p>
  </div>
</template>
