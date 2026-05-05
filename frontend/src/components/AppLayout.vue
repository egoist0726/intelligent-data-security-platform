<template>
  <el-container style="min-height: 100vh">
    <el-aside width="220px" style="background: #001529">
      <div style="padding: 20px; text-align: center; border-bottom: 1px solid #002140">
        <h2 style="color: #fff; font-size: 16px; margin: 0">智能数据安全治理平台</h2>
        <p style="color: #8c8c8c; font-size: 12px; margin: 5px 0 0">Data Security Governance</p>
      </div>
      <el-menu :default-active="activeMenu" background-color="#001529" text-color="#ffffffb3" active-text-color="#1890ff" router>
        <el-menu-item index="/dashboard">
          <el-icon><DataAnalysis /></el-icon><span>仪表盘</span>
        </el-menu-item>
        <el-menu-item index="/upload">
          <el-icon><Upload /></el-icon><span>文档扫描</span>
        </el-menu-item>
        <el-menu-item index="/audit">
          <el-icon><Document /></el-icon><span>审计日志</span>
        </el-menu-item>
        <el-menu-item index="/settings">
          <el-icon><Setting /></el-icon><span>系统设置</span>
        </el-menu-item>
      </el-menu>
    </el-aside>
    <el-container>
      <el-header style="background: #fff; padding: 0 24px; display: flex; align-items: center; justify-content: space-between; box-shadow: 0 1px 4px rgba(0,0,0,0.08)">
        <span style="font-size: 18px; font-weight: 500">{{ $route.meta.title }}</span>
        <el-tag type="success" effect="dark">系统运行中</el-tag>
      </el-header>
      <el-main style="padding: 24px">
        <router-view />
      </el-main>
    </el-container>
  </el-container>
</template>

<script setup>
import { computed } from "vue"
import { useRoute } from "vue-router"
const route = useRoute()
const activeMenu = computed(() => route.path)
</script>