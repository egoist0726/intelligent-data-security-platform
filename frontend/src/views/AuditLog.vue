<template>
  <div>
    <el-card>
      <template #header>
        <div style="display:flex;justify-content:space-between;align-items:center">
          <span style="font-weight:600">审计日志</span>
          <div>
            <el-select v-model="act" placeholder="操作" clearable style="width:130px;margin-right:12px" @change="load">
              <el-option label="上传" value="UPLOAD" /><el-option label="扫描" value="SCAN" />
              <el-option label="脱敏" value="MASK" /><el-option label="删除" value="DELETE" />
            </el-select>
            <el-button @click="load">刷新</el-button>
          </div>
        </div>
      </template>
      <el-table :data="logs" stripe v-loading="loading">
        <el-table-column prop="created_at" label="时间" width="180" />
        <el-table-column prop="action" label="操作" width="100" />
        <el-table-column prop="detail" label="详情" min-width="350" show-overflow-tooltip />
        <el-table-column prop="operator" label="操作者" width="100" />
        <el-table-column prop="document_id" label="文档ID" width="120" show-overflow-tooltip />
      </el-table>
      <div style="margin-top:16px;text-align:right">
        <el-pagination v-model:current-page="page" :page-size="50" :total="total" layout="total,prev,pager,next" @current-change="load" />
      </div>
    </el-card>
  </div>
</template>
<script setup>
import { ref, onMounted } from "vue"
import { getAuditLogs } from "../api/dashboard"
const logs=ref([]);const loading=ref(false);const total=ref(0);const page=ref(1);const act=ref("")
async function load(){
  loading.value=true
  try{const p={skip:(page.value-1)*50,limit:50};if(act.value)p.action=act.value;const{data}=await getAuditLogs(p);logs.value=data.items;total.value=data.total}
  finally{loading.value=false}
}
onMounted(load)
</script>