<script setup lang="ts">
import { ref } from 'vue'
import { EMOTION_FILES, EMOTION_EMOJI, type Emotion } from '../guorong'

const props = withDefaults(
  defineProps<{ emotion?: Emotion; size?: number; corner?: boolean }>(),
  { emotion: 'laugh', size: 120, corner: false }
)

// 素材缺失时回退到 emoji
const useEmoji = ref(false)
</script>

<template>
  <div class="guorong" :class="{ 'guorong-corner': corner }">
    <img
      v-if="!useEmoji"
      :src="EMOTION_FILES[props.emotion]"
      :style="{ width: props.size + 'px', height: 'auto' }"
      alt="果绒"
      @error="useEmoji = true"
    />
    <div
      v-else
      class="guorong-emoji"
      :style="{ fontSize: props.size * 0.7 + 'px' }"
    >
      {{ EMOTION_EMOJI[props.emotion] }}
    </div>
  </div>
</template>
