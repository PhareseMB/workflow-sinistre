import api from './api'

export const administrationService = {
  users: {
    list: (params) => api.get('/administration/users/', { params }),
    create: (data) => api.post('/administration/users/', data),
    update: (id, data) => api.patch(`/administration/users/${id}/`, data),
    toggleActive: (id) => api.post(`/administration/users/${id}/toggle_active/`),
    resetPassword: (id, data) => api.post(`/administration/users/${id}/reset_password/`, data),
    changeRole: (id, data) => api.patch(`/administration/users/${id}/change_role/`, data),
  },
  parametres: {
    get: () => api.get('/administration/parametres/'),
    update: (data) => api.patch('/administration/parametres/', data),
  },
  stats: () => api.get('/administration/stats/'),
  exportLogs: () => api.get('/administration/export-logs/', { responseType: 'blob' }),
  loginHistory: () => api.get('/administration/login-history/'),
}