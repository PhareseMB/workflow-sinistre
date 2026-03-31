import api from './api'

export const demandesService = {
  list: (params) => api.get('/demandes/', { params }),
  get: (id) => api.get(`/demandes/${id}/`),
  create: (data) => api.post('/demandes/', data),
  traiter: (id, data) => api.post(`/demandes/${id}/traiter/`, data),
}