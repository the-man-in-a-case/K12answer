<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { api } from '../api'

const router = useRouter()
const list = ref<any[]>([])
const dialog = ref(false)
const importDialog = ref(false)
const importText = ref('')
const form = ref<any>({ title: '', theme: '', age_min: 3, age_max: 12, description: '', is_published: false, scoring_config: { dimensions: [], normalize: 'percent' } })
const dimsText = ref('')

async function load() {
  list.value = await api.listQuizSets()
}
onMounted(load)

function openCreate() {
  form.value = { title: '', theme: '', age_min: 3, age_max: 12, description: '', is_published: false, scoring_config: { dimensions: [], normalize: 'percent' } }
  dimsText.value = ''
  dialog.value = true
}

async function save() {
  form.value.scoring_config.dimensions = dimsText.value.split(/[,，]/).map((s) => s.trim()).filter(Boolean)
  await api.createQuizSet(form.value)
  dialog.value = false
  ElMessage.success('已创建')
  load()
}

async function togglePublish(row: any) {
  await api.updateQuizSet(row.id, { is_published: !row.is_published })
  load()
}

async function remove(row: any) {
  await ElMessageBox.confirm(`确定删除套卷「${row.title}」？`, '提示', { type: 'warning' })
  await api.deleteQuizSet(row.id)
  ElMessage.success('已删除')
  load()
}

async function doImport() {
  try {
    const payload = JSON.parse(importText.value)
    const r = await api.importQuizSet(payload)
    ElMessage.success('导入成功')
    importDialog.value = false
    importText.value = ''
    router.push(`/quiz-sets/${r.id}`)
  } catch (e: any) {
    ElMessage.error('导入失败：' + e.message)
  }
}
</script>

<template>
  <div>
    <div style="display: flex; justify-content: space-between; align-items: center">
      <h2>题库管理</h2>
      <div>
        <el-button @click="importDialog = true">批量导入 JSON</el-button>
        <el-button type="primary" @click="openCreate">新建套卷</el-button>
      </div>
    </div>

    <el-table :data="list" style="margin-top: 12px">
      <el-table-column prop="id" label="ID" width="60" />
      <el-table-column prop="title" label="标题" />
      <el-table-column prop="theme" label="主题" width="120" />
      <el-table-column label="年龄段" width="100">
        <template #default="{ row }">{{ row.age_min }}-{{ row.age_max }}</template>
      </el-table-column>
      <el-table-column label="状态" width="100">
        <template #default="{ row }">
          <el-tag :type="row.is_published ? 'success' : 'info'">{{ row.is_published ? '已发布' : '草稿' }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column label="操作" width="280">
        <template #default="{ row }">
          <el-button size="small" @click="router.push(`/quiz-sets/${row.id}`)">编辑题目</el-button>
          <el-button size="small" @click="togglePublish(row)">{{ row.is_published ? '下架' : '发布' }}</el-button>
          <el-button size="small" type="danger" @click="remove(row)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="dialog" title="新建套卷" width="520px">
      <el-form label-width="100px">
        <el-form-item label="标题"><el-input v-model="form.title" /></el-form-item>
        <el-form-item label="主题"><el-input v-model="form.theme" placeholder="如 编程潜质 / 逻辑思维" /></el-form-item>
        <el-form-item label="年龄段">
          <el-input-number v-model="form.age_min" :min="2" :max="18" /> -
          <el-input-number v-model="form.age_max" :min="2" :max="18" />
        </el-form-item>
        <el-form-item label="维度">
          <el-input v-model="dimsText" placeholder="逻辑,创造,专注,表达,动手（逗号分隔）" />
        </el-form-item>
        <el-form-item label="归一化">
          <el-select v-model="form.scoring_config.normalize">
            <el-option label="百分制(percent)" value="percent" />
            <el-option label="原始累加(raw)" value="raw" />
          </el-select>
        </el-form-item>
        <el-form-item label="简介"><el-input v-model="form.description" type="textarea" /></el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialog = false">取消</el-button>
        <el-button type="primary" @click="save">保存</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="importDialog" title="批量导入题库（JSON）" width="640px">
      <p style="color: #999; font-size: 13px">
        格式见 deploy/import_template.json，包含 quiz_set 与 questions（四种题型）。
      </p>
      <el-input v-model="importText" type="textarea" :rows="14" placeholder='{"quiz_set": {...}, "questions": [...]}' />
      <template #footer>
        <el-button @click="importDialog = false">取消</el-button>
        <el-button type="primary" @click="doImport">导入</el-button>
      </template>
    </el-dialog>
  </div>
</template>
