<template>
  <div class="test-page">
    <!-- 筛选 -->
    <el-card shadow="hover" class="filter-card">
      <el-select v-model="filterStatus" placeholder="状态筛选" clearable @change="fetchTests">
        <el-option label="全部" value="" />
        <el-option label="通过" value="success" />
        <el-option label="失败" value="failed" />
      </el-select>
    </el-card>

    <!-- 统计 -->
    <el-row :gutter="20" class="stats-row">
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card">
          <el-statistic title="测试运行次数" :value="stats.total_runs" />
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card success">
          <el-statistic title="通过次数" :value="stats.passed_runs" />
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card danger">
          <el-statistic title="失败次数" :value="stats.failed_runs" />
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card">
          <el-statistic title="用例通过率" :value="stats.pass_rate" suffix="%" />
        </el-card>
      </el-col>
    </el-row>

    <!-- 测试结果列表 -->
    <el-card shadow="hover">
      <template #header>
        <div class="card-header">
          <span>测试结果</span>
          <el-button type="primary" @click="fetchTests">刷新</el-button>
        </div>
      </template>
      <el-table :data="tests" v-loading="loading" style="width: 100%">
        <el-table-column prop="name" label="名称" width="200" />
        <el-table-column prop="status" label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="row.status === 'success' ? 'success' : 'danger'">
              {{ row.status === 'success' ? '通过' : '失败' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="用例统计" width="200">
          <template #default="{ row }">
            <span class="passed">{{ row.passed }} 通过</span> /
            <span class="failed">{{ row.failed }} 失败</span> /
            <span class="skipped">{{ row.skipped }} 跳过</span>
          </template>
        </el-table-column>
        <el-table-column prop="duration" label="耗时" width="100">
          <template #default="{ row }">
            {{ row.duration }}秒
          </template>
        </el-table-column>
        <el-table-column label="通过率" width="150">
          <template #default="{ row }">
            <el-progress
              :percentage="row.total > 0 ? (row.passed / row.total * 100) : 0"
              :color="row.passed === row.total ? '#67C23A' : '#E6A23C'"
            />
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="时间" width="180">
          <template #default="{ row }">
            {{ formatTime(row.created_at) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="100">
          <template #default="{ row }">
            <el-button size="small" @click="showDetail(row)">详情</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <!-- 详情对话框 -->
    <el-dialog v-model="showDetailDialog" title="测试详情" width="700px">
      <div v-if="selectedTest">
        <el-descriptions :column="2" border>
          <el-descriptions-item label="名称">{{ selectedTest.name }}</el-descriptions-item>
          <el-descriptions-item label="状态">
            <el-tag :type="selectedTest.status === 'success' ? 'success' : 'danger'">
              {{ selectedTest.status === 'success' ? '通过' : '失败' }}
            </el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="总数">{{ selectedTest.total }}</el-descriptions-item>
          <el-descriptions-item label="通过">{{ selectedTest.passed }}</el-descriptions-item>
          <el-descriptions-item label="失败">{{ selectedTest.failed }}</el-descriptions-item>
          <el-descriptions-item label="跳过">{{ selectedTest.skipped }}</el-descriptions-item>
        </el-descriptions>

        <h4 style="margin-top: 20px;">失败用例</h4>
        <el-table :data="failedCases" style="width: 100%; margin-top: 10px;">
          <el-table-column prop="name" label="用例名" />
          <el-table-column prop="duration" label="耗时(ms)" width="100" />
          <el-table-column prop="error" label="错误信息">
            <template #default="{ row }">
              <span class="error-msg">{{ row.error }}</span>
            </template>
          </el-table-column>
        </el-table>
      </div>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { getTestResults, getTestStats } from '@/api/tests'

const tests = ref<any[]>([])
const loading = ref(false)
const filterStatus = ref('')
const showDetailDialog = ref(false)
const selectedTest = ref<any>(null)

const stats = ref({
  total_runs: 0,
  passed_runs: 0,
  failed_runs: 0,
  total_cases: 0,
  passed_cases: 0,
  failed_cases: 0,
  pass_rate: 0
})

const failedCases = computed(() => {
  if (!selectedTest.value) return []
  try {
    return JSON.parse(selectedTest.value.details)
  } catch {
    return []
  }
})

const formatTime = (time: string) => {
  return new Date(time).toLocaleString('zh-CN')
}

const fetchTests = async () => {
  loading.value = true
  try {
    tests.value = await getTestResults(filterStatus.value || undefined)
  } finally {
    loading.value = false
  }
}

const fetchStats = async () => {
  const res = await getTestStats()
  stats.value = res
}

const showDetail = (test: any) => {
  selectedTest.value = test
  showDetailDialog.value = true
}

onMounted(() => {
  fetchTests()
  fetchStats()
})
</script>

<style scoped>
.filter-card {
  margin-bottom: 20px;
}

.stats-row {
  margin-bottom: 20px;
}

.stat-card {
  text-align: center;
}

.stat-card.success :deep(.el-statistic__number) {
  color: #67C23A;
}

.stat-card.danger :deep(.el-statistic__number) {
  color: #F56C6C;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.passed { color: #67C23A; }
.failed { color: #F56C6C; }
.skipped { color: #909399; }

.error-msg {
  color: #F56C6C;
  font-size: 12px;
}
</style>