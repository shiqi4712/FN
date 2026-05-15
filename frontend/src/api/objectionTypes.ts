import request from './request'

export function getObjectionTypes(stage?: string) {
  return request.get('/objection-types', { params: { stage } })
}
