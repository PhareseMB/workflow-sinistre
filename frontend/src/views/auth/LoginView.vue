<template>
  <div class="login-page">
    <div class="login-card">
      <div class="login-header">
        <div class="login-logo">
          <Archive :size="48" color="#3b82f6" />
        </div>
        <h1>Workflow Sinistres</h1>
        <p>Gestion des dossiers sinistres physiques</p>
      </div>

      <el-form ref="formRef" :model="form" :rules="rules" @submit.prevent="handleLogin">
        <el-form-item prop="username">
          <el-input v-model="form.username" placeholder="Nom d'utilisateur" size="large" :prefix-icon="UserIcon" />
        </el-form-item>
        <el-form-item prop="password">
          <el-input v-model="form.password" type="password" placeholder="Mot de passe" size="large" show-password
            :prefix-icon="LockIcon" @keyup.enter="handleLogin" />
        </el-form-item>
        <el-button type="primary" size="large" :loading="authStore.loading" class="login-btn" @click="handleLogin">
          Se connecter
        </el-button>
      </el-form>

      <div v-if="error" class="error-msg">
        <AlertTriangle :size="16" />
        {{ error }}
      </div>

      <div class="test-accounts">
        <p>Vous n'avez pas de compte? Contactez le service Informatique au : <b>3311. </b>
          <Headset :size="16" color="#3b82f6" />
        </p>
        <!-- <div class="account-chips">
          <el-tag v-for="acc in testAccounts" :key="acc.user" @click="fillAccount(acc)" class="account-chip" type="info">
            {{ acc.user }} ({{ acc.role }})
          </el-tag>
        </div> -->
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, h } from 'vue'
import { useRouter } from 'vue-router'
import { Archive, AlertTriangle, Headset } from 'lucide-vue-next'
import { User as UserIcon2, Lock } from 'lucide-vue-next'
import { useAuthStore } from '@/store/auth'

const authStore = useAuthStore()
const router = useRouter()
const formRef = ref()
const error = ref('')

const UserIcon = h(UserIcon2, { size: 16 })
const LockIcon = h(Lock, { size: 16 })

const form = ref({ username: '', password: '' })
const rules = {
  username: [{ required: true, message: 'Nom d\'utilisateur requis', trigger: 'blur' }],
  password: [{ required: true, message: 'Mot de passe requis', trigger: 'blur' }],
}

const testAccounts = [
  { user: 'redacteur1', password: 'Test1234!', role: 'rédacteur' },
  { user: 'archive1', password: 'Test1234!', role: 'archive' },
  { user: 'admin1', password: 'Test1234!', role: 'admin' },
  { user: 'it_admin1', password: 'Test1234!', role: 'IT Admin' },
]

function fillAccount(acc) {
  form.value.username = acc.user
  form.value.password = acc.password
}

async function handleLogin() {
  if (!formRef.value) return
  await formRef.value.validate(async (valid) => {
    if (!valid) return
    error.value = ''
    try {
      await authStore.login(form.value)
      router.push('/dashboard')
    } catch (err) {
      error.value = err.response?.data?.detail?.detail || 'Identifiants incorrects'
    }
  })
}
</script>

<style scoped>
.login-page {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #1a1f2e 0%, #0f172a 100%);
}

.login-card {
  background: white;
  border-radius: 16px;
  padding: 48px 40px;
  width: 420px;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.4);
}

.login-header {
  text-align: center;
  margin-bottom: 32px;
}

.login-logo {
  margin-bottom: 16px;
}

.login-header h1 {
  font-size: 24px;
  font-weight: 700;
  color: #1e293b;
  margin: 0 0 8px;
}

.login-header p {
  color: #64748b;
  font-size: 14px;
  margin: 0;
}

.login-btn {
  width: 100%;
  margin-top: 8px;
}

.error-msg {
  display: flex;
  align-items: center;
  gap: 8px;
  color: #dc2626;
  font-size: 14px;
  margin-top: 12px;
  background: #fef2f2;
  padding: 10px 14px;
  border-radius: 8px;
}

.test-accounts {
  margin-top: 24px;
  border-top: 1px solid #e2e8f0;
  padding-top: 16px;
}

.test-accounts p {
  font-size: 12px;
  color: #94a3b8;
  margin: 0 0 8px;
}

.account-chips {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}

.account-chip {
  cursor: pointer;
}

.account-chip:hover {
  opacity: 0.8;
}
</style>
