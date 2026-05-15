import request from './request'

export function getHotObjections(days?: number) {
  return request.get('/dashboard/hot', { params: { days } })
}

export function getScriptRank(params?: any) {
  return request.get('/dashboard/script-rank', { params })
}

export function getCampusReport(campus?: string) {
  return request.get('/dashboard/campus-report', { params: { campus } })
}
