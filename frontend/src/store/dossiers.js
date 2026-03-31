import { defineStore } from 'pinia'
import { dossiersService } from '@/services/dossiers'

export const useDossiersStore = defineStore('dossiers', {
  state: () => ({
    dossiers: [],
    currentDossier: null,
    loading: false,
    pagination: { count: 0, total_pages: 1, current_page: 1 },
    filters: {},
  }),
  actions: {
    async fetchDossiers(params = {}) {
      this.loading = true
      try {
        const { data } = await dossiersService.list({ ...this.filters, ...params })
        this.dossiers = data.results
        this.pagination = { count: data.count, total_pages: data.total_pages, current_page: data.current_page }
      } finally {
        this.loading = false
      }
    },
    async fetchDossier(id) {
      const { data } = await dossiersService.get(id)
      this.currentDossier = data
      return data
    },
    async createDossier(payload) {
      const { data } = await dossiersService.create(payload)
      return data
    },
    async updateDossier(id, payload) {
      const { data } = await dossiersService.update(id, payload)
      return data
    },
    setFilters(filters) {
      this.filters = filters
    }
  }
})