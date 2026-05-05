import api from "./index"

export function getDashboardStats() {
  return api.get("/dashboard/stats")
}

export function getAuditLogs(params = {}) {
  return api.get("/audit/logs", { params })
}