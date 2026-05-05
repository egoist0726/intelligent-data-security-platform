<template>
  <div>
    <el-row :gutter="20" style="margin-bottom: 20px">
      <el-col :span="6" v-for="stat in statsCards" :key="stat.label">
        <el-card shadow="hover">
          <div style="display: flex; align-items: center; justify-content: space-between">
            <div>
              <p style="color: #8c8c8c; font-size: 14px">{{ stat.label }}</p>
              <h2 style="margin: 8px 0; font-size: 28px">{{ stat.value }}</h2>
            </div>
            <el-icon :size="40" :color="stat.color"><component :is="stat.icon" /></el-icon>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20">
      <el-col :span="12">
        <el-card header="安全等级分布">
          <div style="height: 300px" ref="levelChartRef"></div>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card header="敏感类型分布">
          <div style="height: 300px" ref="typeChartRef"></div>
        </el-card>
      </el-col>
    </el-row>

    <el-card header="最近扫描记录" style="margin-top: 20px">
      <el-table :data="recentScans" stripe>
        <el-table-column prop="filename" label="文件名" min-width="200" />
        <el-table-column prop="status" label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="row.status === 'completed' ? 'success' : row.status === 'failed' ? 'danger' : 'warning'">
              {{ row.status === 'completed' ? '已完成' : row.status === 'failed' ? '失败' : '处理中' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="overall_level" label="安全等级" width="100">
          <template #default="{ row }">
            <el-tag v-if="row.overall_level" :type="levelTagType(row.overall_level)">{{ row.overall_level }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="时间" width="180" />
        <el-table-column label="操作" width="100">
          <template #default="{ row }">
            <el-button type="primary" size="small" @click="$router.push('/result/' + row.id)">查看</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from "vue"
import { getDashboardStats } from "../api/dashboard"
import * as echarts from "echarts"

const statsCards = ref([
  { label: "文档总数", value: 0, icon: "Document", color: "#1890ff" },
  { label: "扫描次数", value: 0, icon: "Search", color: "#52c41a" },
  { label: "高危文档(L4)", value: 0, icon: "WarningFilled", color: "#f5222d" },
  { label: "安全文档(L1)", value: 0, icon: "CircleCheckFilled", color: "#13c2c2" },
])

const recentScans = ref([])
const levelChartRef = ref(null)
const typeChartRef = ref(null)

function levelTagType(level) {
  return { L1: 'info', L2: '', L3: 'warning', L4: 'danger' }[level] || 'info'
}

onMounted(async () => {
  try {
    const { data } = await getDashboardStats()
    statsCards.value[0].value = data.total_documents
    statsCards.value[1].value = data.total_scans
    statsCards.value[2].value = data.level_distribution?.L4 || 0
    statsCards.value[3].value = data.level_distribution?.L1 || 0
    recentScans.value = data.recent_scans || []

    // 等级分布饼图
    if (levelChartRef.value) {
      const chart = echarts.init(levelChartRef.value)
      chart.setOption({
        tooltip: { trigger: 'item' },
        series: [{
          type: 'pie', radius: ['40%', '70%'],
          data: [
            { value: data.level_distribution?.L1 || 0, name: 'L1 公开', itemStyle: { color: '#13c2c2' } },
            { value: data.level_distribution?.L2 || 0, name: 'L2 内部', itemStyle: { color: '#1890ff' } },
            { value: data.level_distribution?.L3 || 0, name: 'L3 敏感', itemStyle: { color: '#faad14' } },
            { value: data.level_distribution?.L4 || 0, name: 'L4 机密', itemStyle: { color: '#f5222d' } },
          ],
          label: { formatter: '{b}: {c}' }
        }]
      })
    }

    // 类型分布柱状图
    if (typeChartRef.value) {
      const chart = echarts.init(typeChartRef.value)
      const typeData = data.sensitive_type_distribution || {}
      chart.setOption({
        tooltip: { trigger: 'axis' },
        xAxis: { type: 'category', data: Object.keys(typeData), axisLabel: { rotate: 30 } },
        yAxis: { type: 'value' },
        series: [{ type: 'bar', data: Object.values(typeData), itemStyle: { color: '#1890ff' } }]
      })
    }
  } catch (e) {
    console.error(e)
  }
})
</script>