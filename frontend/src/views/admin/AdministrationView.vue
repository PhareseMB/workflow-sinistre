<template>
  <div class="admin-page">
    <div class="page-header">
      <h2 class="page-title">Administration IT</h2>
    </div>

    <el-tabs v-model="activeTab">
      <el-tab-pane label="Utilisateurs" name="users">
        <div class="tab-header">
          <el-button type="primary" @click="showCreateUser = true">
            <Plus :size="16" style="margin-right:6px" /> Nouvel utilisateur
          </el-button>
        </div>
        <el-table :data="users" v-loading="loadingUsers" stripe>
          <el-table-column prop="username" label="Identifiant" width="150" />
          <el-table-column label="Nom complet">
            <template #default="{row}">{{ row.full_name || row.username }}</template>
          </el-table-column>
          <el-table-column prop="email" label="Email" />
          <el-table-column label="Rôle" width="140">
            <template #default="{row}">
              <el-tag :type="roleType(row.role)" size="small">{{ roleLabel(row.role) }}</el-tag>
            </template>
          </el-table-column>
          <el-table-column label="Statut" width="100">
            <template #default="{row}">
              <el-tag :type="row.is_active ? 'success' : 'danger'" size="small">{{ row.is_active ? 'Actif' : 'Inactif' }}</el-tag>
            </template>
          </el-table-column>
          <el-table-column label="Actions" width="220">
            <template #default="{row}">
              <el-button size="small" @click="toggleActive(row)">
                {{ row.is_active ? 'Désactiver' : 'Activer' }}
              </el-button>
              <el-button size="small" type="warning" @click="resetPassword(row)">Reset MDP</el-button>
              <el-button size="small" type="primary" @click="changeRole(row)">Rôle</el-button>
            </template>
          </el-table-column>
        </el-table>
      </el-tab-pane>

      <el-tab-pane label="Paramètres" name="params">
        <div class="params-form" v-if="params">
          <el-form :model="params" label-width="220px">
            <el-form-item label="Délai retard (jours)">
              <el-input-number v-model="params.delai_retard_jours" :min="1" :max="365" />
            </el-form-item>
            <el-form-item label="Types sinistres">
              <el-select v-model="params.types_sinistre" multiple allow-create filterable
                style="width:400px" placeholder="Ajouter des types">
                <el-option v-for="t in params.types_sinistre" :key="t" :label="t" :value="t" />
              </el-select>
            </el-form-item>
            <el-form-item label="Emplacements archives">
              <el-select v-model="params.emplacements_archive" multiple allow-create filterable
                style="width:400px" placeholder="Ajouter des emplacements">
                <el-option v-for="e in params.emplacements_archive" :key="e" :label="e" :value="e" />
              </el-select>
            </el-form-item>
            <el-form-item>
              <el-button type="primary" :loading="savingParams" @click="saveParams">Sauvegarder</el-button>
            </el-form-item>
          </el-form>
        </div>
      </el-tab-pane>

      <el-tab-pane label="Statistiques" name="stats">
        <div class="stats-grid" v-if="stats">
          <div class="stat-card">
            <div class="stat-val">{{ stats.users_actifs }}</div>
            <div class="stat-lbl">Utilisateurs actifs</div>
          </div>
          <div class="stat-card">
            <div class="stat-val">{{ stats.dossiers_actifs }}</div>
            <div class="stat-lbl">Dossiers actifs</div>
          </div>
          <div class="stat-card">
            <div class="stat-val">{{ stats.total_logs_audit }}</div>
            <div class="stat-lbl">Entrées audit</div>
          </div>
        </div>
        <div class="export-section" style="margin-top:20px">
          <el-button type="success" @click="exportLogs">Exporter logs CSV</el-button>
        </div>
      </el-tab-pane>
    </el-tabs>

    <el-dialog v-model="showCreateUser" title="Nouvel utilisateur" width="500px">
      <el-form :model="userForm" :rules="userRules" ref="userFormRef" label-width="150px">
        <el-form-item label="Identifiant" prop="username"><el-input v-model="userForm.username" /></el-form-item>
        <el-form-item label="Email" prop="email"><el-input v-model="userForm.email" /></el-form-item>
        <el-form-item label="Prénom" prop="first_name"><el-input v-model="userForm.first_name" /></el-form-item>
        <el-form-item label="Nom" prop="last_name"><el-input v-model="userForm.last_name" /></el-form-item>
        <el-form-item label="Rôle" prop="role">
          <el-select v-model="userForm.role" style="width:100%">
            <el-option label="Rédacteur" value="redacteur" />
            <el-option label="Agent Archive" value="archive" />
            <el-option label="Administrateur" value="admin" />
            <el-option label="Admin IT" value="it_admin" />
          </el-select>
        </el-form-item>
        <el-form-item label="Mot de passe" prop="password"><el-input v-model="userForm.password" type="password" /></el-form-item>
        <el-form-item label="Confirmation" prop="password_confirm"><el-input v-model="userForm.password_confirm" type="password" /></el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showCreateUser = false">Annuler</el-button>
        <el-button type="primary" :loading="savingUser" @click="createUser">Créer</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { administrationService } from '@/services/administration'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus } from 'lucide-vue-next'

