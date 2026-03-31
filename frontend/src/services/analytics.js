import api from './api'

export const analyticsService = {
  kpis: () => api.get('/analytics/kpis/'),
  evolution: (params) => api.get('/analytics/evolution/', { params }),
  repartitionStatut: () => api.get('/analytics/repartition-statut/'),
  repartitionType: () => api.get('/analytics/repartition-type/'),
  repartitionRedacteur: () => api.get('/analytics/repartition-redacteur/'),
  volumeArchives: (params) => api.get('/analytics/volume-archives/', { params }),
  statsDossiers: (params) => api.get('/analytics/stats-dossiers/', { params }),
}