<template>
  <div>
    <el-card header="知识库管理" style="margin-bottom:20px">
      <el-alert title="知识库包含7类敏感信息定义、4级分级规则(GB/T 35273-2020)、5种脱敏方法，通过ChromaDB向量化存储" type="info" :closable="false" style="margin-bottom:16px" />
      <el-descriptions :column="2" border>
        <el-descriptions-item label="敏感类型">7 类</el-descriptions-item>
        <el-descriptions-item label="安全等级">L1-L4 四级</el-descriptions-item>
        <el-descriptions-item label="知识条目">15 条结构规则</el-descriptions-item>
        <el-descriptions-item label="分级标准">GB/T 35273-2020</el-descriptions-item>
        <el-descriptions-item label="脱敏方法">5 种策略</el-descriptions-item>
        <el-descriptions-item label="向量模型">bge-small-zh-v1.5</el-descriptions-item>
      </el-descriptions>
    </el-card>
    <el-card header="系统配置" style="margin-bottom:20px">
      <el-descriptions :column="2" border>
        <el-descriptions-item label="LLM 模型">qwen2.5:7b (Ollama)</el-descriptions-item>
        <el-descriptions-item label="LLM 地址">localhost:11434</el-descriptions-item>
        <el-descriptions-item label="OCR 引擎">PaddleOCR PP-OCRv4</el-descriptions-item>
        <el-descriptions-item label="向量数据库">ChromaDB</el-descriptions-item>
        <el-descriptions-item label="后端框架">FastAPI (Python)</el-descriptions-item>
        <el-descriptions-item label="数据库">SQLite</el-descriptions-item>
      </el-descriptions>
    </el-card>
    <el-card header="系统信息">
      <el-descriptions :column="2" border>
        <el-descriptions-item label="系统名称">智能数据安全治理平台</el-descriptions-item>
        <el-descriptions-item label="版本">1.0.0</el-descriptions-item>
        <el-descriptions-item label="技术路线">OCR + LLM + RAG</el-descriptions-item>
        <el-descriptions-item label="毕业设计">浙江理工大学</el-descriptions-item>
      </el-descriptions>
    </el-card>
  </div>
</template>