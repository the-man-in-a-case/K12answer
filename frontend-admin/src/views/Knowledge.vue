<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { api } from '../api'

const list = ref<any[]>([])
const dialog = ref(false)
const form = ref<any>({ title: '', theme: '', content: '' })

async function load() {
  list.value = await api.listKnowledge()
}
onMounted(load)

function openNew() {
  form.value = { title: '', theme: '', content: '' }
  dialog.value = true
}
function openEdit(row: any) {
  form.value = { ...row }
  dialog.value = true
}
async function save() {
  if (form.value.id) await api.updateKnowledge(form.value.id, form.value)
  else await api.createKnowledge(form.value)
  dialog.value = false
  ElMessage.success('已保存')
  load()
}
async function remove(row: any) {
  await ElMessageBox.confirm('确定删除该知识条目？', '提示', { type: 'warning' })
  await api.deleteKnowledge(row.id)
  load()
}

const uploadTheme = ref('')
async function onFile(e: Event) {
  const f = (e.target as HTMLInputElement).files?.[0]
  if (!f) return
  await api.uploadKnowledge(f, uploadTheme.value, f.name)
  ElMessage.success('上传成功')
  load()
}
</script>

<template>
  <div>
    <div style="display: flex; justify-content: space-between; align-items: center">
      <h2>知识库（供报告 RAG 检索）</h2>
      <div>
        <el-input v-model="uploadTheme" placeholder="上传主题标签" style="width: 140px; margin-right: 8px" />
        <el-button onclick="document.getElementById('kbfile').click()">上传文档</el-button>
        <input id="kbfile" type="file" accept=".txt,.md" style="display: none" @change="onFile" />
        <el-button type="primary" @click="openNew">新建条目</el-button>
      </div>
    </div>

    <el-table :data="list" style="margin-top: 12px">
      <el-table-column prop="id" label="ID" width="60" />
      <el-table-column prop="title" label="标题" />
      <el-table-column prop="theme" label="主题" width="140" />
      <el-table-column label="内容预览">
        <template #default="{ row }">{{ (row.content || '').slice(0, 40) }}…</template>
      </el-table-column>
      <el-table-column label="操作" width="160">
        <template #default="{ row }">
          <el-button size="small" @click="openEdit(row)">编辑</el-button>
          <el-button size="small" type="danger" @click="remove(row)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="dialog" :title="form.id ? '编辑条目' : '新建条目'" width="640px">
      <el-form label-width="80px">
        <el-form-item label="标题"><el-input v-model="form.title" /></el-form-item>
        <el-form-item label="主题"><el-input v-model="form.theme" placeholder="与套卷主题对应，如 编程潜质" /></el-form-item>
        <el-form-item label="内容"><el-input v-model="form.content" type="textarea" :rows="12" placeholder="学习路径 / 兴趣培养方法 / Scratch 学习好处…" /></el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialog = false">取消</el-button>
        <el-button type="primary" @click="save">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>
