<template>
  <div>
    <el-card style="margin-bottom: 20px">
      <template #header><span style="font-weight: 600">文档上传与扫描</span></template>
      <el-upload drag :auto-upload="false" :on-change="handleFileChange" :limit="1" accept=".pdf,.png,.jpg,.jpeg,.bmp,.tiff">
        <el-icon :size="60" color="#1890ff"><UploadFilled /></el-icon>
        <div style="margin-top: 16px">
          <p style="font-size: 16px; color: #333">拖拽文件或<em style="color: #1890ff">点击上传</em></p>
          <p style="font-size: 12px; color: #999">支持 PDF/PNG/JPG 格式，最大 50MB</p>
        </div>
      </el-upload>
      <div v-if="selectedFile" style="margin-top: 16px">
        <el-tag>{{ selectedFile.name }}</el-tag>
        <el-button type="primary" @click="uploadAndScan" :loading="scanning" style="margin-left: 12px">{{ scanning ? "扫描中..." : "开始扫描" }}</el-button>
      </div>
    </el-card>
    <el-card v-if="scanResult" style="margin-bottom: 20px">
      <template #header><span>扫描完成: {{ scanResult.filename }}</span></template>
      <p>敏感信息: {{ scanResult.summary?.sensitive_count || 0 }} 处</p>
      <el-table :data="scanResult.sensitive_items" stripe>
        <el-table-column prop="text" label="文本" />
        <el-table-column prop="sensitive_type" label="类型" width="120" />
        <el-table-column prop="sensitive_level" label="等级" width="80" />
        <el-table-column prop="masked_text" label="脱敏后" />
      </el-table>
    </el-card>
    <el-card>
      <template #header>历史文档</template>
      <el-table :data="documents" stripe v-loading="loading">
        <el-table-column prop="filename" label="文件名" min-width="200" />
        <el-table-column prop="status" label="状态" width="100" />
        <el-table-column label="操作" width="200">
          <template #default="r">
            <el-button type="primary" size="small" @click="goDetail(r.row.id)">详情</el-button>
            <el-button v-if="r.row.status === 'pending'" type="success" size="small" @click="scanExisting(r.row.id)">扫描</el-button>
            <el-button type="danger" size="small" @click="delDoc(r.row.id)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
  </div>
</template>
<script setup>
import { ref, onMounted } from "vue"
import { useRouter } from "vue-router"
import { ElMessage, ElMessageBox } from "element-plus"
import { uploadDocument, getDocumentList, deleteDocument } from "../api/documents"
import { scanDocument } from "../api/recognition"
const router = useRouter()
const selectedFile = ref(null)
const scanning = ref(false)
const scanResult = ref(null)
const documents = ref([])
const loading = ref(false)
function handleFileChange(f) { selectedFile.value = f.raw }
function goDetail(id) { router.push("/result/" + id) }
async function uploadAndScan() {
  if (!selectedFile.value) { ElMessage.warning("请选择文件"); return }
  scanning.value = true
  try {
    const up = await uploadDocument(selectedFile.value)
    const sc = await scanDocument(up.data.id)
    scanResult.value = sc.data
    ElMessage.success("扫描完成")
    selectedFile.value = null
    loadDocs()
  } catch(e) { ElMessage.error("扫描失败") }
  finally { scanning.value = false }
}
async function scanExisting(id) {
  scanning.value = true
  try { const r = await scanDocument(id); scanResult.value = r.data; loadDocs() } catch{}
  finally { scanning.value = false }
}
async function delDoc(id) {
  try { await ElMessageBox.confirm("确认删除?","提示",{type:"warning"}); await deleteDocument(id); loadDocs() } catch{}
}
async function loadDocs() {
  loading.value = true
  try { const r = await getDocumentList(0,50); documents.value = r.data.items }
  finally { loading.value = false }
}
onMounted(loadDocs)
</script>