import api from './api'

export const authService = {
  login: (credentials) => api.post('/auth/login/', credentials),
  logout: (refresh) => api.post('/auth/logout/', { refresh }),
  me: () => api.get('/auth/users/me/'),
  changePassword: (data) => api.post('/auth/users/change_password/', data),
}