const activeTab = ref('users')
const users = ref([])
const loadingUsers = ref(false)
const params = ref(null)
const stats = ref(null)
const savingParams = ref(false)
const showCreateUser = ref(false)
const savingUser = ref(false)
const userFormRef = ref(null)
const userForm = ref({ username: '', email: '', first_name: '', last_name: '', role: 'redacteur', password: '', password_confirm: '' })
const userRules = {
  username: [{ required: true, message: 'Requis' }],
  email: [{ required: true, type: 'email', message: 'Email invalide' }],
  first_name: [{ required: true, message: 'Requis' }],
  last_name: [{ required: true, message: 'Requis' }],
  role: [{ required: true, message: 'Requis' }],
  password: [{ required: true, min: 8, message: '8 caractères min' }],
  password_confirm: [{ required: true, message: 'Requis' }],
}

function roleLabel(r) { return { it_admin: 'Admin IT', admin: 'Administrateur', archive: 'Agent Archive', redacteur: 'Rédacteur' }[r] || r }
function roleType(r) { return { it_admin: 'danger', admin: 'warning', archive: 'success', redacteur: 'info' }[r] || '' }

async function fetchUsers() {
  loadingUsers.value = true
  try { const { data } = await administrationService.users.list(); users.value = data.results || data }
  finally { loadingUsers.value = false }
}

async function toggleActive(user) {
  try {
    await ElMessageBox.confirm(`${user.is_active ? 'Désactiver' : 'Activer'} ${user.username}?`, 'Confirmation', { type: 'warning' })
    await administrationService.users.toggleActive(user.id)
    user.is_active = !user.is_active
    ElMessage.success('Statut mis à jour')
  } catch (e) { if (e !== 'cancel') ElMessage.error('Erreur') }
}

async function resetPassword(user) {
  try {
    const { value } = await ElMessageBox.prompt(`Nouveau mot de passe pour ${user.username}:`, 'Reset MDP', {
      confirmButtonText: 'Reset', cancelButtonText: 'Annuler', inputType: 'password'
    })
    await administrationService.users.resetPassword(user.id, { new_password: value })
    ElMessage.success('Mot de passe réinitialisé')
  } catch (e) { if (e !== 'cancel') ElMessage.error('Erreur') }
}

async function changeRole(user) {
  try {
    const roles = { redacteur: 'Rédacteur', archive: 'Agent Archive', admin: 'Administrateur', it_admin: 'Admin IT' }
    await administrationService.users.changeRole(user.id, { role: user.role === 'redacteur' ? 'archive' : 'redacteur' })
    fetchUsers()
    ElMessage.success('Rôle modifié')
  } catch { ElMessage.error('Erreur') }
}

async function createUser() {
  await userFormRef.value.validate()
  savingUser.value = true
  try {
    await administrationService.users.create(userForm.value)
    ElMessage.success('Utilisateur créé')
    showCreateUser.value = false
    fetchUsers()
  } catch (e) {
    ElMessage.error(Object.values(e.response?.data || {}).flat().join(', ') || 'Erreur')
  } finally { savingUser.value = false }
}

async function saveParams() {
  savingParams.value = true
  try {
    await administrationService.parametres.update(params.value)
    ElMessage.success('Paramètres sauvegardés')
  } catch { ElMessage.error('Erreur') }
  finally { savingParams.value = false }
}

async function exportLogs() {
  try {
    const { data } = await administrationService.exportLogs()
    const url = URL.createObjectURL(new Blob([data]))
    const a = document.createElement('a'); a.href = url; a.download = 'audit_logs.csv'; a.click()
    URL.revokeObjectURL(url)
  } catch { ElMessage.error('Erreur export') }
}

onMounted(async () => {
  fetchUsers()
  const [p, s] = await Promise.all([administrationService.parametres.get(), administrationService.stats()])
  params.value = p.data
  stats.value = s.data
})
</script>

<style scoped>
.admin-page { display: flex; flex-direction: column; gap: 20px; }
.page-header { display: flex; justify-content: space-between; align-items: center; }
.page-title { font-size: 20px; font-weight: 700; color: #1e1b4b; }
.tab-header { margin-bottom: 16px; }
.params-form { background: white; border-radius: 12px; padding: 24px; box-shadow: 0 1px 3px rgba(0,0,0,0.07); }
.stats-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 16px; }
.stat-card { background: white; border-radius: 12px; padding: 24px; text-align: center; box-shadow: 0 1px 3px rgba(0,0,0,0.07); }
.stat-val { font-size: 36px; font-weight: 800; color: #4f46e5; }
.stat-lbl { font-size: 14px; color: #6b7280; margin-top: 8px; }
</style>
