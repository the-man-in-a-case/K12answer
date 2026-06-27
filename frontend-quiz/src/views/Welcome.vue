<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { api, type QuizPublic } from '../api'
import { store } from '../store'
import Guorong from '../components/Guorong.vue'

const router = useRouter()
const quizzes = ref<QuizPublic[]>([])
const loading = ref(true)
const error = ref('')
const selectedQuiz = ref<number | null>(null)

const ages = [3, 4, 5, 6, 7, 8, 9, 10, 11, 12]

onMounted(async () => {
  try {
    quizzes.value = await api.listPublished()
    if (quizzes.value.length) selectedQuiz.value = quizzes.value[0].id
  } catch (e: any) {
    error.value = e.message
  } finally {
    loading.value = false
  }
})

function canStart() {
  return selectedQuiz.value != null && store.child.nickname.trim() && store.child.gender
}

async function start() {
  if (!canStart()) return
  store.quiz = await api.getQuiz(selectedQuiz.value!)
  const { session_id } = await api.start({
    quiz_set_id: selectedQuiz.value!,
    child_nickname: store.child.nickname.trim(),
    child_age: store.child.age,
    gender: store.child.gender
  })
  store.sessionId = session_id
  router.push('/quiz')
}
</script>

<template>
  <div class="page">
    <div class="center-col">
      <Guorong emotion="love" :size="130" />
      <div class="title">和果绒一起<br />做个有趣的小测验吧！</div>
      <p class="subtitle">告诉果绒一点点小秘密，开始我们的冒险～</p>
    </div>

    <div v-if="loading" class="center-col"><div class="spinner"></div></div>
    <div v-else-if="error" class="card">出错啦：{{ error }}</div>

    <template v-else>
      <div class="card" v-if="quizzes.length > 1">
        <label class="field-label">选一个想玩的测验</label>
        <div class="pill-group">
          <div
            v-for="q in quizzes"
            :key="q.id"
            class="pill"
            :class="{ selected: selectedQuiz === q.id }"
            @click="selectedQuiz = q.id"
          >
            {{ q.title }}
          </div>
        </div>
      </div>

      <div class="card">
        <label class="field-label">宝贝的昵称</label>
        <input
          class="cute-input"
          v-model="store.child.nickname"
          maxlength="12"
          placeholder="比如：小恐龙、果果"
        />

        <label class="field-label">几岁啦？</label>
        <div class="pill-group">
          <div
            v-for="a in ages"
            :key="a"
            class="pill"
            :class="{ selected: store.child.age === a }"
            @click="store.child.age = a"
          >
            {{ a }}
          </div>
        </div>

        <label class="field-label">是小男孩还是小女孩呀？</label>
        <div class="pill-group">
          <div class="pill" :class="{ selected: store.child.gender === 'boy' }" @click="store.child.gender = 'boy'">
            👦 小男孩
          </div>
          <div class="pill" :class="{ selected: store.child.gender === 'girl' }" @click="store.child.gender = 'girl'">
            👧 小女孩
          </div>
        </div>
      </div>

      <button class="btn" :disabled="!canStart()" @click="start">开始冒险 🚀</button>
    </template>
  </div>
</template>
