<template>
  <div class="p-6">
    <div class="flex justify-between items-center mb-6">
      <h2 class="text-2xl font-bold text-gray-800">Dossiers Sinistres</h2>
      <div class="flex gap-2">
        <el-button v-if="authStore.isArchive" @click="showImportDialog = true">
          <Upload :size="16" class="mr-1" /> Importer Excel
        </el-button>
        <el-button v-if="authStore.isArchive" type="primary" @click="showCreateDialog = true">
          <Plus :size="16" class="mr-1" /> Nouveau Dossier
        </el-button>
      </div>
    </div>

    <el-card class="mb-4">
      <div class="flex flex-wrap gap-3">
        <el-input v-model="search" placeholder="Rechercher..." clearable style="width:220px" @input="fetchData">
          <template #prefix><Search :size="14" /></template>
        </el-input>
        <el-select v-model="filters.statut" placeholder="Statut" clearable style="width:160px" @change="fetchData">
          <el-option v-for="s in statuts" :key="s.value" :label="s.label" :value="s.value" />
        </el-select>
        <el-select v-model="filters.type_sinistre" placeholder="Type" clearable style="width:160px" @change="fetchData">
          <el-option v-for="t in types" :key="t" :label="t" :value="t" />
        </el-select>
        <el-button @click="resetFilters">
          <RotateCcw :size="14" class="mr-1" /> Réinitialiser
        </el-button>
      </div>
    </el-card>

    <el-card>
      <el-table :data="dossiers" v-loading="loading" stripe style="width:100%">
        <el-table-column prop="numero_sinistre" label="N° Sinistre" width="150" />
        <el-table-column prop="nom_assure" label="Assuré" />
        <el-table-column prop="type_sinistre" label="Type" width="140" />
        <el-table-column prop="date_sinistre" label="Date Sinistre" width="130" />
        <el-table-column prop="statut" label="Statut" width="140">
          <template #default="{ row }">
            <el-tag :type="statutType(row.statut)" size="small">{{ row.statut }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="Actions" width="120">
          <template #default="{ row }">
            <el-button size="small" @click="$router.push(`/dossiers/${row.id}`)">
              <Eye :size="14" class="mr-1" /> Voir
            </el-button>
          </template>
        </el-table-column>
      </el-table>
      <div class="flex justify-end mt-4">
        <el-pagination
          v-model:current-page="page"
          :page-size="20"
          :total="total"
          layout="prev, pager, next, total"
          @current-change="fetchData"
        />
      </div>
    </el-card>

    <!-- Dialog Import Excel -->
    <!-- <el-dialog v-model="showImportDialog" title="Importer des dossiers via Excel" width="560px">
      <div class="mb-4 p-4 bg-blue-50 rounded-lg text-sm text-blue-700">
        <div class="flex items-center gap-2 font-semibold mb-2">
          <Info :size="16" /> Format requis — colonnes Excel :
        </div>
        <div class="grid grid-cols-2 gap-1">
          <span>✅ <b>numero_sinistre</b> (obligatoire)</span>
          <span>✅ <b>nom_assure</b> (obligatoire)</span>
          <span>✅ <b>date_sinistre</b> (obligatoire)</span>
          <span>✅ <b>type_sinistre</b> (obligatoire)</span>
          <span>☑️ emplacement_archive</span>
          <span>☑️ description</span>
        </div>
        <p class="mt-2 text-xs text-blue-500">Format date accepté : YYYY-MM-DD ou DD/MM/YYYY</p>
      </div>

      <el-upload
        ref="uploadRef"
        drag
        :auto-upload="false"
        :limit="1"
        accept=".xlsx,.xls"
        :on-change="handleFileChange"
        :on-remove="handleFileRemove"
      >
        <div class="py-8 flex flex-col items-center gap-2">
          <FileSpreadsheet :size="48" class="text-gray-400" />
          <div class="text-gray-500">Glissez votre fichier ici ou <em>cliquez pour parcourir</em></div>
          <div class="text-xs text-gray-400">Fichiers .xlsx et .xls acceptés</div>
        </div>
      </el-upload>

      <div v-if="importResult" class="mt-4">
        <el-alert
          :title="`Import terminé : ${importResult.crees} créé(s), ${importResult.ignores} ignoré(s)`"
          :type="importResult.erreurs.length ? 'warning' : 'success'"
          show-icon
          :closable="false"
          class="mb-2"
        />
        <div v-if="importResult.erreurs.length" class="max-h-40 overflow-y-auto bg-red-50 rounded p-3">
          <p v-for="(err, i) in importResult.erreurs" :key="i" class="text-xs text-red-600 flex items-center gap-1">
            <AlertCircle :size="12" /> {{ err }}
          </p>
        </div>
      </div>

      <template #footer>
        <el-button @click="closeImportDialog">
          <X :size="14" class="mr-1" /> Fermer
        </el-button>
        <el-button type="primary" :loading="importing" :disabled="!importFile" @click="lancerImport">
          <Upload :size="14" class="mr-1" /> Importer
        </el-button>
      </template>
    </el-dialog> -->
<el-dialog v-model="showImportDialog" title="Importer des dossiers via Excel" width="560px">

  <!-- Zone info colonnes -->
  <div class="rounded-xl border border-blue-200 bg-blue-50 p-4 text-sm text-blue-700">
    <div class="flex items-center gap-2 font-semibold mb-3">
      <Info :size="16" class="text-blue-500 shrink-0" />
      <span>Format requis — colonnes Excel</span>
    </div>
    <div class="grid grid-cols-1 sm:grid-cols-2 gap-y-2 gap-x-4">
      <div class="flex items-center gap-2">
        <CheckCircle2 :size="14" class="text-green-500 shrink-0" />
        <span><b>numero_sinistre</b> <span class="text-blue-400">(obligatoire)</span></span>
      </div>
      <div class="flex items-center gap-2">
        <CheckCircle2 :size="14" class="text-green-500 shrink-0" />
        <span><b>nom_assure</b> <span class="text-blue-400">(obligatoire)</span></span>
      </div>
      <div class="flex items-center gap-2">
        <CheckCircle2 :size="14" class="text-green-500 shrink-0" />
        <span><b>date_sinistre</b> <span class="text-blue-400">(obligatoire)</span></span>
      </div>
      <div class="flex items-center gap-2">
        <CheckCircle2 :size="14" class="text-green-500 shrink-0" />
        <span><b>type_sinistre</b> <span class="text-blue-400">(obligatoire)</span></span>
      </div>
      <div class="flex items-center gap-2">
        <Square :size="14" class="text-blue-400 shrink-0" />
        <span class="text-blue-600">emplacement_archive</span>
      </div>
      <div class="flex items-center gap-2">
        <Square :size="14" class="text-blue-400 shrink-0" />
        <span class="text-blue-600">description</span>
      </div>
    </div>
    <div class="flex items-center gap-1 mt-3 text-xs text-blue-400">
      <Calendar :size="12" class="shrink-0" />
      <span>Format date accepté : JJ/MM/AA ou AA-MM-JJ</span>
    </div>
  </div>

  <!-- Espace 20px -->
  <div class="mt-5">
    <el-upload
      ref="uploadRef"
      drag
      :auto-upload="false"
      :limit="1"
      accept=".xlsx,.xls"
      :on-change="handleFileChange"
      :on-remove="handleFileRemove"
      class="w-full"
    >
      <div class="flex flex-col items-center justify-center py-10 gap-3">
        <div class="w-16 h-16 rounded-2xl bg-gray-100 flex items-center justify-center">
          <FileSpreadsheet :size="32" class="text-gray-400" />
        </div>
        <div class="text-center">
          <p class="text-gray-600 font-medium">Glissez votre fichier ici</p>
          <p class="text-gray-400 text-sm">ou <em class="text-blue-500 not-italic font-medium cursor-pointer">cliquez pour parcourir</em></p>
        </div>
        <div class="flex items-center gap-1 text-xs text-gray-400 bg-gray-100 px-3 py-1 rounded-full">
          <FileCheck :size="12" />
          <span>Fichiers .xlsx et .xls acceptés</span>
        </div>
      </div>
    </el-upload>
  </div>

  <!-- Résultats import -->
  <div v-if="importResult" class="mt-4">
    <el-alert
      :title="`Import terminé : ${importResult.crees} créé(s), ${importResult.ignores} ignoré(s)`"
      :type="importResult.erreurs.length ? 'warning' : 'success'"
      show-icon
      :closable="false"
      class="mb-2 rounded-xl"
    />
    <div v-if="importResult.erreurs.length" class="max-h-40 overflow-y-auto bg-red-50 border border-red-100 rounded-xl p-3">
      <p
        v-for="(err, i) in importResult.erreurs"
        :key="i"
        class="text-xs text-red-600 flex items-start gap-1 py-0.5"
      >
        <AlertCircle :size="12" class="shrink-0 mt-0.5" /> {{ err }}
      </p>
    </div>
  </div>

  <template #footer>
    <div class="flex justify-end gap-2">
      <el-button @click="closeImportDialog">
        <X :size="14" class="mr-1" /> Fermer
      </el-button>
      <el-button type="primary" :loading="importing" :disabled="!importFile" @click="lancerImport">
        <Upload :size="14" class="mr-1" /> Importer
      </el-button>
    </div>
  </template>

</el-dialog>
    <!-- Dialog Création -->
    <el-dialog v-model="showCreateDialog" title="Nouveau Dossier" width="500px">
      <el-form :model="form" label-width="140px">
        <el-form-item label="N° Sinistre"><el-input v-model="form.numero_sinistre" /></el-form-item>
        <el-form-item label="Nom Assuré"><el-input v-model="form.nom_assure" /></el-form-item>
        <el-form-item label="Date Sinistre">
          <el-date-picker v-model="form.date_sinistre" type="date" value-format="YYYY-MM-DD" />
        </el-form-item>
        <el-form-item label="Type Sinistre">
          <el-select v-model="form.type_sinistre" style="width:100%">
            <el-option v-for="t in types" :key="t" :label="t" :value="t" />
          </el-select>
        </el-form-item>
        <el-form-item label="Emplacement"><el-input v-model="form.emplacement_archive" /></el-form-item>
        <el-form-item label="Description">
          <el-input v-model="form.description" type="textarea" :rows="3" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showCreateDialog = false">
          <X :size="14" class="mr-1" /> Annuler
        </el-button>
        <el-button type="primary" :loading="saving" @click="createDossier">
          <Save :size="14" class="mr-1" /> Créer
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { Upload, Plus, Search, RotateCcw, Eye, FileSpreadsheet, Info, AlertCircle, X, Save, CheckCircle2, Square, Calendar, FileCheck } from "lucide-vue-next"
import { useAuthStore } from '@/store/auth'
import { dossiersService } from '@/services/dossiers'
import api from '@/services/api'

const authStore = useAuthStore()
const dossiers = ref([])
const loading = ref(false)
const saving = ref(false)
const importing = ref(false)
const total = ref(0)
const page = ref(1)
const search = ref('')
const showCreateDialog = ref(false)
const showImportDialog = ref(false)
const importFile = ref(null)
const importResult = ref(null)
const uploadRef = ref(null)
const filters = ref({ statut: '', type_sinistre: '' })
const form = ref({
  numero_sinistre: '', nom_assure: '', date_sinistre: '',
  type_sinistre: '', emplacement_archive: '', description: ''
})

const statuts = [
  { value: 'en_attente', label: 'En attente' },
  { value: 'en_cours', label: 'En cours' },
  { value: 'en_circulation', label: 'En circulation' },
  { value: 'en_retard', label: 'En retard' },
  { value: 'cloture', label: 'Cloturé' },
  { value: 'archive', label: 'Archivé' },
]
const types = ['Incendie', 'Inondation', 'Vol', 'Accident', 'Degats des eaux']

const statutType = (s) => ({
  en_attente: 'info', en_cours: 'primary', en_circulation: 'warning',
  en_retard: 'danger', cloture: 'success', archive: ''
}[s] || 'info')

async function fetchData() {
  loading.value = true
  try {
    const params = { page: page.value, search: search.value }
    if (filters.value.statut) params.statut = filters.value.statut
    if (filters.value.type_sinistre) params.type_sinistre = filters.value.type_sinistre
    const { data } = await dossiersService.list(params)
    dossiers.value = data.results
    total.value = data.count
  } finally {
    loading.value = false
  }
}

function resetFilters() {
  search.value = ''
  filters.value = { statut: '', type_sinistre: '' }
  fetchData()
}

function handleFileChange(file) {
  importFile.value = file.raw
  importResult.value = null
}

function handleFileRemove() {
  importFile.value = null
  importResult.value = null
}

function closeImportDialog() {
  showImportDialog.value = false
  importFile.value = null
  importResult.value = null
  uploadRef.value?.clearFiles()
}

async function lancerImport() {
  if (!importFile.value) return
  importing.value = true
  try {
    const formData = new FormData()
    formData.append('fichier', importFile.value)
    const { data } = await api.post('/dossiers/import/', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })
    importResult.value = data
    if (data.crees > 0) {
      ElMessage.success(`${data.crees} dossier(s) importé(s) avec succès`)
      fetchData()
    } else {
      ElMessage.warning('Aucun nouveau dossier créé')
    }
  } catch (e) {
    console.log('Erreur complète:', e.response?.data)
    console.log('Status:', e.response?.status)
    const msg = e.response?.data?.error || JSON.stringify(e.response?.data) || 'Erreur lors de l importation'
    ElMessage.error(msg)
  } finally {
    importing.value = false
  }
}

async function createDossier() {
  saving.value = true
  try {
    await dossiersService.create(form.value)
    ElMessage.success('Dossier créé avec succès')
    showCreateDialog.value = false
    form.value = {
      numero_sinistre: '', nom_assure: '', date_sinistre: '',
      type_sinistre: '', emplacement_archive: '', description: ''
    }
    fetchData()
  } catch (e) {
    const err = e.response?.data
    const msg = typeof err === 'string' ? err : Object.values(err || {}).flat().join(', ')
    ElMessage.error(msg || 'Erreur lors de la creation')
  } finally {
    saving.value = false
  }
}

onMounted(fetchData)
</script>
