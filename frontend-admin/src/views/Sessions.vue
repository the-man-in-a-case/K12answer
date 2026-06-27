<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { api } from '../api'
import RadarMini from '../components/RadarMini.vue'

const items = ref<any[]>([])
const total = ref(0)
const filterStatus = ref('')
const detail = ref<any>(null)
const drawer = ref(false)

const STATUS_LABEL: Record<string, string> = {
  answering: '答题中',
  scoring: '分析中',
  report_ready: '报告就绪',
  claimed: '已领取'
}

async function load() {
  const r = await api.listSessions({ status: filterStatus.value, limit: 100 })
  items.value = r.items
  total.value = r.total
}
onMounted(load)

async function openDetail(id: string) {
  detail.value = await api.getSession(id)
  drawer.value = true
}
</script>

<template>
  <div>
    <h2>答题情况</h2>
    <el-select v-model="filterStatus" placeholder="全部状态" clearable style="width: 160px" @change="load">
      <el-option label="答题中" value="answering" />
      <el-option label="分析中" value="scoring" />
      <el-option label="报告就绪" value="report_ready" />
      <el-option label="已领取" value="claimed" />
    </el-select>
    <span style="margin-left: 12px; color: #999">共 {{ total }} 条</span>

    <el-table :data="items" style="margin-top: 12px">
      <el-table-column prop="id" label="答题码" width="120" />
      <el-table-column prop="child_nickname" label="昵称" width="120" />
      <el-table-column prop="child_age" label="年龄" width="70" />
      <el-table-column label="性别" width="70">
        <template #default="{ row }">{{ row.gender === 'boy' ? '男' : row.gender === 'girl' ? '女' : '-' }}</template>
      </el-table-column>
      <el-table-column label="状态" width="110">
        <template #default="{ row }">
          <el-tag :type="row.status === 'claimed' ? 'success' : row.status === 'report_ready' ? 'warning' : 'info'">
            {{ STATUS_LABEL[row.status] || row.status }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column label="已领取" width="90">
        <template #default="{ row }">
          <el-tag v-if="row.claimed" type="success" size="small">是</el-tag>
          <span v-else>—</span>
        </template>
      </el-table-column>
      <el-table-column label="时间">
        <template #default="{ row }">{{ new Date(row.created_at).toLocaleString() }}</template>
      </el-table-column>
      <el-table-column label="操作" width="100">
        <template #default="{ row }">
          <el-button size="small" @click="openDetail(row.id)">详情</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-drawer v-model="drawer" title="会话详情" size="50%">
      <div v-if="detail">
        <el-descriptions :column="2" border>
          <el-descriptions-item label="答题码">{{ detail.id }}</el-descriptions-item>
          <el-descriptions-item label="状态">{{ STATUS_LABEL[detail.status] || detail.status }}</el-descriptions-item>
          <el-descriptions-item label="昵称">{{ detail.child_nickname }}</el-descriptions-item>
          <el-descriptions-item label="年龄">{{ detail.child_age }}</el-descriptions-item>
          <el-descriptions-item label="套卷">{{ detail.quiz_title }}</el-descriptions-item>
          <el-descriptions-item label="已领取">{{ detail.claimed ? '是' : '否' }}</el-descriptions-item>
        </el-descriptions>

        <h3>维度得分</h3>
        <RadarMini v-if="Object.keys(detail.dimension_scores || {}).length"
          :labels="Object.keys(detail.dimension_scores)"
          :values="Object.values(detail.dimension_scores)" />

        <template v-if="detail.report">
          <h3>AI 报告</h3>
          <el-alert v-if="detail.report._fallback" type="warning" :closable="false"
            title="该报告为兜底生成（火山模型未配置或调用失败）" style="margin-bottom: 8px" />
          <el-card>
            <p><b>总结：</b>{{ detail.report.summary }}</p>
            <div v-for="d in detail.report.dimensions" :key="d.name" style="margin: 6px 0">
              <b>{{ d.name }}（{{ d.score }}）</b>：{{ d.comment }}
            </div>
            <el-divider />
            <p><b>Scratch 适配：</b>{{ detail.report.fit_for_scratch?.verdict }} — {{ detail.report.fit_for_scratch?.why }}</p>
            <p><b>下一步：</b>{{ detail.report.next_step }}</p>
          </el-card>
        </template>

        <h3>原始作答</h3>
        <pre class="raw">{{ JSON.stringify(detail.raw_answers, null, 2) }}</pre>
      </div>
    </el-drawer>
  </div>
</template>

<style scoped>
.raw { background: #f7f7f7; padding: 10px; border-radius: 8px; max-height: 240px; overflow: auto; font-size: 12px; }
</style>
