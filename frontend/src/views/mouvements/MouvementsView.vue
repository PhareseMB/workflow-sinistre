<template>
  <div class="mouvements-page">
    <div class="page-header">
      <h2 class="page-title">Mouvements Archives</h2>
      <el-button type="primary" @click="showCreate = true">
        <Plus :size="16" style="margin-right:6px" /> Enregistrer un mouvement
      </el-button>
    </div>

    <div class="filters-card">
      <el-select v-model="filterType" placeholder="Type" clearable @change="fetchMouvements" style="width:180px">
        <el-option label="Sortie" value="sortie" />
        <el-option label="Retour" value="retour" />
      </el-select>
    </div>

    <div class="table-card">
      <el-table :data="mouvements" v-loading="loading" stripe>
        <el-table-column label="Type" width="120">
          <template #default="{row}">
            <el-tag :type="row.type_mouvement === 'sortie' ? 'warning' : 'success'" size="small">
              {{ row.type_mouvement === 'sortie' ? 'Sortie' : 'Retour' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="Dossier" width="160">
          <template #default="{row}">{{ row.dossier_detail?.numero_sinistre }}</template>
        </el-table-column>
        <el-table-column label="Assuré">
          <template #default="{row}">{{ row.dossier_detail?.nom_assure }}</template>
        </el-table-column>
        <el-table-column label="Agent archive">
          <template #default="{row}">{{ row.agent_archive_detail?.full_name || row.agent_archive_detail?.username }}</template>
        </el-table-column>
        <el-table-column label="Réceptionnaire">
          <template #default="{row}">{{ row.receptionnaire_detail?.full_name || row.receptionnaire_detail?.username }}</template>
        </el-table-column>
        <el-table-column prop="observation" label="Observation" />
        <el-table-column label="Date" width="160">
          <template #default="{row}">{{ formatDate(row.date_mouvement) }}</template>
        </el-table-column>
      </el-table>
      <div class="pagination">
        <el-pagination v-model:current-page="page" :page-size="20" :total="total"
          @current-change="fetchMouvements" layout="total, prev, pager, next" />
      </div>
    </div>

    <el-dialog v-model="showCreate" title="Enregistrer un mouvement" width="500px">
      <el-form :model="form" :rules="rules" ref="formRef" label-width="150px">
        <el-form-item label="Dossier" prop="dossier">
          <el-select v-model="form.dossier" filterable remote :remote-method="searchDossiers"
            placeholder="Rechercher un dossier" style="width:100%">
            <el-option v-for="d in dossierOptions" :key="d.id" :label="`${d.numero_sinistre} - ${d.nom_assure}`" :value="d.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="Type mouvement" prop="type_mouvement">
          <el-radio-group v-model="form.type_mouvement">
            <el-radio value="sortie">Sortie</el-radio>
            <el-radio value="retour">Retour</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="Réceptionnaire">
          <el-select v-model="form.receptionnaire" filterable remote :remote-method="searchUsers"
            placeholder="Rechercher un utilisateur" style="width:100%" clearable>
            <el-option v-for="u in userOptions" :key="u.id" :label="u.full_name || u.username" :value="u.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="Observation">
          <el-input v-model="form.observation" type="textarea" :rows="3" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showCreate = false">Annuler</el-button>
        <el-button type="primary" :loading="saving" @click="createMouvement">Enregistrer</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { mouvementsService } from '@/services/mouvements'
import { dossiersService } from '@/services/dossiers'
import api from '@/services/api'
import { ElMessage } from 'element-plus'
import { Plus } from 'lucide-vue-next'

const loading = ref(false)
const saving = ref(false)
const showCreate = ref(false)
const mouvements = ref([])
const total = ref(0)
const page = ref(1)
const filterType = ref('')
const dossierOptions = ref([])
const userOptions = ref([])
const formRef = ref(null)
const form = ref({ dossier: null, type_mouvement: 'sortie', receptionnaire: null, observation: '' })
const rules = {
  dossier: [{ required: true, message: 'Requis' }],
  type_mouvement: [{ required: true, message: 'Requis' }],
}

function formatDate(d) { if (!d) return '-'; return new Date(d).toLocaleDateString('fr-FR', { hour: '2-digit', minute: '2-digit' }) }

async function fetchMouvements() {
  loading.value = true
  try {
    const params = { page: page.value }
    if (filterType.value) params.type_mouvement = filterType.value
    const { data } = await mouvementsService.list(params)
    mouvements.value = data.results
    total.value = data.count
  } finally { loading.value = false }
}

async function searchDossiers(q) {
  if (!q) return
  const { data } = await dossiersService.list({ search: q, page_size: 10 })
  dossierOptions.value = data.results
}

async function searchUsers(q) {
  if (!q) return
  const { data } = await api.get('/auth/users/', { params: { search: q, page_size: 10 } })
  userOptions.value = data.results
}

async function createMouvement() {
  await formRef.value.validate()
  saving.value = true
  try {
    await mouvementsService.create(form.value)
    ElMessage.success('Mouvement enregistré')
    showCreate.value = false
    fetchMouvements()
  } catch (e) {
    const err = e.response?.data
    const msg = typeof err === 'string' ? err : Object.values(err || {}).flat().join(', ')
    ElMessage.error(msg || "Erreur lors de l'enregistrement")
  } finally { saving.value = false }
}

onMounted(fetchMouvements)
</script>

<style scoped>
.mouvements-page { display: flex; flex-direction: column; gap: 20px; }
.page-header { display: flex; justify-content: space-between; align-items: center; }
.page-title { font-size: 20px; font-weight: 700; color: #1e1b4b; }
.filters-card { background: white; border-radius: 12px; padding: 16px; display: flex; gap: 12px; box-shadow: 0 1px 3px rgba(0,0,0,0.07); }
.table-card { background: white; border-radius: 12px; padding: 16px; box-shadow: 0 1px 3px rgba(0,0,0,0.07); }
.pagination { display: flex; justify-content: flex-end; margin-top: 16px; }
</style>
