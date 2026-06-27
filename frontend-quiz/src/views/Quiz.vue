<script setup lang="ts">
import { computed, ref } from 'vue'
import { useRouter } from 'vue-router'
import { store } from '../store'
import Guorong from '../components/Guorong.vue'
import QuestionText from '../components/QuestionText.vue'
import QuestionImage from '../components/QuestionImage.vue'
import QuestionHtml from '../components/QuestionHtml.vue'
import type { Emotion } from '../guorong'

const router = useRouter()
if (!store.quiz || !store.sessionId) router.replace('/')

const idx = ref(0)
const reaction = ref<Emotion>('peek')
const questions = computed(() => store.quiz?.questions ?? [])
const current = computed(() => questions.value[idx.value])
const total = computed(() => questions.value.length)

const fruits = ['🍓', '🍊', '🍎', '🍑', '🍒', '🍇', '🍉', '🥝']

function selectedKeys(qid: number): string[] {
  return store.answers[qid]?.selected_keys ?? []
}

function onChoice(keys: string[]) {
  const q = current.value
  store.setAnswer({ question_id: q.id, selected_keys: keys })
  // 无压力的可爱反馈
  reaction.value = (['laugh', 'love', 'wink', 'shy'] as Emotion[])[
    Math.floor(Math.random() * 4)
  ]
}

function onHtmlAnswer(data: { payload: Record<string, any>; dimension_scores: Record<string, number> }) {
  const q = current.value
  store.setAnswer({
    question_id: q.id,
    payload: data.payload,
    dimension_scores: data.dimension_scores
  })
  reaction.value = 'laugh'
}

function answeredCurrent(): boolean {
  return !!store.answers[current.value.id]
}

function next() {
  if (idx.value < total.value - 1) {
    idx.value++
    reaction.value = 'peek'
  } else {
    router.push('/generating')
  }
}

function prev() {
  if (idx.value > 0) idx.value--
}
</script>

<template>
  <div class="page" v-if="current">
    <!-- 果绒走过的小路 -->
    <div class="trail">
      <span
        v-for="(f, i) in questions"
        :key="i"
        class="trail-fruit"
        :class="{ done: i <= idx }"
        >{{ fruits[i % fruits.length] }}</span
      >
      <span style="margin-left: 6px; font-weight: 700; color: var(--ink-soft)"
        >{{ idx + 1 }}/{{ total }}</span
      >
    </div>

    <div class="card">
      <QuestionText
        v-if="current.type === 'text_choice'"
        :question="current"
        :selected="selectedKeys(current.id)"
        @select="onChoice"
      />
      <QuestionImage
        v-else-if="current.type === 'image_choice'"
        :question="current"
        :selected="selectedKeys(current.id)"
        @select="onChoice"
      />
      <QuestionHtml
        v-else
        :question="current"
        @answer="onHtmlAnswer"
      />
    </div>

    <div style="display: flex; gap: 12px">
      <button v-if="idx > 0" class="btn btn-ghost" style="flex: 0 0 38%" @click="prev">
        上一题
      </button>
      <button class="btn" :disabled="!answeredCurrent()" @click="next">
        {{ idx === total - 1 ? '完成啦 🎉' : '下一题 ➜' }}
      </button>
    </div>

    <Guorong :emotion="reaction" :size="96" corner />
  </div>
</template>
