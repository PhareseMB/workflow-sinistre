<template>
  <div class="analytics-page">
    <div class="page-header">
      <h2 class="page-title">Analytics & Rapports</h2>
    </div>

    <div class="filters-card">
      <el-date-picker v-model="dateRange" type="daterange" range-separator="au"
        start-placeholder="Début" end-placeholder="Fin" value-format="YYYY-MM-DD"
        @change="fetchAll" style="width:300px" />
      <el-select v-model="filterType" placeholder="Type sinistre" clearable @change="fetchAll" style="width:200px">
        <el-option v-for="t in types" :key="t" :label="t" :value="t" />
      </el-select>
    </div>

    <div class="charts-grid">
      <div class="chart-card">
        <h3 class="chart-title">Répartition par statut</h3>
        <div v-for="item in statutData" :key="item.statut" class="bar-row">
          <span class="bar-label">{{ statutLabels[item.statut] || item.statut }}</span>
          <div class="bar-wrap"><div class="bar" :style="{ width: pct(item.count, maxStatut) + '%', background: statutColors[item.statut] }"></div></div>
          <span class="bar-count">{{ item.count }}</span>
        </div>
      </div>

      <div class="chart-card">
        <h3 class="chart-title">Par type de sinistre</h3>
        <div v-for="(item, idx) in typeData" :key="item.type_sinistre" class="type-row">
          <div class="type-dot" :style="{ background: colors[idx % colors.length] }"></div>
          <span class="type-name">{{ item.type_sinistre }}</span>
          <span class="type-count">{{ item.count }}</span>
          <div class="type-bar-wrap">
            <div class="type-bar" :style="{ width: pct(item.count, maxType) + '%', background: colors[idx % colors.length] }"></div>
          </div>
        </div>
      </div>

      <div class="chart-card full-width">
        <h3 class="chart-title">Évolution mensuelle des dossiers</h3>
        <div class="evolution-chart">
          <div v-for="item in evolutionData" :key="item.mois" class="evo-col">
            <div class="evo-bar-wrap">
              <div class="evo-bar" :style="{ height: pct(item.count, maxEvolution) + '%' }"></div>
            </div>
            <div class="evo-label">{{ formatMonth(item.mois) }}</div>
            <div class="evo-val">{{ item.count }}</div>
          </div>
        </div>
      </div>

      <div class="chart-card">
        <h3 class="chart-title">Top rédacteurs</h3>
        <div v-for="(item, idx) in redacteurData" :key="idx" class="redac-row">
          <div class="redac-rank">{{ idx + 1 }}</div>
          <span class="redac-name">{{ item.created_by__first_name }} {{ item.created_by__last_name }}</span>
          <el-tag size="small">{{ item.count }} dossiers</el-tag>
        </div>
      </div>

      <div class="chart-card">
        <h3 class="chart-title">Volume mouvements (30 derniers jours)</h3>
        <div v-for="item in volumeData.slice(0,10)" :key="item.jour" class="vol-row">
          <span class="vol-date">{{ item.jour }}</span>
          <el-tag :type="item.type_mouvement === 'sortie' ? 'warning' : 'success'" size="small">
            {{ item.type_mouvement }}
          </el-tag>
          <div class="bar-wrap" style="flex:1;margin-left:8px">
            <div class="bar" :style="{ width: pct(item.count, maxVolume) + '%', background: item.type_mouvement === 'sortie' ? '#f59e0b' : '#10b981' }"></div>
          </div>
          <span class="bar-count">{{ item.count }}</span>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { analyticsService } from '@/services/analytics'

const dateRange = ref(null)
const filterType = ref('')
const statutData = ref([])
const typeData = ref([])
const evolutionData = ref([])
const redacteurData = ref([])
const volumeData = ref([])
const types = ['Incendie', 'Inondation', 'Vol', 'Accident', 'Dégâts des eaux', 'Catastrophe naturelle']
const colors = ['#6366f1','#3b82f6','#10b981','#f59e0b','#ef4444','#8b5cf6']
const statutLabels = { en_attente: 'En attente', en_cours: 'En cours', en_circulation: 'En circulation', en_retard: 'En retard', cloture: 'Clôturé', archive: 'Archivé' }
const statutColors = { en_attente: '#94a3b8', en_cours: '#3b82f6', en_circulation: '#f59e0b', en_retard: '#ef4444', cloture: '#10b981', archive: '#6366f1' }

