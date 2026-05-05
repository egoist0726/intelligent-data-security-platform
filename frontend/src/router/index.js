import { createRouter, createWebHistory } from "vue-router"

const routes = [
  {
    path: "/",
    component: () => import("../components/AppLayout.vue"),
    redirect: "/dashboard",
    children: [
      { path: "dashboard", name: "Dashboard", component: () => import("../views/Dashboard.vue"), meta: { title: "仪表盘" } },
      { path: "upload", name: "Upload", component: () => import("../views/DocumentUpload.vue"), meta: { title: "文档上传" } },
      { path: "result/:id", name: "Result", component: () => import("../views/RecognitionResult.vue"), meta: { title: "识别结果" } },
      { path: "audit", name: "Audit", component: () => import("../views/AuditLog.vue"), meta: { title: "审计日志" } },
      { path: "settings", name: "Settings", component: () => import("../views/Settings.vue"), meta: { title: "系统设置" } },
    ]
  }
]

const router = createRouter({ history: createWebHistory(), routes })
export default router