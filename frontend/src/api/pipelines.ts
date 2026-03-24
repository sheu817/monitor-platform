import api from './index'

// 获取流水线列表
export const getPipelines = (status?: string) =>
  api.get('/pipelines/', { params: { status } })

// 获取单个流水线
export const getPipeline = (id: number) => api.get(`/pipelines/${id}`)

// 获取流水线统计
export const getPipelineStats = () => api.get('/pipelines/stats/summary')

// 创建流水线
export const createPipeline = (data: { name: string; branch?: string; trigger_user?: string }) =>
  api.post('/pipelines/', data)

// 删除流水线
export const deletePipeline = (id: number) => api.delete(`/pipelines/${id}`)