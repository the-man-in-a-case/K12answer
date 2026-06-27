<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { api } from '../api'
import { store } from '../store'
import Guorong from '../components/Guorong.vue'

const router = useRouter()
if (!store.sessionId) router.replace('/')

const qrcode = ref('')
const code = ref(store.sessionId)
const hint = ref('')

onMounted(async () => {
  try {
    const g = await api.guide(store.sessionId)
    qrcode.value = g.qrcode_url
    code.value = g.session_id
    hint.value = g.claim_hint
  } catch {}
})
</script>

<template>
  <div class="page center-col">
    <Guorong emotion="phone" :size="130" />
    <div class="title">报告做好啦！🎉</div>
    <p class="subtitle">{{ hint || '扫码加果绒的微信，把神秘代码发给它，就能拿到专属成长报告啦！' }}</p>

    <div class="qr-box">
      <img :src="qrcode" alt="公众号二维码" @error="(e:any)=>e.target.style.opacity=0.3" />
    </div>

    <p style="margin-top: 18px; font-weight: 700">你的神秘代码是</p>
    <div class="code-badge">{{ code }}</div>

    <div class="cta-card" style="margin-top: 16px">
      <p style="font-weight: 700; margin: 0 0 6px">怎么领取报告？</p>
      <p class="muted" style="margin: 0">
        1️⃣ 长按 / 扫码关注「果绒成长小屋」<br />
        2️⃣ 把上面的神秘代码发给果绒<br />
        3️⃣ 立刻收到宝贝的专属成长报告 💝
      </p>
    </div>

    <button class="btn btn-ghost" style="margin-top: 20px" @click="router.push('/')">
      再做一个测验
    </button>
  </div>
</template>
