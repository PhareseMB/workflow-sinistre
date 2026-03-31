import openpyxl
from datetime import datetime
from .models import Dossier

COLONNES_REQUISES = ['numero_sinistre', 'nom_assure', 'date_sinistre', 'type_sinistre']
COLONNES_OPTIONNELLES = ['emplacement_archive', 'description']


def nettoyer_header(valeur):
    if not valeur:
        return ''
    return str(valeur).strip().lower().replace(' ', '_').replace('*', '').strip('_').strip()


def parse_date(value):
    if isinstance(value, datetime):
        return value.date()
    if hasattr(value, 'year'):
        return value
    if isinstance(value, str):
        for fmt in ('%Y-%m-%d', '%d/%m/%Y', '%d-%m-%Y'):
            try:
                return datetime.strptime(value.strip(), fmt).date()
            except ValueError:
                continue
    raise ValueError(f"Format de date invalide: {value}")


def importer_dossiers(fichier, user):
    try:
        wb = openpyxl.load_workbook(fichier, read_only=True, data_only=True)
    except Exception:
        raise ValueError("Fichier Excel invalide ou corrompu.")

    ws = wb.active
    rows = list(ws.iter_rows(values_only=True))

    if not rows:
        raise ValueError("Le fichier est vide.")

    # Nettoyer les headers : supprimer *, espaces, majuscules
    headers = [nettoyer_header(h) for h in rows[0]]

    for col in COLONNES_REQUISES:
        if col not in headers:
            raise ValueError(
                f"Colonne manquante: '{col}'. Colonnes requises: {', '.join(COLONNES_REQUISES)}"
            )

    resultats = {'crees': 0, 'ignores': 0, 'erreurs': []}

    for i, row in enumerate(rows[1:], start=2):
        if not any(row):
            continue
        data = dict(zip(headers, row))
        try:
            numero = str(data.get('numero_sinistre', '') or '').strip()
            nom    = str(data.get('nom_assure', '')    or '').strip()
            type_s = str(data.get('type_sinistre', '')  or '').strip()
            date_raw = data.get('date_sinistre')

            if not numero or not nom or not type_s or not date_raw:
                resultats['erreurs'].append(f"Ligne {i}: champs obligatoires manquants.")
                continue

            if Dossier.objects.filter(numero_sinistre=numero).exists():
                resultats['ignores'] += 1
                continue

            Dossier.objects.create(
                numero_sinistre=numero,
                nom_assure=nom,
                type_sinistre=type_s,
                date_sinistre=parse_date(date_raw),
                emplacement_archive=str(data.get('emplacement_archive', '') or '').strip(),
                description=str(data.get('description', '') or '').strip(),
                created_by=user,
                statut='en_attente',
            )
            resultats['crees'] += 1

        except Exception as e:
            resultats['erreurs'].append(f"Ligne {i}: {str(e)}")

    return resultats
