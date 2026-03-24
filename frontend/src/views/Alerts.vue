<template>
  <div class="alerts-page">
    <el-row :gutter="20">
      <!-- 告警列表 -->
      <el-col :span="16">
        <el-card shadow="hover">
          <template #header>
            <div class="card-header">
              <span>告警列表</span>
              <div>
                <el-select v-model="filterLevel" placeholder="级别筛选" clearable style="width: 120px; margin-right: 10px;">
                  <el-option label="全部" value="" />
                  <el-option label="严重" value="critical" />
                  <el-option label="警告" value="warning" />
                  <el-option label="提示" value="info" />
                </el-select>
                <el-button @click="handleMarkAllRead" :disabled="unreadCount === 0">
                  全部已读
                </el-button>
              </div>
            </div>
          </template>
          <el-table :data="filteredAlerts" v-loading="loading" style="width: 100%">
            <el-table-column prop="level" label="级别" width="80">
              <template #default="{ row }">
                <el-tag :type="getLevelType(row.level)" size="small">
                  {{ getLevelLabel(row.level) }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="type" label="类型" width="80">
              <template #default="{ row }">
                {{ getTypeLabel(row.type) }}
              </template>
            </el-table-column>
            <el-table-column prop="title" label="标题" />
            <el-table-column prop="message" label="详情" show-overflow-tooltip />
            <el-table-column prop="source" label="来源" width="100" />
            <el-table-column label="状态" width="80">
              <template #default="{ row }">
                <el-tag v-if="row.is_resolved" type="success" size="small">已解决</el-tag>
                <el-tag v-else-if="!row.is_read" type="danger" size="small">未读</el-tag>
                <el-tag v-else type="info" size="small">已读</el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="created_at" label="时间" width="160">
              <template #default="{ row }">
                {{ formatTime(row.created_at) }}
              </template>
            </el-table-column>
            <el-table-column label="操作" width="150">
              <template #default="{ row }">
                <el-button v-if="!row.is_read" size="small" @click="handleMarkRead(row.id)">已读</el-button>
                <el-button v-if="!row.is_resolved" size="small" type="success" @click="handleResolve(row.id)">解决</el-button>
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>

      <!-- 告警规则 -->
      <el-col :span="8">
        <el-card shadow="hover" header="告警规则">
          <el-table :data="rules" size="small">
            <el-table-column prop="name" label="规则名" />
            <el-table-column prop="threshold" label="阈值" width="70">
              <template #default="{ row }">
                {{ row.threshold }}%
              </template>
            </el-table-column>
            <el-table-column label="状态" width="70">
              <template #default="{ row }">
                <el-switch v-model="row.enabled" size="small" @change="handleToggleRule(row)" />
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import {
  getAlerts,
  getAlertRules,
  markAlertRead,
  resolveAlert,
  markAllRead,
  updateAlertRule
} from '@/api/alerts'

const alerts = ref<any[]>([])
const rules = ref<any[]>([])
const loading = ref(false)
const filterLevel = ref('')

const unreadCount = computed(() => alerts.value.filter(a => !a.is_read).length)

const filteredAlerts = computed(() => {
  if (!filterLevel.value) return alerts.value
  return alerts.value.filter(a => a.level === filterLevel.value)
})

const getLevelType = (level: string) => {
  const map: Record<string, string> = {
    critical: 'danger',
    warning: 'warning',
    info: 'info'
  }
  return map[level] || 'info'
}

const getLevelLabel = (level: string) => {
  const map: Record<string, string> = {
    critical: '严重',
    warning: '警告',
    info: '提示'
  }
  return map[level] || level
}

const getTypeLabel = (type: string) => {
  const map: Record<string, string> = {
    machine: '机器',
    pipeline: '流水线',
    test: '测试'
  }
  return map[type] || type
}

const formatTime = (time: string) => {
  return new Date(time).toLocaleString('zh-CN')
}

const fetchAlerts = async () => {
  loading.value = true
  try {
    alerts.value = await getAlerts()
  } finally {
    loading.value = false
  }
}

const fetchRules = async () => {
  rules.value = await getAlertRules()
}

const handleMarkRead = async (id: number) => {
  await markAlertRead(id)
  const alert = alerts.value.find(a => a.id === id)
  if (alert) alert.is_read = true
  ElMessage.success('已标记为已读')
}

const handleResolve = async (id: number) => {
  await resolveAlert(id)
  const alert = alerts.value.find(a => a.id === id)
  if (alert) {
    alert.is_resolved = true
    alert.is_read = true
  }
  ElMessage.success('已解决')
}

const handleMarkAllRead = async () => {
  await markAllRead()
  alerts.value.forEach(a => a.is_read = true)
  ElMessage.success('已全部标记为已读')
}

const handleToggleRule = async (rule: any) => {
  await updateAlertRule(rule.id, rule.enabled)
  ElMessage.success(`规则已${rule.enabled ? '启用' : '禁用'}`)
}

onMounted(() => {
  fetchAlerts()
  fetchRules()
})
</script>

<style scoped>
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
</style>