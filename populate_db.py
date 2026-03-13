"""
Script de peuplement de la base de données avec des données de démonstration.
Exécuter avec : python manage.py shell < populate_db.py
Ou :           python populate_db.py  (si le projet est configuré)
"""
import os
import sys
import django
from datetime import date, timedelta, datetime

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'cabinet_medical.settings')
django.setup()

from django.utils import timezone
from core.models import (
    Utilisateur, Specialite, Medecin, Patient, DossierMedical,
    RendezVous, Consultation, Ordonnance, Medicament
)

print("🔄 Création des données de démonstration...")

# ── Spécialités ──────────────────────────────────────────────
specs_data = [
    ('Médecine Générale', 'Soins primaires et prévention'),
    ('Cardiologie', 'Maladies du cœur et des vaisseaux'),
    ('Pédiatrie', 'Médecine de l\'enfant'),
    ('Dermatologie', 'Maladies de la peau'),
    ('Neurologie', 'Système nerveux'),
]
specs = {}
for nom, desc in specs_data:
    s, _ = Specialite.objects.get_or_create(nom=nom, defaults={'description': desc})
    specs[nom] = s
print(f"  ✅ {len(specs)} spécialités créées")

# ── Administrateur ───────────────────────────────────────────
admin, created = Utilisateur.objects.get_or_create(
    username='admin',
    defaults={
        'first_name': 'Admin',
        'last_name': 'Système',
        'email': 'admin@cabinet.ma',
        'role': 'admin',
        'is_staff': True,
        'is_superuser': True,
    }
)
if created:
    admin.set_password('admin123')
    admin.save()
print(f"  ✅ Admin : admin / admin123")

# ── Réceptionniste ───────────────────────────────────────────
recep, created = Utilisateur.objects.get_or_create(
    username='receptionniste',
    defaults={
        'first_name': 'Fatima',
        'last_name': 'Benali',
        'email': 'fatima@cabinet.ma',
        'role': 'receptionniste',
        'telephone': '0612345678',
    }
)
if created:
    recep.set_password('recep123')
    recep.save()
print(f"  ✅ Réceptionniste : receptionniste / recep123")

# ── Médecins ─────────────────────────────────────────────────
medecins_data = [
    ('medecin1', 'Karim', 'El Amrani', 'karim@cabinet.ma', '0611111111', 'Médecine Générale', 'MG-001', 300),
    ('medecin2', 'Sara', 'Bensouda', 'sara@cabinet.ma', '0622222222', 'Cardiologie', 'CA-002', 500),
    ('medecin3', 'Omar', 'Tazi', 'omar@cabinet.ma', '0633333333', 'Pédiatrie', 'PE-003', 350),
]
medecins = {}
for username, prenom, nom, email, tel, spec, num_ordre, tarif in medecins_data:
    user, created = Utilisateur.objects.get_or_create(
        username=username,
        defaults={
            'first_name': prenom, 'last_name': nom,
            'email': email, 'telephone': tel, 'role': 'medecin',
        }
    )
    if created:
        user.set_password('med123')
        user.save()
    med, _ = Medecin.objects.get_or_create(
        utilisateur=user,
        defaults={
            'specialite': specs[spec],
            'numero_ordre': num_ordre,
            'tarif_consultation': tarif,
            'disponible': True,
        }
    )
    medecins[username] = med
print(f"  ✅ {len(medecins)} médecins créés (mot de passe : med123)")

# ── Patients ─────────────────────────────────────────────────
patients_data = [
    ('Alaoui', 'Mohammed', date(1985, 3, 15), 'M', '0661111111', 'mohammed@gmail.com', 'A+'),
    ('Benali', 'Khadija', date(1992, 7, 22), 'F', '0662222222', 'khadija@gmail.com', 'B+'),
    ('Chraibi', 'Youssef', date(1978, 11, 5), 'M', '0663333333', 'youssef@gmail.com', 'O-'),
    ('Douiri', 'Amina', date(2005, 1, 30), 'F', '0664444444', 'amina@gmail.com', 'AB+'),
    ('El Fassi', 'Hassan', date(1960, 6, 10), 'M', '0665555555', 'hassan@gmail.com', 'A-'),
    ('Filali', 'Zineb', date(1998, 9, 18), 'F', '0666666666', 'zineb@gmail.com', 'O+'),
]
patients = []
for nom, prenom, ddn, sexe, tel, email, gs in patients_data:
    p, created = Patient.objects.get_or_create(
        nom=nom, prenom=prenom,
        defaults={
            'date_naissance': ddn, 'sexe': sexe,
            'telephone': tel, 'email': email,
            'groupe_sanguin': gs, 'actif': True,
        }
    )
    if created:
        DossierMedical.objects.get_or_create(
            patient=p,
            defaults={
                'antecedents_medicaux': 'RAS' if nom != 'El Fassi' else 'Diabète de type 2',
                'allergies': 'Pénicilline' if prenom == 'Khadija' else '',
                'maladies_chroniques': 'Diabète' if nom == 'El Fassi' else '',
            }
        )
    patients.append(p)
