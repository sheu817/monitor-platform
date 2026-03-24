<template>
  <div class="dashboard">
    <!-- 统计卡片 -->
    <el-row :gutter="20" class="stats-row">
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card">
          <div class="stat-content">
            <div class="stat-icon machines">
              <el-icon :size="32"><Monitor /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ stats.online_machines }}/{{ stats.total_machines }}</div>
              <div class="stat-label">在线机器</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card">
          <div class="stat-content">
            <div class="stat-icon pipelines">
              <el-icon :size="32"><Connection /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ stats.success_pipelines }}/{{ stats.total_pipelines }}</div>
              <div class="stat-label">成功流水线</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card">
          <div class="stat-content">
            <div class="stat-icon tests">
              <el-icon :size="32"><DocumentChecked /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ stats.passed_tests }}/{{ stats.total_tests }}</div>
              <div class="stat-label">通过测试</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card">
          <div class="stat-content">
            <div class="stat-icon alerts">
              <el-icon :size="32"><Bell /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ stats.unread_alerts }}</div>
              <div class="stat-label">未处理告警</div>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 图表区域 -->
    <el-row :gutter="20">
      <el-col :span="12">
        <el-card shadow="hover" header="流水线状态分布">
          <div ref="pipelineChartRef" class="chart-container"></div>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card shadow="hover" header="测试结果趋势">
          <div ref="testChartRef" class="chart-container"></div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 最近告警 -->
    <el-card shadow="hover" header="最近告警" class="recent-alerts">
      <el-table :data="recentAlerts" style="width: 100%">
        <el-table-column prop="level" label="级别" width="100">
          <template #default="{ row }">
            <el-tag :type="getLevelType(row.level)" size="small">{{ row.level }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="title" label="标题" />
        <el-table-column prop="source" label="来源" width="120" />
        <el-table-column prop="created_at" label="时间" width="180">
          <template #default="{ row }">
            {{ formatTime(row.created_at) }}
          </template>
        </el-table-column>
      </el-table>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, computed } from 'vue'
import { Monitor, Connection, DocumentChecked, Bell } from '@element-plus/icons-vue'
import * as echarts from 'echarts'
import { getStats, getAlerts } from '@/api/alerts'
import { getPipelineStats } from '@/api/pipelines'
import { getTestStats } from '@/api/tests'

const stats = ref({
  total_machines: 0,
  online_machines: 0,
  warning_machines: 0,
  total_pipelines: 0,
  success_pipelines: 0,
  failed_pipelines: 0,
  total_tests: 0,
  passed_tests: 0,
  failed_tests: 0,
  unread_alerts: 0
})

const recentAlerts = ref<any[]>([])
const pipelineChartRef = ref<HTMLElement>()
const testChartRef = ref<HTMLElement>()

const formatTime = (time: string) => {
  return new Date(time).toLocaleString('zh-CN')
}

const getLevelType = (level: string) => {
  const map: Record<string, string> = {
    critical: 'danger',
    warning: 'warning',
    info: 'info'
  }
  return map[level] || 'info'
}

onMounted(async () => {
  // 获取统计数据
  const statsRes = await getStats()
  stats.value = statsRes

  // 获取最近告警
  const alertsRes = await getAlerts()
  recentAlerts.value = alertsRes.slice(0, 5)

  // 初始化图表
  initCharts()
})

async function initCharts() {
  // 流水线状态饼图
  const pipelineStats = await getPipelineStats()
  const pipelineChart = echarts.init(pipelineChartRef.value!)
  pipelineChart.setOption({
    tooltip: { trigger: 'item' },
    legend: { bottom: 0 },
    series: [{
      type: 'pie',
      radius: ['40%', '70%'],
      data: [
        { value: pipelineStats.success, name: '成功', itemStyle: { color: '#67C23A' } },
        { value: pipelineStats.failed, name: '失败', itemStyle: { color: '#F56C6C' } },
        { value: pipelineStats.running, name: '运行中', itemStyle: { color: '#409EFF' } },
        { value: pipelineStats.total - pipelineStats.success - pipelineStats.failed - pipelineStats.running, name: '其他', itemStyle: { color: '#909399' } }
      ]
    }]
  })

  // 测试趋势图
  const testChart = echarts.init(testChartRef.value!)
  testChart.setOption({
    tooltip: { trigger: 'axis' },
    legend: { data: ['通过', '失败'] },
    xAxis: {
      type: 'category',
      data: ['周一', '周二', '周三', '周四', '周五', '周六', '周日']
    },
    yAxis: { type: 'value' },
    series: [
      { name: '通过', type: 'line', smooth: true, data: [120, 132, 101, 134, 90, 230, 210], itemStyle: { color: '#67C23A' } },
      { name: '失败', type: 'line', smooth: true, data: [12, 8, 15, 5, 10, 3, 8], itemStyle: { color: '#F56C6C' } }
    ]
  })

  // 响应式
  window.addEventListener('resize', () => {
    pipelineChart.resize()
    testChart.resize()
  })
}
</script>

<style scoped>
.dashboard {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.stats-row {
  margin-bottom: 0;
}

.stat-card {
  height: 120px;
}

.stat-content {
  display: flex;
  align-items: center;
  gap: 20px;
}

.stat-icon {
  width: 64px;
  height: 64px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
}

.stat-icon.machines { background: linear-gradient(135deg, #409EFF, #66b1ff); }
.stat-icon.pipelines { background: linear-gradient(135deg, #67C23A, #85ce61); }
.stat-icon.tests { background: linear-gradient(135deg, #E6A23C, #ebb563); }
.stat-icon.alerts { background: linear-gradient(135deg, #F56C6C, #f78989); }

.stat-value {
  font-size: 28px;
  font-weight: bold;
  color: #303133;
}

.stat-label {
  font-size: 14px;
  color: #909399;
  margin-top: 5px;
}

.chart-container {
  height: 300px;
}

.recent-alerts {
  margin-top: 0;
}
</style>