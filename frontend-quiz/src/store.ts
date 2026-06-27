import { reactive } from 'vue'
import type { AnswerItem, QuizPublic } from './api'

export const store = reactive({
  quiz: null as QuizPublic | null,
  child: { nickname: '', age: 7, gender: '' },
  answers: {} as Record<number, AnswerItem>,
  sessionId: '' as string,

  reset() {
    this.quiz = null
    this.answers = {}
    this.sessionId = ''
  },
  setAnswer(item: AnswerItem) {
    this.answers[item.question_id] = item
  },
  answerList(): AnswerItem[] {
    return Object.values(this.answers)
  }
})
