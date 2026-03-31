import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '@/store/auth'

const routes = [
  {
    path: '/login',
    name: 'Login',
    component: () => import('@/views/auth/LoginView.vue'),
    meta: { public: true }
  },
  {
    path: '/',
    component: () => import('@/components/layout/AppLayout.vue'),
    meta: { requiresAuth: true },
    children: [
      { path: '', redirect: '/dashboard' },
      { path: 'dashboard', name: 'Dashboard', component: () => import('@/views/dashboard/DashboardView.vue') },
      { path: 'dossiers', name: 'Dossiers', component: () => import('@/views/dossiers/DossiersView.vue') },
      { path: 'dossiers/:id', name: 'DossierDetail', component: () => import('@/views/dossiers/DossierDetailView.vue') },
      { path: 'demandes', name: 'Demandes', component: () => import('@/views/demandes/DemandesView.vue') },
      { path: 'mouvements', name: 'Mouvements', component: () => import('@/views/mouvements/MouvementsView.vue'), meta: { roles: ['archive', 'admin', 'it_admin'] } },
      { path: 'analytics', name: 'Analytics', component: () => import('@/views/analytics/AnalyticsView.vue'), meta: { roles: ['admin', 'it_admin'] } },
      { path: 'audit', name: 'Audit', component: () => import('@/views/admin/AuditView.vue'), meta: { roles: ['admin', 'it_admin'] } },
      { path: 'administration', name: 'Administration', component: () => import('@/views/admin/AdministrationView.vue'), meta: { roles: ['it_admin'] } },
      { path: 'profile', name: 'Profile', component: () => import('@/views/profile/ProfileView.vue') },
    ]
  },
  { path: '/:pathMatch(.*)*', redirect: '/dashboard' }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

router.beforeEach(async (to, from, next) => {
  const auth = useAuthStore()
  if (to.meta.public) return next()
  if (!auth.accessToken) return next('/login')
  if (!auth.user) {
    try { await auth.fetchMe() } catch { return next('/login') }
  }
  if (to.meta.roles && !to.meta.roles.includes(auth.user?.role)) return next('/dashboard')
  next()
})

export default router