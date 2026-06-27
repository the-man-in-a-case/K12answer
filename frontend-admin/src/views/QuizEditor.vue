<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { useRoute } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { api } from '../api'

const route = useRoute()
const quizId = Number(route.params.id)
const quiz = ref<any>(null)
const dialog = ref(false)
const editing = ref<any>(null)
const contentText = ref('')
const optionsText = ref('')
const dimTagsText = ref('')

const TYPES = [
  { value: 'text_choice', label: '文字选择题' },
  { value: 'image_choice', label: '图片选择题' },
  { value: 'html_animation', label: 'HTML 动画题' },
  { value: 'html_embed', label: 'HTML 整套导入' }
]

async function load() {
  quiz.value = await api.getQuizSet(quizId)
}
onMounted(load)

function openNew() {
  editing.value = { type: 'text_choice', title: '', order: (quiz.value?.questions?.length || 0) + 1, correct_answer: null }
  contentText.value = '{\n  "text": "题干文字"\n}'
  optionsText.value = '[\n  {"key": "A", "label": "选项A", "dimension_scores": {"逻辑": 3}},\n  {"key": "B", "label": "选项B", "dimension_scores": {"创造": 3}}\n]'
  dimTagsText.value = ''
  dialog.value = true
}

function openEdit(q: any) {
  editing.value = { ...q }
  contentText.value = JSON.stringify(q.content, null, 2)
  optionsText.value = JSON.stringify(q.options, null, 2)
  dimTagsText.value = (q.dimension_tags || []).join(',')
  dialog.value = true
}

async function saveQuestion() {
  let content, options
  try {
    content = JSON.parse(contentText.value || '{}')
    options = JSON.parse(optionsText.value || '[]')
  } catch (e: any) {
    ElMessage.error('content / options 不是合法 JSON')
    return
  }
  const body = {
    type: editing.value.type,
    title: editing.value.title,
    order: editing.value.order,
    correct_answer: editing.value.correct_answer || null,
    content,
    options,
    dimension_tags: dimTagsText.value.split(/[,，]/).map((s) => s.trim()).filter(Boolean)
  }
  if (editing.value.id) {
    await api.updateQuestion(editing.value.id, body)
  } else {
    await api.addQuestion(quizId, body)
  }
  dialog.value = false
  ElMessage.success('已保存')
  load()
}

async function removeQuestion(q: any) {
  await ElMessageBox.confirm('确定删除该题？', '提示', { type: 'warning' })
  await api.deleteQuestion(q.id)
  load()
}

function typeLabel(t: string) {
  return TYPES.find((x) => x.value === t)?.label || t
}
</script>

<template>
  <div v-if="quiz">
    <el-page-header @back="$router.push('/quiz-sets')" :content="`编辑题目 · ${quiz.title}`" />
    <div style="display: flex; justify-content: flex-end; margin: 12px 0">
      <el-button type="primary" @click="openNew">新增题目</el-button>
    </div>

    <el-table :data="quiz.questions" row-key="id">
      <el-table-column prop="order" label="序号" width="70" />
      <el-table-column label="题型" width="140">
        <template #default="{ row }">{{ typeLabel(row.type) }}</template>
      </el-table-column>
      <el-table-column label="题干">
        <template #default="{ row }">{{ row.title || row.content?.text }}</template>
      </el-table-column>
      <el-table-column label="选项数" width="80">
        <template #default="{ row }">{{ row.options?.length || 0 }}</template>
      </el-table-column>
      <el-table-column label="操作" width="160">
        <template #default="{ row }">
          <el-button size="small" @click="openEdit(row)">编辑</el-button>
          <el-button size="small" type="danger" @click="removeQuestion(row)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="dialog" :title="editing?.id ? '编辑题目' : '新增题目'" width="680px">
      <el-form label-width="90px">
        <el-form-item label="题型">
          <el-select v-model="editing.type">
            <el-option v-for="t in TYPES" :key="t.value" :label="t.label" :value="t.value" />
          </el-select>
        </el-form-item>
        <el-form-item label="序号"><el-input-number v-model="editing.order" :min="1" /></el-form-item>
        <el-form-item label="标题"><el-input v-model="editing.title" /></el-form-item>
        <el-form-item label="content">
          <el-input v-model="contentText" type="textarea" :rows="4" />
          <div class="hint">文字题: {"text": "..."}；HTML 题: {"html": "&lt;...&gt;"} 或 {"url": "https://..."}</div>
        </el-form-item>
        <el-form-item label="options" v-if="editing.type === 'text_choice' || editing.type === 'image_choice'">
          <el-input v-model="optionsText" type="textarea" :rows="6" />
          <div class="hint">每个选项: {"key","label","media?","dimension_scores":{维度:分值}}</div>
        </el-form-item>
        <el-form-item label="正确答案"><el-input v-model="editing.correct_answer" placeholder="测评题可留空" /></el-form-item>
        <el-form-item label="维度标签"><el-input v-model="dimTagsText" placeholder="逗号分隔" /></el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialog = false">取消</el-button>
        <el-button type="primary" @click="saveQuestion">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<style scoped>
.hint { color: #999; font-size: 12px; margin-top: 4px; }
</style>