print(f"  ✅ {len(patients)} patients créés")

# ── Rendez-vous ──────────────────────────────────────────────
now = timezone.now()
rdv_data = [
    (patients[0], medecins['medecin1'], now.replace(hour=9, minute=0) + timedelta(days=0), 'Fièvre et toux', 'confirme'),
    (patients[1], medecins['medecin2'], now.replace(hour=10, minute=30) + timedelta(days=0), 'Douleur thoracique', 'planifie'),
    (patients[2], medecins['medecin1'], now.replace(hour=14, minute=0) + timedelta(days=1), 'Suivi tension artérielle', 'planifie'),
    (patients[3], medecins['medecin3'], now.replace(hour=9, minute=30) + timedelta(days=2), 'Vaccination', 'planifie'),
    (patients[4], medecins['medecin2'], now.replace(hour=11, minute=0) - timedelta(days=3), 'ECG de contrôle', 'termine'),
    (patients[5], medecins['medecin1'], now.replace(hour=15, minute=0) - timedelta(days=7), 'Consultation générale', 'termine'),
]
rdvs = []
for patient, medecin, date_heure, motif, statut in rdv_data:
    rdv, _ = RendezVous.objects.get_or_create(
        patient=patient, medecin=medecin, date_heure=date_heure,
        defaults={'motif': motif, 'statut': statut, 'cree_par': admin}
    )
    rdvs.append(rdv)
print(f"  ✅ {len(rdvs)} rendez-vous créés")

# ── Consultations (pour les RDV terminés) ────────────────────
for rdv in [r for r in rdvs if r.statut == 'termine']:
    c, created = Consultation.objects.get_or_create(
        rendez_vous=rdv,
        defaults={
            'patient': rdv.patient,
            'medecin': rdv.medecin,
            'symptomes': 'Fatigue générale, céphalées légères',
            'diagnostic': 'Grippe saisonnière légère',
            'traitement': 'Repos, hydratation, paracétamol si douleur',
            'tension_arterielle': '120/80',
            'temperature': 38.2,
            'poids': 72.0,
        }
    )
    if created:
        # Créer une ordonnance
        ord_ = Ordonnance.objects.create(
            consultation=c,
            date_expiration=date.today() + timedelta(days=30),
            instructions_generales='Prendre les médicaments après les repas.',
            valide=True,
        )
        Medicament.objects.create(
            ordonnance=ord_, nom='Paracétamol',
            dosage='500mg', frequence='3 fois par jour',
            duree='5 jours', instructions='Ne pas dépasser 4g/jour'
        )
        Medicament.objects.create(
            ordonnance=ord_, nom='Vitamine C',
            dosage='1000mg', frequence='1 fois par jour',
            duree='10 jours', instructions='Le matin'
        )

print("  ✅ Consultations et ordonnances créées")
print()
print("═" * 50)
print("✅ BASE DE DONNÉES PEUPLÉE AVEC SUCCÈS !")
print("═" * 50)
print()
print("  Comptes disponibles :")
print("  ┌─────────────────────┬──────────────┬────────┐")
print("  │ Utilisateur         │ Login        │ Pass   │")
print("  ├─────────────────────┼──────────────┼────────┤")
print("  │ Administrateur      │ admin        │ admin123│")
print("  │ Réceptionniste      │ receptionniste│ recep123│")
print("  │ Dr. El Amrani       │ medecin1     │ med123 │")
print("  │ Dr. Bensouda        │ medecin2     │ med123 │")
print("  │ Dr. Tazi            │ medecin3     │ med123 │")
print("  └─────────────────────┴──────────────┴────────┘")
