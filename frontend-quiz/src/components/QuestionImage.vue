<script setup lang="ts">
import type { QuestionPublic } from '../api'

const props = defineProps<{ question: QuestionPublic; selected: string[] }>()
const emit = defineEmits<{ (e: 'select', keys: string[]): void }>()
</script>

<template>
  <div>
    <div class="title">{{ question.title || question.content.text }}</div>
    <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 14px">
      <div
        v-for="opt in question.options"
        :key="opt.key"
        class="img-option"
        :class="{ selected: props.selected.includes(opt.key) }"
        @click="emit('select', [opt.key])"
      >
        <img :src="opt.media || opt.image" :alt="opt.label" />
        <div style="text-align: center; padding: 8px; font-weight: 700">
          {{ opt.label }}
        </div>
      </div>
    </div>
  </div>
</template>
