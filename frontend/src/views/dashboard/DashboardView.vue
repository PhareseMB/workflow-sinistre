<template>
  <div class="dashboard">
    <div class="kpi-grid" v-loading="loading">
      <div class="kpi-card" v-for="kpi in kpiCards" :key="kpi.key">
        <div class="kpi-icon" :class="kpi.color"><component :is="kpi.icon" :size="24" /></div>
        <div class="kpi-info">
          <div class="kpi-value">{{ kpis[kpi.key] || 0 }}</div>
          <div class="kpi-label">{{ kpi.label }}</div>
        </div>
      </div>
    </div>
    <div class="dashboard-charts" v-if="auth.isAdmin">
      <div class="chart-card">
        <h3 class="chart-title">Répartition par statut</h3>
        <div v-for="item in statutData" :key="item.statut" class="stat-bar-row">
          <span class="stat-label">{{ statutLabels[item.statut] || item.statut }}</span>
          <div class="stat-bar-wrap"><div class="stat-bar" :style="{ width: getBarWidth(item.count) + '%', background: statutColors[item.statut] }"></div></div>
          <span class="stat-count">{{ item.count }}</span>
        </div>
      </div>
      <div class="chart-card">
        <h3 class="chart-title">Par type de sinistre</h3>
        <div v-for="(item, idx) in typeData" :key="item.type_sinistre" class="type-row">
          <span class="type-dot" :style="{ background: typeColors[idx % typeColors.length] }"></span>
          <span class="type-name">{{ item.type_sinistre }}</span>
          <el-tag size="small">{{ item.count }}</el-tag>
        </div>
      </div>
    </div>
    <div class="recent-section">
      <el-alert v-if="kpis.en_retard > 0" type="warning" show-icon :closable="false"
        :title="`${kpis.en_retard} dossier(s) en retard`" style="margin-bottom:16px" />
      <div class="quick-actions">
        <router-link to="/dossiers" class="quick-btn">Voir les dossiers</router-link>
        <router-link to="/demandes" class="quick-btn">Voir les demandes</router-link>
        <router-link v-if="auth.isArchive" to="/mouvements" class="quick-btn">Gérer les mouvements</router-link>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useAuthStore } from '@/store/auth'
import { analyticsService } from '@/services/analytics'
import { FileText, History, AlertTriangle, ClipboardList, Zap, Archive } from 'lucide-vue-next'

const auth = useAuthStore()
const loading = ref(false)
const kpis = ref({})
const statutData = ref([])
const typeData = ref([])

const kpiCards = [
  { key: 'total_dossiers', label: 'Total Dossiers', icon: FileText, color: 'blue' },
  { key: 'en_circulation', label: 'En Circulation', icon: History, color: 'orange' },
  { key: 'en_retard', label: 'En Retard', icon: AlertTriangle, color: 'red' },
  { key: 'demandes_en_attente', label: 'Demandes en attente', icon: ClipboardList, color: 'green' },
  { key: 'demandes_urgentes', label: 'Demandes urgentes', icon: Zap, color: 'purple' },
  { key: 'mouvements_ce_mois', label: 'Mouvements ce mois', icon: Archive, color: 'teal' },
]

const statutLabels = { en_attente: 'En attente', en_cours: 'En cours', en_circulation: 'En circulation', en_retard: 'En retard', cloture: 'Clôturé', archive: 'Archivé' }
const statutColors = { en_attente: '#94a3b8', en_cours: '#3b82f6', en_circulation: '#f59e0b', en_retard: '#ef4444', cloture: '#10b981', archive: '#6366f1' }
const typeColors = ['#6366f1','#3b82f6','#10b981','#f59e0b','#ef4444','#8b5cf6']
const maxStatut = computed(() => Math.max(...statutData.value.map(s => s.count), 1))
function getBarWidth(count) { return Math.round((count / maxStatut.value) * 100) }

onMounted(async () => {
  loading.value = true
  try {
    const { data } = await analyticsService.kpis()
    kpis.value = data
    if (auth.isAdmin) {
      const [s, t] = await Promise.all([analyticsService.repartitionStatut(), analyticsService.repartitionType()])
      statutData.value = s.data
      typeData.value = t.data
    }
  } finally { loading.value = false }
})
</script>

<style scoped>
.dashboard { display: flex; flex-direction: column; gap: 24px; }
.kpi-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(200px, 1fr)); gap: 16px; }
.kpi-card { background: white; border-radius: 12px; padding: 20px; display: flex; align-items: center; gap: 16px; box-shadow: 0 1px 3px rgba(0,0,0,0.07); }
.kpi-icon { width: 48px; height: 48px; border-radius: 10px; display: flex; align-items: center; justify-content: center; }
.kpi-icon.blue { background: #eff6ff; color: #3b82f6; } .kpi-icon.orange { background: #fff7ed; color: #f59e0b; }
.kpi-icon.red { background: #fef2f2; color: #ef4444; } .kpi-icon.green { background: #f0fdf4; color: #10b981; }
.kpi-icon.purple { background: #faf5ff; color: #8b5cf6; } .kpi-icon.teal { background: #f0fdfa; color: #14b8a6; }
.kpi-value { font-size: 28px; font-weight: 800; color: #1e1b4b; } .kpi-label { font-size: 13px; color: #6b7280; margin-top: 4px; }
.dashboard-charts { display: grid; grid-template-columns: 1fr 1fr; gap: 20px; }
.chart-card { background: white; border-radius: 12px; padding: 24px; box-shadow: 0 1px 3px rgba(0,0,0,0.07); }
.chart-title { font-size: 15px; font-weight: 700; color: #1e1b4b; margin-bottom: 16px; }
.stat-bar-row { display: flex; align-items: center; gap: 10px; margin-bottom: 10px; }
.stat-label { font-size: 12px; color: #6b7280; width: 110px; }
.stat-bar-wrap { flex: 1; background: #f3f4f6; border-radius: 4px; height: 10px; }
.stat-bar { height: 10px; border-radius: 4px; }
.stat-count { font-size: 12px; font-weight: 600; width: 30px; }
.type-row { display: flex; align-items: center; gap: 10px; margin-bottom: 10px; }
.type-dot { width: 12px; height: 12px; border-radius: 50%; } .type-name { flex: 1; font-size: 14px; }
.recent-section { background: white; border-radius: 12px; padding: 24px; box-shadow: 0 1px 3px rgba(0,0,0,0.07); }
.quick-actions { display: flex; gap: 12px; flex-wrap: wrap; }
.quick-btn { padding: 10px 20px; background: #eff6ff; color: #3b82f6; border-radius: 8px; text-decoration: none; font-size: 14px; font-weight: 500; }
.quick-btn:hover { background: #3b82f6; color: white; }
</style>
