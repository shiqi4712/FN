import request from './request'

export function recognizeObjection(data: { stage: string; description: string }) {
  return request.post('/ai/recognize', data)
}

export function recommendScripts(data: { stage: string; objection_type_id: number; emotion: string; campus?: string }) {
  return request.post('/ai/recommend', data)
}
