import { createRouter, createWebHistory } from 'vue-router'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: '/',
      name: 'Dashboard',
      component: () => import('@/views/Dashboard.vue')
    },
    {
      path: '/machines',
      name: 'Machines',
      component: () => import('@/views/machine/index.vue')
    },
    {
      path: '/pipelines',
      name: 'Pipelines',
      component: () => import('@/views/pipeline/index.vue')
    },
    {
      path: '/tests',
      name: 'Tests',
      component: () => import('@/views/test/index.vue')
    },
    {
      path: '/alerts',
      name: 'Alerts',
      component: () => import('@/views/Alerts.vue')
    }
  ]
})

export default router