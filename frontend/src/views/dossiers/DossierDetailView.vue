<template>
  <div class="detail-page" v-loading="loading">
    <div class="detail-header">
      <el-button @click="router.back()" link><ArrowLeft :size="18" /> Retour</el-button>
      <div class="header-info" v-if="dossier">
        <h2>{{ dossier.numero_sinistre }} - {{ dossier.nom_assure }}</h2>
        <el-tag :type="statutType(dossier.statut)">{{ statutLabel(dossier.statut) }}</el-tag>
      </div>
    </div>

    <div class="detail-grid" v-if="dossier">
      <div class="info-card">
        <h3 class="card-title"><FileText :size="16" /> Informations dossier</h3>
        <div class="info-row"><span class="info-label">N° Sinistre</span><span>{{ dossier.numero_sinistre }}</span></div>
        <div class="info-row"><span class="info-label">Assuré</span><span>{{ dossier.nom_assure }}</span></div>
        <div class="info-row"><span class="info-label">Date sinistre</span><span>{{ dossier.date_sinistre }}</span></div>
        <div class="info-row"><span class="info-label">Type</span><span>{{ dossier.type_sinistre }}</span></div>
        <div class="info-row"><span class="info-label">Emplacement</span><span>{{ dossier.emplacement_archive || "-" }}</span></div>
        <div class="info-row"><span class="info-label">Créé par</span><span>{{ dossier.created_by_detail?.full_name || dossier.created_by_detail?.username }}</span></div>
        <div class="info-row"><span class="info-label">Créé le</span><span>{{ formatDate(dossier.created_at) }}</span></div>
        <div class="info-row" v-if="dossier.description"><span class="info-label">Description</span><span>{{ dossier.description }}</span></div>
      </div>

      <div class="mouvements-card">
        <h3 class="card-title"><History :size="16" /> Historique des mouvements</h3>
        <div v-if="mouvements.length === 0" class="empty-state">Aucun mouvement enregistré</div>
        <div v-for="m in mouvements" :key="m.id" class="mouvement-item">
          <div class="mv-icon" :class="m.type_mouvement === 'sortie' ? 'out' : 'in'">
            <ArrowUpRight v-if="m.type_mouvement === 'sortie'" :size="16" />
            <ArrowDownLeft v-else :size="16" />
          </div>
          <div class="mv-info">
            <div class="mv-type">{{ m.type_mouvement === 'sortie' ? 'Sortie' : 'Retour' }}</div>
            <div class="mv-meta">{{ m.agent_archive_detail?.full_name }} · {{ formatDate(m.date_mouvement) }}</div>
            <div v-if="m.observation" class="mv-obs">{{ m.observation }}</div>
          </div>
        </div>
      </div>
    </div>

    <div class="demandes-section" v-if="dossier">
      <h3 class="card-title"><ClipboardList :size="16" /> Demandes</h3>
      <div v-if="demandes.length === 0" class="empty-state">Aucune demande pour ce dossier</div>
      <el-table :data="demandes" size="small" v-else>
        <el-table-column prop="demandeur_detail.full_name" label="Demandeur" />
        <el-table-column prop="motif" label="Motif" />
        <el-table-column label="Urgence" width="120">
          <template #default="{row}">
            <el-tag :type="urgenceType(row.urgence)" size="small">{{ urgenceLabel(row.urgence) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="Statut" width="120">
          <template #default="{row}">
            <el-tag :type="statutDemandeType(row.statut)" size="small">{{ row.statut }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="date_demande" label="Date" width="180">
          <template #default="{row}">{{ formatDate(row.date_demande) }}</template>
        </el-table-column>
      </el-table>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { dossiersService } from '@/services/dossiers'
import { mouvementsService } from '@/services/mouvements'
import { demandesService } from '@/services/demandes'
import { ArrowLeft, FileText, History, ClipboardList, ArrowUpRight, ArrowDownLeft } from 'lucide-vue-next'

const route = useRoute()
const router = useRouter()
const loading = ref(false)
const dossier = ref(null)
const mouvements = ref([])
const demandes = ref([])

const statutLabels = { en_attente: 'En attente', en_cours: 'En cours', en_circulation: 'En circulation', en_retard: 'En retard', cloture: 'Clôturé', archive: 'Archivé' }
function statutLabel(s) { return statutLabels[s] || s }
function statutType(s) { return { en_retard: 'danger', en_circulation: 'warning', cloture: 'success', archive: 'info' }[s] || '' }
function urgenceLabel(u) { return { normale: 'Normale', urgente: 'Urgente', tres_urgente: 'Très urgente' }[u] || u }
function urgenceType(u) { return { normale: '', urgente: 'warning', tres_urgente: 'danger' }[u] || '' }
function statutDemandeType(s) { return { approuvee: 'success', refusee: 'danger', traitee: 'primary', annulee: 'info' }[s] || '' }
function formatDate(d) { if (!d) return '-'; return new Date(d).toLocaleDateString('fr-FR', { day: '2-digit', month: '2-digit', year: 'numeric', hour: '2-digit', minute: '2-digit' }) }

onMounted(async () => {
  loading.value = true
  try {
    const id = route.params.id
    const [d, m, dm] = await Promise.all([
      dossiersService.get(id),
      mouvementsService.list({ dossier: id, page_size: 100 }),
      demandesService.list({ dossier: id, page_size: 100 }),
    ])
    dossier.value = d.data
    mouvements.value = m.data.results || m.data
    demandes.value = dm.data.results || dm.data
  } finally { loading.value = false }
})
</script>

<style scoped>
.detail-page { display: flex; flex-direction: column; gap: 20px; }
.detail-header { display: flex; align-items: center; gap: 16px; }
.header-info { display: flex; align-items: center; gap: 12px; }
.header-info h2 { font-size: 20px; font-weight: 700; color: #1e1b4b; }
.detail-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 20px; }
.info-card, .mouvements-card, .demandes-section {
  background: white; border-radius: 12px; padding: 24px; box-shadow: 0 1px 3px rgba(0,0,0,0.07);
}
.card-title { font-size: 15px; font-weight: 700; color: #1e1b4b; margin-bottom: 16px; display: flex; align-items: center; gap: 8px; }
.info-row { display: flex; justify-content: space-between; padding: 10px 0; border-bottom: 1px solid #f3f4f6; font-size: 14px; }
.info-label { color: #6b7280; font-weight: 500; }
.empty-state { text-align: center; color: #9ca3af; padding: 24px; font-size: 14px; }
.mouvement-item { display: flex; gap: 12px; padding: 12px 0; border-bottom: 1px solid #f3f4f6; }
.mv-icon { width: 36px; height: 36px; border-radius: 8px; display: flex; align-items: center; justify-content: center; flex-shrink: 0; }
.mv-icon.out { background: #fef3c7; color: #f59e0b; }
.mv-icon.in { background: #d1fae5; color: #10b981; }
.mv-type { font-weight: 600; font-size: 14px; color: #374151; }
.mv-meta { font-size: 12px; color: #9ca3af; }
.mv-obs { font-size: 13px; color: #6b7280; margin-top: 4px; }
</style>
