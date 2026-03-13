from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils import timezone


# ============================================================
# MODÈLE UTILISATEUR PERSONNALISÉ
# Étend le modèle User de Django avec un rôle
# ============================================================
class Utilisateur(AbstractUser):
    ROLE_CHOICES = [
        ('admin', 'Administrateur'),
        ('medecin', 'Médecin'),
        ('receptionniste', 'Réceptionniste'),
        ('patient', 'Patient'),
    ]
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='patient')
    telephone = models.CharField(max_length=20, blank=True)
    photo = models.ImageField(upload_to='photos/', blank=True, null=True)

    def __str__(self):
        return f"{self.get_full_name()} ({self.get_role_display()})"

    def is_medecin(self):
        return self.role == 'medecin'

    def is_receptionniste(self):
        return self.role == 'receptionniste'

    def is_admin_cabinet(self):
        return self.role == 'admin'

    def is_patient(self):
        return self.role == 'patient'


# ============================================================
# SPÉCIALITÉ MÉDICALE
# ============================================================
class Specialite(models.Model):
    nom = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)

    class Meta:
        verbose_name = "Spécialité"
        ordering = ['nom']

    def __str__(self):
        return self.nom


# ============================================================
# MÉDECIN
# ============================================================
class Medecin(models.Model):
    utilisateur = models.OneToOneField(
        Utilisateur, on_delete=models.CASCADE, related_name='medecin_profil'
    )
    specialite = models.ForeignKey(
        Specialite, on_delete=models.SET_NULL, null=True, related_name='medecins'
    )
    numero_ordre = models.CharField(max_length=50, unique=True)
    biographie = models.TextField(blank=True)
    disponible = models.BooleanField(default=True)
    tarif_consultation = models.DecimalField(max_digits=8, decimal_places=2, default=0)

    class Meta:
        verbose_name = "Médecin"
        ordering = ['utilisateur__last_name']

    def __str__(self):
        return f"Dr. {self.utilisateur.get_full_name()}"

    def get_planning_jour(self, date=None):
        if date is None:
            date = timezone.now().date()
        return self.rendez_vous.filter(
            date_heure__date=date
        ).exclude(statut='annule').order_by('date_heure')


# ============================================================
# PATIENT
# ============================================================
class Patient(models.Model):
    SEXE_CHOICES = [('M', 'Masculin'), ('F', 'Féminin'), ('A', 'Autre')]
    GROUPE_SANGUIN_CHOICES = [
        ('A+', 'A+'), ('A-', 'A-'), ('B+', 'B+'), ('B-', 'B-'),
        ('AB+', 'AB+'), ('AB-', 'AB-'), ('O+', 'O+'), ('O-', 'O-'),
        ('?', 'Inconnu'),
    ]

    utilisateur = models.OneToOneField(
        Utilisateur, on_delete=models.CASCADE, related_name='patient_profil',
        null=True, blank=True
    )
    nom = models.CharField(max_length=100)
    prenom = models.CharField(max_length=100)
    date_naissance = models.DateField()
    sexe = models.CharField(max_length=1, choices=SEXE_CHOICES)
    telephone = models.CharField(max_length=20)
    email = models.EmailField(blank=True)
    adresse = models.TextField(blank=True)
    groupe_sanguin = models.CharField(max_length=3, choices=GROUPE_SANGUIN_CHOICES, default='?')
    date_inscription = models.DateField(auto_now_add=True)
    actif = models.BooleanField(default=True)

    class Meta:
        verbose_name = "Patient"
        ordering = ['nom', 'prenom']

    def __str__(self):
        return f"{self.nom} {self.prenom}"

    def get_age(self):
        today = timezone.now().date()
        age = today.year - self.date_naissance.year
        if (today.month, today.day) < (self.date_naissance.month, self.date_naissance.day):
            age -= 1
        return age

    def get_dossier(self):
        try:
            return self.dossier_medical
        except DossierMedical.DoesNotExist:
            return None


# ============================================================
# DOSSIER MÉDICAL
# ============================================================
class DossierMedical(models.Model):
    patient = models.OneToOneField(
        Patient, on_delete=models.CASCADE, related_name='dossier_medical'
    )
    date_creation = models.DateField(auto_now_add=True)
    antecedents_medicaux = models.TextField(blank=True, verbose_name="Antécédents médicaux")
    antecedents_familiaux = models.TextField(blank=True, verbose_name="Antécédents familiaux")
    allergies = models.TextField(blank=True)
    maladies_chroniques = models.TextField(blank=True, verbose_name="Maladies chroniques")
    traitements_en_cours = models.TextField(blank=True, verbose_name="Traitements en cours")
    notes = models.TextField(blank=True)

    class Meta:
        verbose_name = "Dossier médical"

    def __str__(self):
        return f"Dossier de {self.patient}"

    def get_derniere_consultation(self):
        return self.patient.consultations.order_by('-date').first()


