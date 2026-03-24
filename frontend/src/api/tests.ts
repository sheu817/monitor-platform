import api from './index'

// 获取测试结果列表
export const getTestResults = (status?: string) =>
  api.get('/tests/', { params: { status } })

// 获取单个测试结果
export const getTestResult = (id: number) => api.get(`/tests/${id}`)

// 获取测试统计
export const getTestStats = () => api.get('/tests/stats/summary')

// 删除测试结果
export const deleteTestResult = (id: number) => api.delete(`/tests/${id}`)