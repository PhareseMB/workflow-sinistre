<template>
  <div class="profile-page">

    <!-- Header -->
    <div class="profile-header">
      <div class="header-icon">
        <UserCircle :size="24" class="text-blue-600" />
      </div>
      <div>
        <h1 class="header-title">Mon Profil</h1>
        <p class="header-subtitle">Gérez vos informations personnelles et votre mot de passe</p>
      </div>
    </div>

    <div class="profile-grid">

      <!-- Carte identité -->
      <div class="identity-card">
        <el-card class="rounded-2xl h-full">
          <div class="identity-content">
            <div class="avatar">
              <span class="avatar-text">{{ initiales }}</span>
            </div>
            <h2 class="identity-name">{{ authStore.user?.full_name || authStore.user?.username }}</h2>
            <p class="identity-email">{{ authStore.user?.email || 'Email non renseigné' }}</p>
            <el-tag :type="roleTagType" size="large" class="role-tag">
              <component :is="roleIcon" :size="14" class="mr-1 inline" />
              {{ roleLabel }}
            </el-tag>
          </div>

          <el-divider />

          <div class="identity-meta">
            <div class="meta-item">
              <User :size="16" class="meta-icon" />
              <span>{{ authStore.user?.username }}</span>
            </div>
            <div class="meta-item">
              <Mail :size="16" class="meta-icon" />
              <span class="truncate">{{ authStore.user?.email || 'Non renseigné' }}</span>
            </div>
            <div class="meta-item">
              <Calendar :size="16" class="meta-icon" />
              <span>Membre depuis {{ dateMembre }}</span>
            </div>
            <div class="meta-item" :class="authStore.user?.is_active ? 'active-status' : 'inactive-status'">
              <component :is="authStore.user?.is_active ? CheckCircle2 : XCircle" :size="16" class="shrink-0" />
              <span>Compte {{ authStore.user?.is_active ? 'actif' : 'désactivé' }}</span>
            </div>
          </div>
        </el-card>
      </div>

      <!-- Formulaires -->
      <div class="forms-col">

        <!-- Informations personnelles -->
        <el-card class="rounded-2xl">
          <template #header>
            <div class="card-header">
              <Pencil :size="18" class="text-blue-500" />
              <span>Informations personnelles</span>
            </div>
          </template>
          <el-form :model="profileForm" label-position="top" class="responsive-form">
            <div class="form-row">
              <el-form-item label="Prénom" class="form-col">
                <el-input v-model="profileForm.first_name" placeholder="Votre prénom">
                  <template #prefix>
                    <User :size="14" />
                  </template>
                </el-input>
              </el-form-item>
              <el-form-item label="Nom" class="form-col">
                <el-input v-model="profileForm.last_name" placeholder="Votre nom">
                  <template #prefix>
                    <User :size="14" />
                  </template>
                </el-input>
              </el-form-item>
            </div>
            <el-form-item label="Email">
              <el-input v-model="profileForm.email" type="email" placeholder="Votre email">
                <template #prefix>
                  <Mail :size="14" />
                </template>
              </el-input>
            </el-form-item>
            <el-form-item>
              <el-button type="primary" :loading="savingProfile" @click="saveProfile">
                <Save :size="14" class="mr-1" /> Enregistrer
              </el-button>
            </el-form-item>
          </el-form>
        </el-card>

        <!-- Mot de passe -->
        <el-card class="rounded-2xl">
          <template #header>
            <div class="card-header">
              <Lock :size="18" class="text-orange-500" />
              <span>Changer le mot de passe</span>
            </div>
          </template>
          <el-form :model="passwordForm" label-position="top" class="responsive-form">
            <el-form-item label="Mot de passe actuel">
              <el-input v-model="passwordForm.old_password" type="password" show-password
                placeholder="Mot de passe actuel">
                <template #prefix>
                  <Lock :size="14" />
                </template>
              </el-input>
            </el-form-item>
            <div class="form-row">
              <el-form-item label="Nouveau mot de passe" class="form-col">
                <el-input v-model="passwordForm.new_password" type="password" show-password
                  placeholder="Nouveau mot de passe">
                  <template #prefix>
                    <KeyRound :size="14" />
                  </template>
                </el-input>
              </el-form-item>
              <el-form-item label="Confirmation" class="form-col">
                <el-input v-model="passwordForm.confirm_password" type="password" show-password placeholder="Confirmer">
                  <template #prefix>
                    <KeyRound :size="14" />
                  </template>
                </el-input>
              </el-form-item>
            </div>

            <!-- Force mot de passe -->
            <div v-if="passwordForm.new_password" class="password-strength">
              <div class="strength-bars">
                <div v-for="i in 4" :key="i" class="strength-bar"
                  :class="i <= passwordStrength.score ? passwordStrength.color : 'bg-gray-200'" />
              </div>
              <p class="strength-label" :class="passwordStrength.textColor">
                {{ passwordStrength.label }}
              </p>
            </div>

            <el-form-item>
              <el-button type="warning" :loading="savingPassword" @click="savePassword">
                <Lock :size="14" class="mr-1" /> Changer le mot de passe
              </el-button>
            </el-form-item>
          </el-form>
        </el-card>

        <!-- Permissions -->
        <el-card class="rounded-2xl">
          <template #header>
            <div class="card-header">
              <ShieldCheck :size="18" class="text-purple-500" />
              <span>Droits et permissions</span>
            </div>
          </template>
          <div class="permissions-grid">
            <div v-for="perm in permissions" :key="perm.label" class="permission-item"
              :class="perm.granted ? 'granted' : 'denied'">
              <component :is="perm.granted ? CheckCircle2 : XCircle" :size="16" class="shrink-0" />
              <span class="text-sm">{{ perm.label }}</span>
            </div>
          </div>
        </el-card>

      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import {
  UserCircle, User, Mail, Calendar, CheckCircle2, XCircle,
  Pencil, Save, Lock, KeyRound, ShieldCheck, Shield, FileText
} from 'lucide-vue-next'
import { useAuthStore } from '@/store/auth'
import api from '@/services/api'

