import api from './index'

// 获取机器列表
export const getMachines = () => api.get('/machines/')

// 获取单个机器
export const getMachine = (id: number) => api.get(`/machines/${id}`)

// 获取机器历史指标
export const getMachineMetrics = (id: number, hours: number = 24) =>
  api.get(`/machines/${id}/metrics?hours=${hours}`)

// 创建机器
export const createMachine = (data: { name: string; ip: string }) =>
  api.post('/machines/', data)

// 删除机器
export const deleteMachine = (id: number) => api.delete(`/machines/${id}`)