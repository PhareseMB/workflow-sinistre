<template>
  <div class="demandes-page">
    <div class="page-header">
      <h2 class="page-title">Demandes</h2>
      <el-button type="primary" @click="showCreate = true">
        <Plus :size="16" style="margin-right:6px" /> Nouvelle demande
      </el-button>
    </div>

    <div class="filters-card">
      <el-select v-model="filterStatut" placeholder="Statut" clearable @change="fetchDemandes" style="width:180px">
        <el-option label="En attente" value="en_attente" />
        <el-option label="Approuvée" value="approuvee" />
        <el-option label="Refusée" value="refusee" />
        <el-option label="Traitée" value="traitee" />
      </el-select>
      <el-select v-model="filterUrgence" placeholder="Urgence" clearable @change="fetchDemandes" style="width:160px">
        <el-option label="Normale" value="normale" />
        <el-option label="Urgente" value="urgente" />
        <el-option label="Très urgente" value="tres_urgente" />
      </el-select>
    </div>

    <div class="table-card">
      <el-table :data="demandes" v-loading="loading" stripe>
        <el-table-column label="Dossier" width="160">
          <template #default="{row}">{{ row.dossier_detail?.numero_sinistre }}</template>
        </el-table-column>
        <el-table-column label="Assuré">
          <template #default="{row}">{{ row.dossier_detail?.nom_assure }}</template>
        </el-table-column>
        <el-table-column label="Demandeur">
          <template #default="{row}">{{ row.demandeur_detail?.full_name || row.demandeur_detail?.username }}</template>
        </el-table-column>
        <el-table-column prop="motif" label="Motif" />
        <el-table-column label="Urgence" width="130">
          <template #default="{row}">
            <el-tag :type="urgenceType(row.urgence)" size="small">{{ urgenceLabel(row.urgence) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="Statut" width="120">
          <template #default="{row}">
            <el-tag :type="statutType(row.statut)" size="small">{{ row.statut }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="Date" width="160">
          <template #default="{row}">{{ formatDate(row.date_demande) }}</template>
        </el-table-column>
        <el-table-column label="Actions" width="160" v-if="auth.isArchive">
          <template #default="{row}">
            <template v-if="row.statut === 'en_attente'">
              <el-button size="small" type="success" @click="traiter(row, 'approuver')">Approuver</el-button>
              <el-button size="small" type="danger" @click="traiter(row, 'refuser')">Refuser</el-button>
            </template>
          </template>
        </el-table-column>
      </el-table>
      <div class="pagination">
        <el-pagination v-model:current-page="page" :page-size="20" :total="total"
          @current-change="fetchDemandes" layout="total, prev, pager, next" />
      </div>
    </div>

    <el-dialog v-model="showCreate" title="Nouvelle demande" width="500px">
      <el-form :model="form" :rules="rules" ref="formRef" label-width="130px">
        <el-form-item label="Dossier" prop="dossier">
          <el-select v-model="form.dossier" filterable remote :remote-method="searchDossiers"
            placeholder="Rechercher un dossier" style="width:100%">
            <el-option v-for="d in dossierOptions" :key="d.id" :label="`${d.numero_sinistre} - ${d.nom_assure}`" :value="d.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="Motif" prop="motif">
          <el-input v-model="form.motif" type="textarea" :rows="3" />
        </el-form-item>
        <el-form-item label="Urgence" prop="urgence">
          <el-select v-model="form.urgence" style="width:100%">
            <el-option label="Normale" value="normale" />
            <el-option label="Urgente" value="urgente" />
            <el-option label="Très urgente" value="tres_urgente" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showCreate = false">Annuler</el-button>
        <el-button type="primary" :loading="saving" @click="createDemande">Créer</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useAuthStore } from '@/store/auth'
import { demandesService } from '@/services/demandes'
import { dossiersService } from '@/services/dossiers'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus } from 'lucide-vue-next'

const auth = useAuthStore()
const loading = ref(false)
const saving = ref(false)
const showCreate = ref(false)
const demandes = ref([])
const total = ref(0)
const page = ref(1)
const filterStatut = ref('')
const filterUrgence = ref('')
const dossierOptions = ref([])
const formRef = ref(null)
const form = ref({ dossier: null, motif: '', urgence: 'normale' })
const rules = {
  dossier: [{ required: true, message: 'Requis' }],
  motif: [{ required: true, message: 'Requis' }],
  urgence: [{ required: true, message: 'Requis' }],
}

function formatDate(d) { if (!d) return '-'; return new Date(d).toLocaleDateString('fr-FR') }
function urgenceLabel(u) { return { normale: 'Normale', urgente: 'Urgente', tres_urgente: 'Très urgente' }[u] || u }
function urgenceType(u) { return { normale: '', urgente: 'warning', tres_urgente: 'danger' }[u] || '' }
function statutType(s) { return { approuvee: 'success', refusee: 'danger', traitee: 'primary', annulee: 'info' }[s] || '' }

async function fetchDemandes() {
  loading.value = true
  try {
    const params = { page: page.value }
    if (filterStatut.value) params.statut = filterStatut.value
    if (filterUrgence.value) params.urgence = filterUrgence.value
    const { data } = await demandesService.list(params)
    demandes.value = data.results
    total.value = data.count
  } finally { loading.value = false }
}

async function searchDossiers(q) {
  if (!q) return
  const { data } = await dossiersService.list({ search: q, page_size: 10 })
  dossierOptions.value = data.results
}

async function createDemande() {
  await formRef.value.validate()
  saving.value = true
  try {
    await demandesService.create(form.value)
    ElMessage.success('Demande créée')
    showCreate.value = false
    fetchDemandes()
  } catch (e) {
    ElMessage.error(Object.values(e.response?.data || {}).flat().join(', ') || 'Erreur')
  } finally { saving.value = false }
}

async function traiter(row, action) {
  try {
    await ElMessageBox.confirm(`Confirmer l'action: ${action === 'approuver' ? 'Approuver' : 'Refuser'} cette demande?`, 'Confirmation', { type: 'warning' })
    await demandesService.traiter(row.id, { action })
    ElMessage.success(`Demande ${action === 'approuver' ? 'approuvée' : 'refusée'}`)
    fetchDemandes()
  } catch (e) {
    if (e !== 'cancel') ElMessage.error(e.response?.data?.error || 'Erreur')
  }
}

onMounted(fetchDemandes)
</script>

<style scoped>
.demandes-page { display: flex; flex-direction: column; gap: 20px; }
.page-header { display: flex; justify-content: space-between; align-items: center; }
.page-title { font-size: 20px; font-weight: 700; color: #1e1b4b; }
.filters-card { background: white; border-radius: 12px; padding: 16px; display: flex; gap: 12px; box-shadow: 0 1px 3px rgba(0,0,0,0.07); }
.table-card { background: white; border-radius: 12px; padding: 16px; box-shadow: 0 1px 3px rgba(0,0,0,0.07); }
.pagination { display: flex; justify-content: flex-end; margin-top: 16px; }
</style>
