import api from "./index"

export function uploadDocument(file) {
  const form = new FormData()
  form.append("file", file)
  return api.post("/documents/upload", form, { headers: { "Content-Type": "multipart/form-data" } })
}

export function getDocumentList(skip = 0, limit = 50) {
  return api.get("/documents/list", { params: { skip, limit } })
}

export function getDocument(id) {
  return api.get("/documents/" + id)
}

export function deleteDocument(id) {
  return api.delete("/documents/" + id)
}