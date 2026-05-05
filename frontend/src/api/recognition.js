import api from "./index"

export function scanDocument(documentId) {
  return api.post("/recognition/scan", { document_id: documentId })
}

export function getScanResults(documentId) {
  return api.get(`/recognition/results/${documentId}`)
}

export function applyMasking(documentId, rules = null) {
  return api.post("/masking/apply", { document_id: documentId, mask_rules: rules })
}