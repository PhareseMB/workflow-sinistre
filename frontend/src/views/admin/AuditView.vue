<template>
  <div class="audit-page">
    <div class="page-header">
      <h2 class="page-title">Audit Trail</h2>
    </div>
    <div class="filters-card">
      <el-input v-model="search" placeholder="Rechercher action, modèle..." clearable @change="fetchLogs" style="width:250px">
        <template #prefix><Search :size="16" /></template>
      </el-input>
      <el-select v-model="filterAction" placeholder="Action" clearable @change="fetchLogs" style="width:200px">
        <el-option v-for="a in actions" :key="a" :label="a" :value="a" />
      </el-select>
    </div>
    <div class="table-card">
      <el-table :data="logs" v-loading="loading" stripe size="small">
        <el-table-column label="Utilisateur" width="150">
          <template #default="{row}">{{ row.user_detail?.username || '-' }}</template>
        </el-table-column>
        <el-table-column prop="action" label="Action" width="200" />
        <el-table-column prop="model_concerne" label="Modèle" width="130" />
        <el-table-column prop="object_id" label="ID Objet" width="100" />
        <el-table-column prop="adresse_ip" label="IP" width="130" />
        <el-table-column label="Date" width="160">
          <template #default="{row}">{{ formatDate(row.timestamp) }}</template>
        </el-table-column>
        <el-table-column label="Détails">
          <template #default="{row}">
            <el-button size="small" link @click="showDetail(row)">Voir</el-button>
          </template>
        </el-table-column>
      </el-table>
      <div class="pagination">
        <el-pagination v-model:current-page="page" :page-size="20" :total="total"
          @current-change="fetchLogs" layout="total, prev, pager, next" />
      </div>
    </div>

    <el-dialog v-model="showDetailModal" title="Détail du log" width="600px">
      <div v-if="selectedLog">
        <el-descriptions :column="2" border size="small">
          <el-descriptions-item label="Action">{{ selectedLog.action }}</el-descriptions-item>
          <el-descriptions-item label="Modèle">{{ selectedLog.model_concerne }}</el-descriptions-item>
          <el-descriptions-item label="Utilisateur">{{ selectedLog.user_detail?.username }}</el-descriptions-item>
          <el-descriptions-item label="IP">{{ selectedLog.adresse_ip }}</el-descriptions-item>
        </el-descriptions>
        <div v-if="selectedLog.ancienne_valeur" style="margin-top:16px">
          <h4 style="margin-bottom:8px;color:#6b7280">Ancienne valeur:</h4>
          <pre class="json-view">{{ JSON.stringify(selectedLog.ancienne_valeur, null, 2) }}</pre>
        </div>
        <div v-if="selectedLog.nouvelle_valeur" style="margin-top:16px">
          <h4 style="margin-bottom:8px;color:#6b7280">Nouvelle valeur:</h4>
          <pre class="json-view">{{ JSON.stringify(selectedLog.nouvelle_valeur, null, 2) }}</pre>
        </div>
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { auditService } from '@/services/audit'
import { Search } from 'lucide-vue-next'

const loading = ref(false)
const logs = ref([])
const total = ref(0)
const page = ref(1)
const search = ref('')
const filterAction = ref('')
const showDetailModal = ref(false)
const selectedLog = ref(null)
const actions = ['LOGIN', 'LOGOUT', 'CREATE_DOSSIER', 'UPDATE_DOSSIER', 'CREATE_DEMANDE', 'MOUVEMENT_SORTIE', 'MOUVEMENT_RETOUR', 'CREATE_USER', 'UPDATE_USER']

function formatDate(d) { if (!d) return '-'; return new Date(d).toLocaleDateString('fr-FR', { day: '2-digit', month: '2-digit', year: 'numeric', hour: '2-digit', minute: '2-digit' }) }

async function fetchLogs() {
  loading.value = true
  try {
    const params = { page: page.value }
    if (search.value) params.search = search.value
    if (filterAction.value) params.action = filterAction.value
    const { data } = await auditService.list(params)
    logs.value = data.results
    total.value = data.count
  } finally { loading.value = false }
}

function showDetail(log) { selectedLog.value = log; showDetailModal.value = true }

onMounted(fetchLogs)
</script>

<style scoped>
.audit-page { display: flex; flex-direction: column; gap: 20px; }
.page-header { display: flex; justify-content: space-between; align-items: center; }
.page-title { font-size: 20px; font-weight: 700; color: #1e1b4b; }
.filters-card { background: white; border-radius: 12px; padding: 16px; display: flex; gap: 12px; box-shadow: 0 1px 3px rgba(0,0,0,0.07); }
.table-card { background: white; border-radius: 12px; padding: 16px; box-shadow: 0 1px 3px rgba(0,0,0,0.07); }
.pagination { display: flex; justify-content: flex-end; margin-top: 16px; }
.json-view { background: #f9fafb; border: 1px solid #e5e7eb; border-radius: 6px; padding: 12px; font-size: 12px; overflow: auto; max-height: 200px; }
</style>