const authStore = useAuthStore()
const savingProfile = ref(false)
const savingPassword = ref(false)

const profileForm = ref({ first_name: '', last_name: '', email: '' })
const passwordForm = ref({ old_password: '', new_password: '', confirm_password: '' })

onMounted(() => {
  profileForm.value.first_name = authStore.user?.first_name || ''
  profileForm.value.last_name = authStore.user?.last_name || ''
  profileForm.value.email = authStore.user?.email || ''
})

const initiales = computed(() => {
  const u = authStore.user
  if (!u) return '?'
  if (u.first_name && u.last_name) return `${u.first_name[0]}${u.last_name[0]}`.toUpperCase()
  return (u.username || '?')[0].toUpperCase()
})

const dateMembre = computed(() => {
  const d = authStore.user?.date_joined
  if (!d) return '—'
  return new Date(d).toLocaleDateString('fr-FR', { year: 'numeric', month: 'long' })
})

const roleLabels = { redacteur: 'Rédacteur', archive: 'Agent Archive', admin: 'Administrateur', it_admin: 'Admin IT' }
const roleTagTypes = { redacteur: 'info', archive: 'success', admin: 'warning', it_admin: 'danger' }
const roleLabel = computed(() => roleLabels[authStore.userRole] || authStore.userRole)
const roleTagType = computed(() => roleTagTypes[authStore.userRole] || 'info')
const roleIcon = computed(() => ({ redacteur: FileText, archive: Shield, admin: ShieldCheck, it_admin: ShieldCheck }[authStore.userRole] || User))

const permissions = computed(() => {
  const r = authStore.userRole
  return [
    { label: 'Voir les dossiers', granted: true },
    { label: 'Créer / modifier des dossiers', granted: ['archive', 'admin', 'it_admin'].includes(r) },
    { label: 'Supprimer des dossiers', granted: ['admin', 'it_admin'].includes(r) },
    { label: 'Créer des demandes', granted: true },
    { label: 'Traiter les demandes', granted: ['archive', 'admin', 'it_admin'].includes(r) },
    { label: 'Gérer les mouvements', granted: ['archive', 'admin', 'it_admin'].includes(r) },
    { label: 'Voir les analytics', granted: ['admin', 'it_admin'].includes(r) },
    { label: 'Gestion utilisateurs', granted: r === 'it_admin' },
  ]
})

const passwordStrength = computed(() => {
  const p = passwordForm.value.new_password
  let score = 0
  if (p.length >= 8) score++
  if (/[A-Z]/.test(p)) score++
  if (/[0-9]/.test(p)) score++
  if (/[^A-Za-z0-9]/.test(p)) score++
  const levels = [
    { score: 1, label: 'Très faible', color: 'bg-red-500', textColor: 'text-red-500' },
    { score: 2, label: 'Faible', color: 'bg-orange-500', textColor: 'text-orange-500' },
    { score: 3, label: 'Moyen', color: 'bg-yellow-500', textColor: 'text-yellow-500' },
    { score: 4, label: 'Fort', color: 'bg-green-500', textColor: 'text-green-500' },
  ]
  return levels[score - 1] || { score: 0, label: '', color: '', textColor: '' }
})

