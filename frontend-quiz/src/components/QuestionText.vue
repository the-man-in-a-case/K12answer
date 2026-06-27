<script setup lang="ts">
import type { QuestionPublic } from '../api'

const props = defineProps<{ question: QuestionPublic; selected: string[] }>()
const emit = defineEmits<{ (e: 'select', keys: string[]): void }>()

function pick(key: string) {
  // 单选（如需多选可扩展 question.content.multi）
  emit('select', [key])
}
</script>

<template>
  <div>
    <div class="title">{{ question.title || question.content.text }}</div>
    <div
      v-for="opt in question.options"
      :key="opt.key"
      class="option-card"
      :class="{ selected: props.selected.includes(opt.key) }"
      @click="pick(opt.key)"
    >
      <span class="opt-key">{{ opt.key }}</span>
      <span>{{ opt.label }}</span>
    </div>
  </div>
</template>
