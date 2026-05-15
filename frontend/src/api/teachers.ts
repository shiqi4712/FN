import request from './request'

export function getTeachers(params?: any) {
  return request.get('/admin/teachers', { params })
}

export function createTeacher(data: FormData) {
  return request.post('/admin/teachers', data)
}

export function bulkImportTeachers(data: FormData) {
  return request.post('/admin/teachers/bulk-import', data, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })
}

export function resetPassword(teacherId: number, newPassword: string) {
  const form = new FormData()
  form.append('new_password', newPassword)
  return request.post(`/admin/teachers/${teacherId}/reset-password`, form)
}
