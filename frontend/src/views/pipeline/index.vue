<template>
  <div class="pipeline-page">
    <!-- 筛选 -->
    <el-card shadow="hover" class="filter-card">
      <el-select v-model="filterStatus" placeholder="状态筛选" clearable @change="fetchPipelines">
        <el-option label="全部" value="" />
        <el-option label="成功" value="success" />
        <el-option label="失败" value="failed" />
        <el-option label="运行中" value="running" />
        <el-option label="待执行" value="pending" />
      </el-select>
    </el-card>

    <!-- 流水线列表 -->
    <el-card shadow="hover">
      <template #header>
        <div class="card-header">
          <span>流水线列表</span>
          <el-button type="primary" @click="fetchPipelines">刷新</el-button>
        </div>
      </template>
      <el-table :data="pipelines" v-loading="loading" style="width: 100%">
        <el-table-column prop="name" label="名称" width="150" />
        <el-table-column prop="branch" label="分支" width="120">
          <template #default="{ row }">
            <el-tag size="small">{{ row.branch }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="getStatusType(row.status)">{{ row.status }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="trigger_user" label="触发者" width="100" />
        <el-table-column prop="duration" label="耗时" width="100">
          <template #default="{ row }">
            {{ formatDuration(row.duration) }}
          </template>
        </el-table-column>
        <el-table-column label="阶段" min-width="250">
          <template #default="{ row }">
            <div class="stages">
              <template v-for="(stage, idx) in parseStages(row.stages)" :key="idx">
                <el-tag :type="getStageType(stage.status)" size="small">
                  {{ stage.name }}
                </el-tag>
                <span v-if="idx < parseStages(row.stages).length - 1" class="stage-arrow">→</span>
              </template>
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="创建时间" width="180">
          <template #default="{ row }">
            {{ formatTime(row.created_at) }}
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <!-- 统计卡片 -->
    <el-row :gutter="20" class="stats-row">
      <el-col :span="6">
        <el-statistic title="总数" :value="stats.total" />
      </el-col>
      <el-col :span="6">
        <el-statistic title="成功" :value="stats.success">
          <template #suffix>
            <span class="success-rate">({{ stats.success_rate }}%)</span>
          </template>
        </el-statistic>
      </el-col>
      <el-col :span="6">
        <el-statistic title="失败" :value="stats.failed" />
      </el-col>
      <el-col :span="6">
        <el-statistic title="运行中" :value="stats.running" />
      </el-col>
    </el-row>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { getPipelines, getPipelineStats } from '@/api/pipelines'

const pipelines = ref<any[]>([])
const loading = ref(false)
const filterStatus = ref('')

const stats = ref({
  total: 0,
  success: 0,
  failed: 0,
  running: 0,
  success_rate: 0
})

const getStatusType = (status: string) => {
  const map: Record<string, string> = {
    success: 'success',
    failed: 'danger',
    running: 'primary',
    pending: 'info',
    cancelled: 'warning'
  }
  return map[status] || 'info'
}

const getStageType = (status: string) => {
  const map: Record<string, string> = {
    success: 'success',
    failed: 'danger',
    running: 'primary',
    pending: 'info'
  }
  return map[status] || 'info'
}

const formatTime = (time: string) => {
  return new Date(time).toLocaleString('zh-CN')
}

const formatDuration = (seconds: number) => {
  if (!seconds) return '-'
  if (seconds < 60) return `${seconds}秒`
  const mins = Math.floor(seconds / 60)
  const secs = seconds % 60
  return `${mins}分${secs}秒`
}

const parseStages = (stagesStr: string) => {
  try {
    return JSON.parse(stagesStr)
  } catch {
    return []
  }
}

const fetchPipelines = async () => {
  loading.value = true
  try {
    pipelines.value = await getPipelines(filterStatus.value || undefined)
  } finally {
    loading.value = false
  }
}

const fetchStats = async () => {
  const res = await getPipelineStats()
  stats.value = res
}

onMounted(() => {
  fetchPipelines()
  fetchStats()
})
</script>

<style scoped>
.filter-card {
  margin-bottom: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.stages {
  display: flex;
  align-items: center;
  gap: 5px;
  flex-wrap: wrap;
}

.stage-arrow {
  color: #909399;
}

.stats-row {
  margin-top: 20px;
}

.success-rate {
  font-size: 14px;
  color: #67C23A;
}
</style>