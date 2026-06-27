import { createApp } from 'vue'
import { createPinia } from 'pinia'
import { createRouter, createWebHistory } from 'vue-router'
import ElementPlus from 'element-plus'
import 'element-plus/dist/index.css'
import App from './App.vue'
import { getToken } from './api'

import Login from './views/Login.vue'
import Layout from './views/Layout.vue'
import Dashboard from './views/Dashboard.vue'
import QuizSets from './views/QuizSets.vue'
import QuizEditor from './views/QuizEditor.vue'
import Sessions from './views/Sessions.vue'
import Knowledge from './views/Knowledge.vue'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/login', component: Login },
    {
      path: '/',
      component: Layout,
      children: [
        { path: '', redirect: '/dashboard' },
        { path: 'dashboard', component: Dashboard },
        { path: 'quiz-sets', component: QuizSets },
        { path: 'quiz-sets/:id', component: QuizEditor },
        { path: 'sessions', component: Sessions },
        { path: 'knowledge', component: Knowledge }
      ]
    }
  ]
})

router.beforeEach((to) => {
  if (to.path !== '/login' && !getToken()) return '/login'
  return true
})

createApp(App).use(createPinia()).use(router).use(ElementPlus).mount('#app')
