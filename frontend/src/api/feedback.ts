import request from './request'

export function createFeedback(data: any) {
  return request.post('/feedback', data)
}

export function missingApplication(data: { stage: string; description: string }) {
  return request.post('/feedback/missing-application', data)
}
