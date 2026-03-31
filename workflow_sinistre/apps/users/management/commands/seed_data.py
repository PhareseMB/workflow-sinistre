import random
from datetime import date, timedelta
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.utils import timezone

User = get_user_model()


class Command(BaseCommand):
    help = 'Seed initial data for testing'

    def handle(self, *args, **options):
        from apps.dossiers.models import Dossier
        from apps.demandes.models import Demande
        from apps.mouvements.models import Mouvement
        from apps.administration.models import ParametreSysteme

        self.stdout.write("=== Seed des donnees de test ===\n")

        users_data = [
            {'username': 'admin_user', 'email': 'admin@sinistre.dz', 'first_name': 'Super', 'last_name': 'Admin', 'role': 'admin', 'password': 'Admin@1234'},
            {'username': 'it_admin', 'email': 'itadmin@sinistre.dz', 'first_name': 'IT', 'last_name': 'Admin', 'role': 'it_admin', 'password': 'Admin@1234'},
            {'username': 'archive1', 'email': 'archive1@sinistre.dz', 'first_name': 'Karim', 'last_name': 'Benali', 'role': 'archive', 'password': 'Archive@1234'},
            {'username': 'archive2', 'email': 'archive2@sinistre.dz', 'first_name': 'Fatima', 'last_name': 'Zahra', 'role': 'archive', 'password': 'Archive@1234'},
            {'username': 'redacteur1', 'email': 'red1@sinistre.dz', 'first_name': 'Mohamed', 'last_name': 'Amine', 'role': 'redacteur', 'password': 'Red@12345'},
            {'username': 'redacteur2', 'email': 'red2@sinistre.dz', 'first_name': 'Sara', 'last_name': 'Khelil', 'role': 'redacteur', 'password': 'Red@12345'},
            {'username': 'redacteur3', 'email': 'red3@sinistre.dz', 'first_name': 'Yacine', 'last_name': 'Boumediene', 'role': 'redacteur', 'password': 'Red@12345'},
        ]

        created_users = []
        for ud in users_data:
            password = ud.pop('password')
            user, created = User.objects.get_or_create(username=ud['username'], defaults=ud)
            if created:
                user.set_password(password)
                user.save()
                self.stdout.write(f"  + {user.username} ({user.role})")
            else:
                self.stdout.write(f"  ~ {user.username} (existe)")
            created_users.append(user)

        ParametreSysteme.objects.get_or_create(pk=1, defaults={
            'delai_retard': 30,
            'types_sinistre': ['incendie', 'vol', 'degats_eaux', 'accident'],
            'emplacements_archive': ['Rayon A-1', 'Rayon A-2', 'Rayon B-1', 'Rayon B-2'],
        })

        types = ['incendie', 'vol', 'degats_eaux', 'accident', 'catastrophe_naturelle']
        statuts = ['disponible', 'disponible', 'disponible', 'en_circulation', 'en_retard']
        emplacements = ['Rayon A-1', 'Rayon A-2', 'Rayon B-1', 'Rayon B-2', 'Rayon C-1']
        redacteurs = [u for u in created_users if u.role == 'redacteur']
        archives = [u for u in created_users if u.role == 'archive']
        assures = ['Societe ALPHA', 'M. Brahimi Sofiane', 'SARL BETA', 'Mme Kaci Leila',
                   'SNC GAMMA', 'M. Touati Omar', 'Entreprise DELTA', 'Mme Adli Nadia']

        dossiers = []
        base_date = date(2023, 1, 1)
        for i in range(1, 51):
            num = f"SIN-2024-{i:04d}"
            if not Dossier.objects.filter(numero_sinistre=num).exists():
                d_date = base_date + timedelta(days=random.randint(0, 500))
                statut = random.choice(statuts)
                d = Dossier.objects.create(
                    numero_sinistre=num,
                    nom_assure=random.choice(assures),
                    date_sinistre=d_date,
                    type_sinistre=random.choice(types),
                    statut=statut,
                    emplacement_archive=random.choice(emplacements),
                    description=f"Dossier sinistre numero {i}",
                    created_by=random.choice(redacteurs),
                )
                if statut in ['en_circulation', 'en_retard']:
                    d.date_sortie = timezone.now() - timedelta(days=random.randint(1, 60))
                    d.save(update_fields=['date_sortie'])
                dossiers.append(d)

        self.stdout.write(f"  + {len(dossiers)} dossiers crees")

        motifs = ['consultation', 'traitement', 'expertise', 'archivage']
        urgences = ['normale', 'normale', 'urgente', 'tres_urgente']
        dem_count = 0
        for d in dossiers[:30]:
            Demande.objects.create(
                dossier=d,
                demandeur=random.choice(redacteurs),
                motif=random.choice(motifs),
                urgence=random.choice(urgences),
                statut=random.choice(['en_attente', 'approuvee', 'traitee']),
                description=f"Demande pour {d.numero_sinistre}",
            )
            dem_count += 1
        self.stdout.write(f"  + {dem_count} demandes creees")

        mov_count = 0
        for d in dossiers[:20]:
            Mouvement.objects.create(
                dossier=d,
                type_mouvement='sortie',
                agent_archive=random.choice(archives),
                receptionnaire=random.choice(redacteurs),
                observation='Mouvement de test',
            )
            mov_count += 1
        self.stdout.write(f"  + {mov_count} mouvements crees")

        self.stdout.write(self.style.SUCCESS('\nSEED TERMINE'))
        self.stdout.write('Comptes:')
        self.stdout.write('  admin_user / Admin@1234  (admin)')
        self.stdout.write('  it_admin   / Admin@1234  (it_admin)')
        self.stdout.write('  archive1   / Archive@1234 (archive)')
        self.stdout.write('  redacteur1 / Red@12345   (redacteur)')
