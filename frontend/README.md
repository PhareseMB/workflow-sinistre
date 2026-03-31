# Workflow Sinistre - Frontend

Interface Vue.js 3 pour la gestion des dossiers sinistres.

## Stack
- Vue.js 3 + Vite
- Pinia (state management)
- Vue Router
- Element Plus (UI)
- lucide-vue-next (icônes)
- Axios (API)

## Installation

```bash
cd frontend

# Installer les dépendances
npm install

# Lancer en développement
npm run dev
```

L'application sera disponible sur http://localhost:5173

## Build production
```bash
npm run build
```

## Structure

```
src/
├── views/
│   ├── auth/          # Login
│   ├── dashboard/     # Tableau de bord
│   ├── dossiers/      # Gestion dossiers
│   ├── demandes/      # Gestion demandes
│   ├── mouvements/    # Gestion mouvements
│   ├── analytics/     # Analytics & rapports
│   └── admin/         # Administration IT & Audit
├── components/
│   └── layout/        # AppLayout (sidebar + topbar)
├── store/             # Pinia stores
├── services/          # Services API (Axios)
└── router/            # Vue Router
```

## Rôles et accès
| Rôle | Dashboard | Dossiers | Demandes | Mouvements | Analytics | Admin IT |
|------|-----------|----------|----------|------------|-----------|----------|
| redacteur | ✅ | 📖 | ✅ | ❌ | ❌ | ❌ |
| archive | ✅ | ✅ | ✅ | ✅ | ❌ | ❌ |
| admin | ✅ | ✅ | ✅ | ✅ | ✅ | ❌ |
| it_admin | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
