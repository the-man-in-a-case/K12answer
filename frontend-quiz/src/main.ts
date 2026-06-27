import { createApp } from 'vue'
import { createRouter, createWebHistory } from 'vue-router'
import './styles.css'
import App from './App.vue'
import Welcome from './views/Welcome.vue'
import Quiz from './views/Quiz.vue'
import Generating from './views/Generating.vue'
import Guide from './views/Guide.vue'
import Report from './views/Report.vue'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/', component: Welcome },
    { path: '/quiz', component: Quiz },
    { path: '/generating', component: Generating },
    { path: '/guide', component: Guide },
    { path: '/report', component: Report } // 公众号 H5 报告链接：/report?token=xxx
  ]
})

createApp(App).use(router).mount('#app')
