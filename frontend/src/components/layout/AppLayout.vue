<template>
  <div class="app-layout">
    <!-- Sidebar -->
    <aside class="sidebar" :class="{ collapsed: sidebarCollapsed }">
      <div class="sidebar-header">
        <div class="logo-area">
          <Archive :size="28" color="#60a5fa" />
          <span v-if="!sidebarCollapsed" class="logo-text">Sinistres</span>
        </div>
        <button class="collapse-btn" @click="sidebarCollapsed = !sidebarCollapsed">
          <ChevronLeft v-if="!sidebarCollapsed" :size="18" />
          <ChevronRight v-else :size="18" />
        </button>
      </div>

      <nav class="sidebar-nav">
        <router-link to="/dashboard" class="nav-item" active-class="active">
          <LayoutDashboard :size="20" />
          <span v-if="!sidebarCollapsed">Tableau de bord</span>
        </router-link>
        <router-link to="/dossiers" class="nav-item" active-class="active">
          <FileText :size="20" />
          <span v-if="!sidebarCollapsed">Dossiers</span>
        </router-link>
        <router-link to="/demandes" class="nav-item" active-class="active">
          <ClipboardList :size="20" />
          <span v-if="!sidebarCollapsed">Demandes</span>
        </router-link>
        <router-link to="/mouvements" class="nav-item" active-class="active">
          <ArrowLeftRight :size="20" />
          <span v-if="!sidebarCollapsed">Mouvements</span>
        </router-link>
        <router-link to="/analytics" class="nav-item" active-class="active">
          <BarChart3 :size="20" />
          <span v-if="!sidebarCollapsed">Analytique</span>
        </router-link>
        <router-link v-if="authStore.isITAdmin" to="/administration" class="nav-item" active-class="active">
          <ShieldCheck :size="20" />
          <span v-if="!sidebarCollapsed">Administration IT</span>
        </router-link>
      </nav>

      <div class="sidebar-footer">
        <router-link to="/profile" class="nav-item" active-class="active">
          <UserCircle :size="20" />
          <span v-if="!sidebarCollapsed">{{ authStore.user?.full_name }}</span>
        </router-link>
        <button class="nav-item logout-btn" @click="handleLogout">
          <LogOut :size="20" />
          <span v-if="!sidebarCollapsed">Déconnexion</span>
        </button>
      </div>
    </aside>

    <!-- Main -->
    <main class="main-content">
      <header class="top-header">
        <div class="header-left">
          <h1 class="page-title">{{ currentPageTitle }}</h1>
        </div>
        <div class="header-right">
          <el-tag :type="roleTagType" size="large">{{ roleLabel }}</el-tag>
          <span class="user-name">{{ authStore.user?.full_name }}</span>
        </div>
      </header>
      <div class="content-wrapper">
        <router-view />
      </div>
    </main>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '@/store/auth'
import {
  Archive, LayoutDashboard, FileText, ClipboardList, ArrowLeftRight,
  BarChart3, ShieldCheck, UserCircle, LogOut, ChevronLeft, ChevronRight
} from 'lucide-vue-next'

const authStore = useAuthStore()
const router = useRouter()
const route = useRoute()
const sidebarCollapsed = ref(false)

const pageTitles = {
  'Dashboard': 'Tableau de bord',
  'Dossiers': 'Gestion des Dossiers',
  'DossierDetail': 'Détail Dossier',
  'Demandes': 'Gestion des Demandes',
  'Mouvements': 'Mouvements Archives',
  'Analytics': 'Analytics & Rapports',
  'Admin': 'Administration IT',
  'Profile': 'Mon Profil',
}

const currentPageTitle = computed(() => pageTitles[route.name] || 'Workflow Sinistres')

const roleLabels = {
  redacteur: 'Rédacteur',
  archive: 'Agent Archive',
  admin: 'Administrateur',
  it_admin: 'Admin IT',
}
const roleTagTypes = {
  redacteur: 'info',
  archive: 'success',
  admin: 'warning',
  it_admin: 'danger',
}
const roleLabel = computed(() => roleLabels[authStore.userRole] || authStore.userRole)
const roleTagType = computed(() => roleTagTypes[authStore.userRole] || 'info')

async function handleLogout() {
  await authStore.logout()
}
</script>

<style scoped>
.app-layout {
  display: flex;
  min-height: 100vh;
  background: #f0f2f5;
}

.sidebar {
  width: 240px;
  min-height: 100vh;
  background: #1a1f2e;
  display: flex;
  flex-direction: column;
  transition: width 0.3s ease;
  position: fixed;
  left: 0;
  top: 0;
  bottom: 0;
  z-index: 100;
  box-shadow: 2px 0 8px rgba(0,0,0,0.3);
}
.sidebar.collapsed { width: 64px; }

.sidebar-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 16px 12px;
  border-bottom: 1px solid #2d3548;
  min-height: 64px;
}
.logo-area { display: flex; align-items: center; gap: 10px; overflow: hidden; }
.logo-text { color: #e2e8f0; font-size: 18px; font-weight: 700; white-space: nowrap; }
.collapse-btn {
  background: none; border: none; cursor: pointer; color: #64748b;
  padding: 4px; border-radius: 4px; display: flex; align-items: center;
}
.collapse-btn:hover { color: #94a3b8; background: #2d3548; }

.sidebar-nav {
  flex: 1;
  padding: 12px 8px;
  display: flex;
  flex-direction: column;
  gap: 2px;
  overflow-y: auto;
}
.nav-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 10px 12px;
  border-radius: 8px;
  color: #94a3b8;
  text-decoration: none;
  font-size: 14px;
  transition: all 0.2s;
  white-space: nowrap;
  overflow: hidden;
  border: none;
  background: none;
  cursor: pointer;
  width: 100%;
  text-align: left;
}
.nav-item:hover { background: #2d3548; color: #e2e8f0; }
.nav-item.active { background: #3b82f6; color: white; }
.logout-btn { margin-top: 4px; }
.logout-btn:hover { background: #dc2626 !important; color: white !important; }

.sidebar-footer {
  padding: 8px;
  border-top: 1px solid #2d3548;
}

.main-content {
  flex: 1;
  margin-left: 240px;
  transition: margin-left 0.3s;
  display: flex;
  flex-direction: column;
}
.sidebar.collapsed ~ .main-content { margin-left: 64px; }

.top-header {
  background: white;
  padding: 0 24px;
  height: 64px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  box-shadow: 0 1px 4px rgba(0,0,0,0.08);
  position: sticky;
  top: 0;
  z-index: 50;
}
.page-title { font-size: 20px; font-weight: 600; color: #1e293b; margin: 0; }
.header-right { display: flex; align-items: center; gap: 12px; }
.user-name { font-size: 14px; color: #64748b; }

.content-wrapper { padding: 24px; flex: 1; }
</style>
