import api from './api'

export const mouvementsService = {
  list: (params) => api.get('/mouvements/', { params }),
  get: (id) => api.get(`/mouvements/${id}/`),
  create: (data) => api.post('/mouvements/', data),
}