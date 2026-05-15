import request from './request'

export function getScripts(params?: any) {
  return request.get('/scripts', { params })
}

export function createScript(data: FormData) {
  return request.post('/scripts', data)
}

export function updateScript(id: number, data: FormData) {
  return request.put(`/scripts/${id}`, data)
}

export function deleteScript(id: number) {
  return request.delete(`/scripts/${id}`)
}

export function bulkImportScripts(data: FormData) {
  return request.post('/scripts/bulk-import', data, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })
}