# ============================================================
# RENDEZ-VOUS
# ============================================================
class RendezVous(models.Model):
    STATUT_CHOICES = [
        ('planifie', 'Planifié'),
        ('confirme', 'Confirmé'),
        ('en_cours', 'En cours'),
        ('termine', 'Terminé'),
        ('annule', 'Annulé'),
        ('absent', 'Patient absent'),
    ]

    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='rendez_vous')
    medecin = models.ForeignKey(Medecin, on_delete=models.CASCADE, related_name='rendez_vous')
    date_heure = models.DateTimeField()
    motif = models.CharField(max_length=200)
    statut = models.CharField(max_length=20, choices=STATUT_CHOICES, default='planifie')
    notes = models.TextField(blank=True)
    date_creation = models.DateTimeField(auto_now_add=True)
    cree_par = models.ForeignKey(
        Utilisateur, on_delete=models.SET_NULL, null=True, related_name='rdv_crees'
    )

    class Meta:
        verbose_name = "Rendez-vous"
        verbose_name_plural = "Rendez-vous"
        ordering = ['-date_heure']

    def __str__(self):
        return f"RDV {self.patient} avec {self.medecin} le {self.date_heure.strftime('%d/%m/%Y %H:%M')}"

    def confirmer(self):
        self.statut = 'confirme'
        self.save()

    def annuler(self):
        self.statut = 'annule'
        self.save()


# ============================================================
# CONSULTATION
# ============================================================
class Consultation(models.Model):
    rendez_vous = models.OneToOneField(
        RendezVous, on_delete=models.CASCADE, related_name='consultation', null=True, blank=True
    )
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='consultations')
    medecin = models.ForeignKey(Medecin, on_delete=models.CASCADE, related_name='consultations')
    date = models.DateTimeField(auto_now_add=True)

    # Constantes vitales
    tension_arterielle = models.CharField(max_length=20, blank=True, verbose_name="Tension artérielle")
    poids = models.FloatField(null=True, blank=True, verbose_name="Poids (kg)")
    taille = models.FloatField(null=True, blank=True, verbose_name="Taille (cm)")
    temperature = models.FloatField(null=True, blank=True, verbose_name="Température (°C)")
    frequence_cardiaque = models.IntegerField(null=True, blank=True, verbose_name="Fréquence cardiaque (bpm)")

    # Contenu médical
    symptomes = models.TextField(verbose_name="Symptômes")
    diagnostic = models.TextField(verbose_name="Diagnostic")
    traitement = models.TextField(blank=True, verbose_name="Traitement prescrit")
    examens_demandes = models.TextField(blank=True, verbose_name="Examens demandés")
    notes = models.TextField(blank=True)

    class Meta:
        verbose_name = "Consultation"
        ordering = ['-date']

    def __str__(self):
        return f"Consultation {self.patient} - {self.date.strftime('%d/%m/%Y')}"

    def get_imc(self):
        if self.poids and self.taille:
            taille_m = self.taille / 100
            return round(self.poids / (taille_m ** 2), 1)
        return None


# ============================================================
# ORDONNANCE
# ============================================================
class Ordonnance(models.Model):
    consultation = models.OneToOneField(
        Consultation, on_delete=models.CASCADE, related_name='ordonnance'
    )
    date_emission = models.DateField(auto_now_add=True)
    date_expiration = models.DateField(null=True, blank=True)
    instructions_generales = models.TextField(blank=True, verbose_name="Instructions générales")
    valide = models.BooleanField(default=True)

    class Meta:
        verbose_name = "Ordonnance"
        ordering = ['-date_emission']

    def __str__(self):
        return f"Ordonnance du {self.date_emission} - {self.consultation.patient}"


# ============================================================
# MÉDICAMENT (ligne d'ordonnance)
# ============================================================
class Medicament(models.Model):
    ordonnance = models.ForeignKey(
        Ordonnance, on_delete=models.CASCADE, related_name='medicaments'
    )
    nom = models.CharField(max_length=200, verbose_name="Nom du médicament")
    dosage = models.CharField(max_length=100, verbose_name="Dosage")
    frequence = models.CharField(max_length=100, verbose_name="Fréquence de prise")
    duree = models.CharField(max_length=100, verbose_name="Durée du traitement")
    instructions = models.TextField(blank=True, verbose_name="Instructions particulières")

    class Meta:
        verbose_name = "Médicament"

    def __str__(self):
        return f"{self.nom} - {self.dosage}"
