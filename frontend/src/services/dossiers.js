import api from './api'

export const dossiersService = {
  list: (params) => api.get('/dossiers/', { params }),
  get: (id) => api.get(`/dossiers/${id}/`),
  create: (data) => api.post('/dossiers/', data),
  update: (id, data) => api.patch(`/dossiers/${id}/`, data),
  delete: (id) => api.delete(`/dossiers/${id}/`),
}