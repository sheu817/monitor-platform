import api from './index'

// 获取告警列表
export const getAlerts = (params?: { is_read?: boolean; level?: string }) =>
  api.get('/alerts/', { params })

// 标记告警已读
export const markAlertRead = (id: number) => api.put(`/alerts/${id}/read`)

// 解决告警
export const resolveAlert = (id: number) => api.put(`/alerts/${id}/resolve`)

// 标记所有告警已读
export const markAllRead = () => api.put('/alerts/read-all')

// 获取告警规则
export const getAlertRules = () => api.get('/alerts/rules')

// 创建告警规则
export const createAlertRule = (data: {
  name: string
  type: string
  threshold: number
  enabled?: boolean
}) => api.post('/alerts/rules', data)

// 更新告警规则
export const updateAlertRule = (id: number, enabled: boolean) =>
  api.put(`/alerts/rules/${id}`, null, { params: { enabled } })

// 删除告警规则
export const deleteAlertRule = (id: number) => api.delete(`/alerts/rules/${id}`)

// 获取统计信息
export const getStats = () => api.get('/alerts/stats')