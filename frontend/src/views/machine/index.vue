<template>
  <div class="machine-page">
    <!-- 机器列表 -->
    <el-card shadow="hover">
      <template #header>
        <div class="card-header">
          <span>机器列表</span>
          <el-button type="primary" @click="showAddDialog = true">
            <el-icon><Plus /></el-icon> 添加机器
          </el-button>
        </div>
      </template>
      <el-table :data="machines" v-loading="loading" style="width: 100%">
        <el-table-column prop="name" label="名称" width="150" />
        <el-table-column prop="ip" label="IP地址" width="150" />
        <el-table-column prop="status" label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="getStatusType(row.status)">{{ row.status }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="CPU" width="150">
          <template #default="{ row }">
            <el-progress :percentage="row.cpu_usage" :color="getProgressColor(row.cpu_usage)" :stroke-width="10" />
          </template>
        </el-table-column>
        <el-table-column label="内存" width="150">
          <template #default="{ row }">
            <el-progress :percentage="row.memory_usage" :color="getProgressColor(row.memory_usage)" :stroke-width="10" />
          </template>
        </el-table-column>
        <el-table-column label="磁盘" width="150">
          <template #default="{ row }">
            <el-progress :percentage="row.disk_usage" :color="getProgressColor(row.disk_usage)" :stroke-width="10" />
          </template>
        </el-table-column>
        <el-table-column label="网络(入/出)" width="150">
          <template #default="{ row }">
            {{ formatBytes(row.network_in) }} / {{ formatBytes(row.network_out) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="150">
          <template #default="{ row }">
            <el-button size="small" @click="showMetrics(row)">详情</el-button>
            <el-button size="small" type="danger" @click="handleDelete(row.id)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <!-- 添加机器对话框 -->
    <el-dialog v-model="showAddDialog" title="添加机器" width="400px">
      <el-form :model="newMachine" label-width="80px">
        <el-form-item label="名称">
          <el-input v-model="newMachine.name" placeholder="请输入机器名称" />
        </el-form-item>
        <el-form-item label="IP地址">
          <el-input v-model="newMachine.ip" placeholder="请输入IP地址" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showAddDialog = false">取消</el-button>
        <el-button type="primary" @click="handleAdd">确定</el-button>
      </template>
    </el-dialog>

    <!-- 详情对话框 -->
    <el-dialog v-model="showDetailDialog" title="机器监控详情" width="800px">
      <div v-if="selectedMachine">
        <el-descriptions :column="3" border>
          <el-descriptions-item label="名称">{{ selectedMachine.name }}</el-descriptions-item>
          <el-descriptions-item label="IP地址">{{ selectedMachine.ip }}</el-descriptions-item>
          <el-descriptions-item label="状态">
            <el-tag :type="getStatusType(selectedMachine.status)">{{ selectedMachine.status }}</el-tag>
          </el-descriptions-item>
        </el-descriptions>
        <div ref="chartRef" class="detail-chart"></div>
      </div>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, nextTick } from 'vue'
import { Plus } from '@element-plus/icons-vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import * as echarts from 'echarts'
import { getMachines, createMachine, deleteMachine, getMachineMetrics } from '@/api/machines'

const machines = ref<any[]>([])
const loading = ref(false)
const showAddDialog = ref(false)
const showDetailDialog = ref(false)
const selectedMachine = ref<any>(null)
const chartRef = ref<HTMLElement>()

const newMachine = ref({ name: '', ip: '' })

const getStatusType = (status: string) => {
  const map: Record<string, string> = {
    online: 'success',
    offline: 'danger',
    warning: 'warning',
    unknown: 'info'
  }
  return map[status] || 'info'
}

const getProgressColor = (value: number) => {
  if (value >= 90) return '#F56C6C'
  if (value >= 70) return '#E6A23C'
  return '#67C23A'
}

const formatBytes = (bytes: number) => {
  if (bytes < 1024) return bytes + ' B/s'
  if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + ' KB/s'
  return (bytes / 1024 / 1024).toFixed(1) + ' MB/s'
}

const fetchMachines = async () => {
  loading.value = true
  try {
    machines.value = await getMachines()
  } finally {
    loading.value = false
  }
}

const handleAdd = async () => {
  if (!newMachine.value.name || !newMachine.value.ip) {
    ElMessage.warning('请填写完整信息')
    return
  }
  await createMachine(newMachine.value)
  ElMessage.success('添加成功')
  showAddDialog.value = false
  newMachine.value = { name: '', ip: '' }
  fetchMachines()
}

const handleDelete = async (id: number) => {
  await ElMessageBox.confirm('确定删除该机器?', '提示', { type: 'warning' })
  await deleteMachine(id)
  ElMessage.success('删除成功')
  fetchMachines()
}

const showMetrics = async (machine: any) => {
  selectedMachine.value = machine
  showDetailDialog.value = true
  await nextTick()
  const metrics = await getMachineMetrics(machine.id, 6)
  const chart = echarts.init(chartRef.value!)
  chart.setOption({
    tooltip: { trigger: 'axis' },
    legend: { data: ['CPU', '内存', '磁盘'] },
    xAxis: {
      type: 'category',
      data: metrics.map((m: any) => new Date(m.recorded_at).toLocaleTimeString())
    },
    yAxis: { type: 'value', max: 100 },
    series: [
      { name: 'CPU', type: 'line', smooth: true, data: metrics.map((m: any) => m.cpu_usage.toFixed(1)) },
      { name: '内存', type: 'line', smooth: true, data: metrics.map((m: any) => m.memory_usage.toFixed(1)) },
      { name: '磁盘', type: 'line', smooth: true, data: metrics.map((m: any) => m.disk_usage.toFixed(1)) }
    ]
  })
}

onMounted(fetchMachines)
</script>

<style scoped>
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.detail-chart {
  height: 300px;
  margin-top: 20px;
}
</style>