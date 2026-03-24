import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { getAlerts, markAlertRead, markAllRead } from '@/api/alerts'

export const useAlertStore = defineStore('alert', () => {
  const alerts = ref<any[]>([])
  const loading = ref(false)

  const unreadCount = computed(() => alerts.value.filter(a => !a.is_read).length)

  async function fetchAlerts() {
    loading.value = true
    try {
      const res = await getAlerts()
      alerts.value = res
    } catch (e) {
      console.error('Failed to fetch alerts:', e)
    } finally {
      loading.value = false
    }
  }

  async function markAsRead(id: number) {
    await markAlertRead(id)
    const alert = alerts.value.find(a => a.id === id)
    if (alert) alert.is_read = true
  }

  async function markAllAsRead() {
    await markAllRead()
    alerts.value.forEach(a => a.is_read = true)
  }

  return {
    alerts,
    loading,
    unreadCount,
    fetchAlerts,
    markAsRead,
    markAllAsRead
  }
})