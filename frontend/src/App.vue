<template>
  <el-config-provider :locale="zhCn">
    <el-container class="app-container">
      <!-- 侧边栏 -->
      <el-aside width="220px" class="app-aside">
        <div class="logo">
          <el-icon :size="28"><Monitor /></el-icon>
          <span>监控平台</span>
        </div>
        <el-menu
          :default-active="currentRoute"
          router
          background-color="#1d1e1f"
          text-color="#bfcbd9"
          active-text-color="#409EFF"
        >
          <el-menu-item index="/">
            <el-icon><Odometer /></el-icon>
            <span>概览</span>
          </el-menu-item>
          <el-menu-item index="/machines">
            <el-icon><Monitor /></el-icon>
            <span>机器监控</span>
          </el-menu-item>
          <el-menu-item index="/pipelines">
            <el-icon><Connection /></el-icon>
            <span>流水线监控</span>
          </el-menu-item>
          <el-menu-item index="/tests">
            <el-icon><DocumentChecked /></el-icon>
            <span>测试结果</span>
          </el-menu-item>
          <el-menu-item index="/alerts">
            <el-icon><Bell /></el-icon>
            <span>告警中心</span>
          </el-menu-item>
        </el-menu>
      </el-aside>

      <!-- 主内容区 -->
      <el-container>
        <el-header class="app-header">
          <div class="header-right">
            <el-badge :value="unreadAlerts" :hidden="unreadAlerts === 0" class="alert-badge">
              <el-button :icon="Bell" circle @click="$router.push('/alerts')" />
            </el-badge>
          </div>
        </el-header>
        <el-main class="app-main">
          <router-view />
        </el-main>
      </el-container>
    </el-container>
  </el-config-provider>
</template>

<script setup lang="ts">
import { computed, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import zhCn from 'element-plus/es/locale/lang/zh-cn'
import { Monitor, Odometer, Connection, DocumentChecked, Bell } from '@element-plus/icons-vue'
import { useAlertStore } from '@/stores/alert'

const route = useRoute()
const alertStore = useAlertStore()

const currentRoute = computed(() => route.path)
const unreadAlerts = computed(() => alertStore.unreadCount)

onMounted(() => {
  alertStore.fetchAlerts()
})
</script>

<style>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

html, body, #app {
  height: 100%;
}

.app-container {
  height: 100%;
}

.app-aside {
  background-color: #1d1e1f;
}

.logo {
  height: 60px;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 10px;
  color: #fff;
  font-size: 18px;
  font-weight: bold;
  border-bottom: 1px solid #333;
}

.app-header {
  background: #fff;
  border-bottom: 1px solid #e6e6e6;
  display: flex;
  align-items: center;
  justify-content: flex-end;
  padding-right: 20px;
}

.header-right {
  display: flex;
  align-items: center;
  gap: 15px;
}

.app-main {
  background: #f5f7fa;
  padding: 20px;
}

.el-menu {
  border-right: none;
}
</style>