const maxStatut = computed(() => Math.max(...statutData.value.map(s => s.count), 1))
const maxType = computed(() => Math.max(...typeData.value.map(t => t.count), 1))
const maxEvolution = computed(() => Math.max(...evolutionData.value.map(e => e.count), 1))
const maxVolume = computed(() => Math.max(...volumeData.value.map(v => v.count), 1))

function pct(val, max) { return Math.round((val / max) * 100) }
function formatMonth(d) { if (!d) return ''; const dt = new Date(d); return dt.toLocaleDateString('fr-FR', { month: 'short', year: '2-digit' }) }

async function fetchAll() {
  const params = {}
  if (dateRange.value) { params.date_debut = dateRange.value[0]; params.date_fin = dateRange.value[1] }
  if (filterType.value) params.type_sinistre = filterType.value

  const [s, t, evo, red, vol] = await Promise.all([
    analyticsService.repartitionStatut(),
    analyticsService.repartitionType(),
    analyticsService.evolution({ months: 12 }),
    analyticsService.repartitionRedacteur(),
    analyticsService.volumeArchives({ days: 30 }),
  ])
  statutData.value = s.data
  typeData.value = t.data
  evolutionData.value = evo.data.dossiers_par_mois || []
  redacteurData.value = red.data
  volumeData.value = vol.data
}

onMounted(fetchAll)
</script>

<style scoped>
.analytics-page { display: flex; flex-direction: column; gap: 20px; }
.page-header { display: flex; justify-content: space-between; align-items: center; }
.page-title { font-size: 20px; font-weight: 700; color: #1e1b4b; }
.filters-card { background: white; border-radius: 12px; padding: 16px; display: flex; gap: 12px; flex-wrap: wrap; box-shadow: 0 1px 3px rgba(0,0,0,0.07); }
.charts-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 20px; }
.chart-card { background: white; border-radius: 12px; padding: 24px; box-shadow: 0 1px 3px rgba(0,0,0,0.07); }
.chart-card.full-width { grid-column: 1/-1; }
.chart-title { font-size: 15px; font-weight: 700; color: #1e1b4b; margin-bottom: 20px; }
.bar-row, .type-row, .vol-row { display: flex; align-items: center; gap: 8px; margin-bottom: 10px; }
.bar-label { font-size: 12px; color: #6b7280; width: 110px; }
.bar-wrap { flex: 1; background: #f3f4f6; border-radius: 4px; height: 8px; }
.bar { height: 8px; border-radius: 4px; transition: width 0.5s; }
.bar-count { font-size: 12px; font-weight: 600; width: 30px; text-align: right; }
.type-dot { width: 10px; height: 10px; border-radius: 50%; flex-shrink: 0; }
.type-name { flex: 1; font-size: 13px; color: #374151; }
.type-count { font-size: 13px; font-weight: 600; width: 30px; }
.type-bar-wrap { width: 80px; background: #f3f4f6; border-radius: 4px; height: 6px; }
.type-bar { height: 6px; border-radius: 4px; }
.evolution-chart { display: flex; align-items: flex-end; gap: 8px; height: 200px; padding-bottom: 32px; position: relative; }
.evo-col { display: flex; flex-direction: column; align-items: center; flex: 1; height: 100%; }
.evo-bar-wrap { flex: 1; display: flex; align-items: flex-end; width: 100%; }
.evo-bar { width: 100%; background: #6366f1; border-radius: 4px 4px 0 0; transition: height 0.5s; min-height: 2px; }
.evo-label { font-size: 10px; color: #9ca3af; margin-top: 4px; }
.evo-val { font-size: 11px; font-weight: 600; color: #374151; }
.redac-row { display: flex; align-items: center; gap: 10px; margin-bottom: 10px; }
.redac-rank { width: 24px; height: 24px; border-radius: 50%; background: #eff6ff; color: #3b82f6; display: flex; align-items: center; justify-content: center; font-size: 12px; font-weight: 700; }
.redac-name { flex: 1; font-size: 14px; color: #374151; }
.vol-date { font-size: 12px; color: #6b7280; width: 80px; }
</style>
