<script setup lang="ts">
import { useRoute, useRouter } from 'vue-router'
import { computed } from 'vue'
import { clearToken } from '../api'

const route = useRoute()
const router = useRouter()
const active = computed(() => '/' + (route.path.split('/')[1] || 'dashboard'))

function logout() {
  clearToken()
  router.push('/login')
}
</script>

<template>
  <el-container style="height: 100vh">
    <el-aside width="210px" style="background: #fff8ef; border-right: 1px solid #ffe3c9">
      <div style="padding: 20px; font-size: 18px; font-weight: 800; color: #ff8c42">
        🌼 果绒测评
      </div>
      <el-menu :default-active="active" router style="border: none; background: transparent">
        <el-menu-item index="/dashboard">📊 数据看板</el-menu-item>
        <el-menu-item index="/quiz-sets">📚 题库管理</el-menu-item>
        <el-menu-item index="/sessions">📝 答题情况</el-menu-item>
        <el-menu-item index="/knowledge">📖 知识库</el-menu-item>
      </el-menu>
    </el-aside>
    <el-container>
      <el-header style="display: flex; align-items: center; justify-content: flex-end; border-bottom: 1px solid #eee">
        <el-button text @click="logout">退出登录</el-button>
      </el-header>
      <el-main>
        <RouterView />
      </el-main>
    </el-container>
  </el-container>
</template>