async function saveProfile() {
  savingProfile.value = true
  try {
    const { data } = await api.patch('/auth/users/me/', profileForm.value)
    authStore.user = { ...authStore.user, ...data }
    ElMessage.success('Profil mis à jour avec succès')
  } catch {
    ElMessage.error('Erreur lors de la mise à jour du profil')
  } finally {
    savingProfile.value = false
  }
}

async function savePassword() {
  if (passwordForm.value.new_password !== passwordForm.value.confirm_password) {
    ElMessage.error('Les mots de passe ne correspondent pas')
    return
  }
  if (passwordForm.value.new_password.length < 8) {
    ElMessage.error('Le mot de passe doit contenir au moins 8 caractères')
    return
  }
  savingPassword.value = true
  try {
    await api.post('/auth/users/change_password/', {
      old_password: passwordForm.value.old_password,
      new_password: passwordForm.value.new_password,
    })
    ElMessage.success('Mot de passe changé avec succès')
    passwordForm.value = { old_password: '', new_password: '', confirm_password: '' }
  } catch (e) {
    const msg = e.response?.data?.detail || e.response?.data?.old_password?.[0] || 'Erreur lors du changement'
    ElMessage.error(msg)
  } finally {
    savingPassword.value = false
  }
}
</script>

<style scoped>
.profile-page {
  padding: 24px;
  max-width: 1100px;
  margin: 0 auto;
}

/* Header */
.profile-header {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 32px;
}

.header-icon {
  width: 44px;
  height: 44px;
  border-radius: 12px;
  background: #eff6ff;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.header-title {
  font-size: 22px;
  font-weight: 700;
  color: #1e293b;
  margin: 0;
}

.header-subtitle {
  font-size: 13px;
  color: #94a3b8;
  margin: 0;
}

/* Grid principal */
.profile-grid {
  display: grid;
  grid-template-columns: 280px 1fr;
  gap: 24px;
  align-items: start;
}

/* Carte identité */
.identity-content {
  display: flex;
  flex-direction: column;
  align-items: center;
  text-align: center;
  padding: 16px 0 8px;
}

.avatar {
  width: 88px;
  height: 88px;
  border-radius: 50%;
  background: linear-gradient(135deg, #3b82f6, #6366f1);
  display: flex;
  align-items: center;
  justify-content: center;
  margin-bottom: 16px;
  box-shadow: 0 8px 24px rgba(99, 102, 241, 0.3);
}

.avatar-text {
  font-size: 28px;
  font-weight: 700;
  color: white;
}

.identity-name {
  font-size: 16px;
  font-weight: 600;
  color: #1e293b;
  margin: 0 0 4px;
}

.identity-email {
  font-size: 13px;
  color: #94a3b8;
  margin: 0 0 12px;
  word-break: break-all;
}

.role-tag {
  border-radius: 999px;
}

.identity-meta {
  display: flex;
  flex-direction: column;
  gap: 10px;
  font-size: 13px;
}

.meta-item {
  display: flex;
  align-items: center;
  gap: 10px;
  color: #64748b;
  overflow: hidden;
}

.meta-icon {
  color: #94a3b8;
  flex-shrink: 0;
}

.active-status {
  color: #16a34a;
}

.inactive-status {
  color: #dc2626;
}

/* Col formulaires */
.forms-col {
  display: flex;
  flex-direction: column;
  gap: 24px;
}

/* Card header */
.card-header {
  display: flex;
  align-items: center;
  gap: 8px;
  font-weight: 600;
  color: #374151;
}

/* Form row 2 colonnes */
.responsive-form .form-row {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 16px;
}

/* Force mot de passe */
.password-strength {
  margin-bottom: 16px;
}

.strength-bars {
  display: flex;
  gap: 4px;
  margin-bottom: 4px;
}

.strength-bar {
  height: 6px;
  flex: 1;
  border-radius: 999px;
  transition: background 0.3s;
}

.strength-label {
  font-size: 12px;
}

/* Permissions */
.permissions-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 10px;
}

.permission-item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 10px 14px;
  border-radius: 12px;
  font-size: 13px;
}

.granted {
  background: #f0fdf4;
  color: #15803d;
}

.denied {
  background: #f8fafc;
  color: #94a3b8;
}

/* ── RESPONSIVE ── */
@media (max-width: 900px) {
  .profile-grid {
    grid-template-columns: 1fr;
  }

  .identity-card {
    max-width: 480px;
    width: 100%;
    margin: 0 auto;
  }
}

@media (max-width: 600px) {
  .profile-page {
    padding: 16px;
  }

  .profile-header {
    flex-direction: column;
    align-items: flex-start;
    gap: 8px;
  }

  .responsive-form .form-row {
    grid-template-columns: 1fr;
  }

  .permissions-grid {
    grid-template-columns: 1fr;
  }

  .header-title {
    font-size: 18px;
  }
}
</style>