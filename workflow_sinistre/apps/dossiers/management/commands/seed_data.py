import random
from datetime import date, timedelta
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from apps.dossiers.models import Dossier, ParametreSysteme
from apps.demandes.models import Demande
from apps.mouvements.models import Mouvement
from django.utils import timezone

User = get_user_model()

TYPES_SINISTRE = ['Accident', 'Incendie', 'Vol', 'Dégât des eaux', 'Catastrophe naturelle', 'Responsabilité civile']
EMPLACEMENTS = ['Rayon A1', 'Rayon A2', 'Rayon B1', 'Rayon B2', 'Rayon C1', 'Sous-sol S1']

NOMS = ['Benali Ahmed', 'Bouali Sara', 'Kaci Mohamed', 'Hamidi Fatima', 'Ziani Karim',
        'Messaoud Leila', 'Brahimi Omar', 'Rezki Nadia', 'Tlemcani Sofiane', 'Boudiaf Amira']


class Command(BaseCommand):
    help = 'Seed initial data for testing'

    def handle(self, *args, **options):
        self.stdout.write('Création des utilisateurs...')

        # Paramètres système
        ParametreSysteme.objects.get_or_create(
            pk=1,
            defaults={
                'delai_retard_jours': 15,
                'types_sinistre': TYPES_SINISTRE,
                'emplacements_archive': EMPLACEMENTS,
                'statuts_personnalises': [],
            }
        )

        users = {}
        user_data = [
            ('redacteur1', 'redacteur1@sinistre.dz', 'Test1234!', 'redacteur', 'Karim', 'Ziani'),
            ('redacteur2', 'redacteur2@sinistre.dz', 'Test1234!', 'redacteur', 'Amira', 'Boudiaf'),
            ('archive1', 'archive1@sinistre.dz', 'Test1234!', 'archive', 'Omar', 'Brahimi'),
            ('admin1', 'admin1@sinistre.dz', 'Test1234!', 'admin', 'Sara', 'Bouali'),
            ('it_admin1', 'it_admin1@sinistre.dz', 'Test1234!', 'it_admin', 'Mohamed', 'Kaci'),
        ]

        for username, email, pwd, role, fn, ln in user_data:
            user, created = User.objects.get_or_create(
                username=username,
                defaults={
                    'email': email,
                    'role': role,
                    'first_name': fn,
                    'last_name': ln,
                    'is_active': True,
                }
            )
            if created:
                user.set_password(pwd)
                user.save()
            users[role] = user
            self.stdout.write(f'  ✓ {username} ({role})')

        self.stdout.write('Création des dossiers...')
        redacteurs = User.objects.filter(role='redacteur')
        dossiers = []

        for i in range(1, 51):
            num = f'SIN-2024-{i:04d}'
            if Dossier.objects.filter(numero_sinistre=num).exists():
                dossiers.append(Dossier.objects.get(numero_sinistre=num))
                continue

            statut = random.choice(['disponible', 'disponible', 'en_circulation', 'en_retard', 'clos'])
            ds = Dossier.objects.create(
                numero_sinistre=num,
                nom_assure=random.choice(NOMS),
                date_sinistre=date(2024, random.randint(1, 12), random.randint(1, 28)),
                type_sinistre=random.choice(TYPES_SINISTRE),
                statut=statut,
                emplacement_archive=random.choice(EMPLACEMENTS),
                redacteur=random.choice(redacteurs),
                date_derniere_sortie=timezone.now() - timedelta(days=random.randint(1, 30))
                    if statut in ('en_circulation', 'en_retard') else None,
            )
            dossiers.append(ds)

        self.stdout.write(f'  ✓ {len(dossiers)} dossiers créés')

        self.stdout.write('Création des demandes...')
        redacteur = User.objects.filter(role='redacteur').first()
        archive_user = User.objects.filter(role='archive').first()

        for dossier in dossiers[:20]:
            if not Demande.objects.filter(dossier=dossier).exists():
                Demande.objects.create(
                    dossier=dossier,
                    demandeur=redacteur,
                    traite_par=archive_user,
                    motif=random.choice(['consultation', 'instruction', 'audience', 'expertise']),
                    urgence=random.choice(['normale', 'urgente', 'tres_urgente']),
                    statut=random.choice(['en_attente', 'approuvee', 'cloturee']),
                )

        self.stdout.write('  ✓ Demandes créées')
        self.stdout.write(self.style.SUCCESS('✅ Seed terminé avec succès!'))
        self.stdout.write('\nComptes de test:')
        for username, email, pwd, role, _, __ in user_data:
            self.stdout.write(f'  {username} / {pwd} ({role})')
