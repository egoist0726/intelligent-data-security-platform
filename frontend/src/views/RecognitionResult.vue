<template>
  <div>
    <el-page-header @back="goBack" style="margin-bottom:20px">
      <template #content><span style="font-size:18px">{{ result?.filename || '扫描详情' }}</span></template>
      <template #extra>
        <el-tag v-if="result?.overall_level" :type="lvlTag(result.overall_level)" size="large" effect="dark">
          整体: {{ result.overall_level }}
        </el-tag>
      </template>
    </el-page-header>
    <el-row :gutter="20" v-loading="loading">
      <el-col :span="16">
        <el-card header="敏感信息明细">
          <el-table :data="items" stripe>
            <el-table-column prop="block_index" label="#" width="50" />
            <el-table-column prop="text" label="原始文本" min-width="200" show-overflow-tooltip />
            <el-table-column prop="sensitive_type" label="类型" width="120" />
            <el-table-column prop="sensitive_level" label="等级" width="70">
              <template #default="r"><el-tag :type="lvlTag(r.row.sensitive_level)" size="small">{{ r.row.sensitive_level }}</el-tag></template>
            </el-table-column>
            <el-table-column prop="risk_score" label="风险" width="70" />
            <el-table-column prop="masked_text" label="脱敏后" min-width="180" show-overflow-tooltip />
            <el-table-column prop="reasoning" label="依据" min-width="150" show-overflow-tooltip />
          </el-table>
        </el-card>
      </el-col>
      <el-col :span="8">
        <el-card header="概览" style="margin-bottom:16px">
          <el-descriptions :column="1" border size="small">
            <el-descriptions-item label="文档">{{ result?.filename }}</el-descriptions-item>
            <el-descriptions-item label="扫描项总数">{{ items.length }}</el-descriptions-item>
            <el-descriptions-item label="敏感项数">{{ sensitiveCount }}</el-descriptions-item>
            <el-descriptions-item label="最高等级"><el-tag :type="lvlTag(result?.overall_level)">{{ result?.overall_level || '-' }}</el-tag></el-descriptions-item>
          </el-descriptions>
        </el-card>
        <el-card header="等级分布">
          <div v-for="lv in ['L4','L3','L2','L1']" :key="lv" style="margin-bottom:8px">
            <div style="display:flex;justify-content:space-between;margin-bottom:4px">
              <span>[{{ lv }}] {{ lvName[lv] }}</span><span>{{ levelCount[lv] || 0 }}</span>
            </div>
            <el-progress :percentage="pct(levelCount[lv]||0)" :color="lvColor[lv]" :stroke-width="16" />
          </div>
        </el-card>
        <el-card header="操作" style="margin-top:16px">
          <el-button type="primary" style="width:100%;margin-bottom:8px" @click="applyMask">应用脱敏</el-button>
          <el-button style="width:100%" @click="exportJSON">导出JSON</el-button>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>
<script setup>
import { ref, computed, onMounted } from "vue"
import { useRoute, useRouter } from "vue-router"
import { ElMessage } from "element-plus"
import { getScanResults, applyMasking } from "../api/recognition"
import { getDocument } from "../api/documents"
const route=useRoute();const router=useRouter()
const result=ref(null);const loading=ref(false)
const items=ref([])

const lvlTag=l=>({L1:'info',L2:'',L3:'warning',L4:'danger'}[l]||'info')
const lvColor={L1:'#13c2c2',L2:'#1890ff',L3:'#faad14',L4:'#f5222d'}
const lvName={L1:'公开',L2:'内部',L3:'敏感',L4:'机密'}

const sensitiveCount = computed(() => items.value.filter(i => i.sensitive_type).length)
const levelCount = computed(() => {
  const counts = {L1:0,L2:0,L3:0,L4:0}
  items.value.forEach(i => { if(i.sensitive_level && counts[i.sensitive_level] !== undefined) counts[i.sensitive_level]++ })
  return counts
})

function goBack(){router.push('/upload')}
function pct(c){const t=sensitiveCount.value||1;return Math.round(c/t*100)}

async function loadData(){
  loading.value=true
  try{
    const[docRes,scanRes]=await Promise.all([getDocument(route.params.id),getScanResults(route.params.id)])
    result.value=docRes.data
    items.value=scanRes.data.items || []
  }catch(e){ElMessage.error('加载失败')}
  finally{loading.value=false}
}
async function applyMask(){try{await applyMasking(route.params.id);ElMessage.success('已应用');loadData()}catch(e){ElMessage.error('脱敏失败')}}
function exportJSON(){const b=new Blob([JSON.stringify({...result.value,items:items.value},null,2)],{type:'application/json'});const a=document.createElement('a');a.href=URL.createObjectURL(b);a.download='result.json';a.click()}
onMounted(loadData)
</script>