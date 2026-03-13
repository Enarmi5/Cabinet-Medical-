from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import (
    Utilisateur, Patient, Medecin, Specialite,
    RendezVous, Consultation, Ordonnance, Medicament, DossierMedical
)


# ============================================================
# FORMULAIRE INSCRIPTION / CRÉATION UTILISATEUR
# ============================================================
class UtilisateurCreationForm(UserCreationForm):
    class Meta:
        model = Utilisateur
        fields = ['username', 'first_name', 'last_name', 'email',
                  'telephone', 'role', 'password1', 'password2']
        widgets = {
            'role': forms.Select(attrs={'class': 'form-select'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            if not isinstance(field.widget, forms.CheckboxInput):
                field.widget.attrs['class'] = 'form-control'


# ============================================================
# FORMULAIRE PATIENT
# ============================================================
class PatientForm(forms.ModelForm):
    class Meta:
        model = Patient
        fields = [
            'nom', 'prenom', 'date_naissance', 'sexe',
            'telephone', 'email', 'adresse', 'groupe_sanguin'
        ]
        widgets = {
            'date_naissance': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'sexe': forms.Select(attrs={'class': 'form-select'}),
            'groupe_sanguin': forms.Select(attrs={'class': 'form-select'}),
            'adresse': forms.Textarea(attrs={'rows': 2, 'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            if not isinstance(field.widget, (forms.Select, forms.Textarea, forms.DateInput)):
                field.widget.attrs['class'] = 'form-control'


# ============================================================
# FORMULAIRE DOSSIER MÉDICAL
# ============================================================
class DossierMedicalForm(forms.ModelForm):
    class Meta:
        model = DossierMedical
        fields = [
            'antecedents_medicaux', 'antecedents_familiaux',
            'allergies', 'maladies_chroniques', 'traitements_en_cours', 'notes'
        ]
        widgets = {f: forms.Textarea(attrs={'rows': 3, 'class': 'form-control'})
                   for f in ['antecedents_medicaux', 'antecedents_familiaux',
                              'allergies', 'maladies_chroniques', 'traitements_en_cours', 'notes']}


# ============================================================
# FORMULAIRE MÉDECIN
# ============================================================
class MedecinForm(forms.ModelForm):
    class Meta:
        model = Medecin
        fields = ['specialite', 'numero_ordre', 'biographie', 'disponible', 'tarif_consultation']
        widgets = {
            'specialite': forms.Select(attrs={'class': 'form-select'}),
            'biographie': forms.Textarea(attrs={'rows': 3, 'class': 'form-control'}),
            'disponible': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            if not isinstance(field.widget, (forms.Select, forms.Textarea, forms.CheckboxInput)):
                field.widget.attrs['class'] = 'form-control'


# ============================================================
# FORMULAIRE RENDEZ-VOUS
# ============================================================
class RendezVousForm(forms.ModelForm):
    class Meta:
        model = RendezVous
        fields = ['patient', 'medecin', 'date_heure', 'motif', 'statut', 'notes']
        widgets = {
            'patient': forms.Select(attrs={'class': 'form-select'}),
            'medecin': forms.Select(attrs={'class': 'form-select'}),
            'date_heure': forms.DateTimeInput(
                attrs={'type': 'datetime-local', 'class': 'form-control'},
                format='%Y-%m-%dT%H:%M'
            ),
            'statut': forms.Select(attrs={'class': 'form-select'}),
            'notes': forms.Textarea(attrs={'rows': 2, 'class': 'form-control'}),
            'motif': forms.TextInput(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['patient'].queryset = Patient.objects.filter(actif=True).order_by('nom')
        self.fields['medecin'].queryset = Medecin.objects.filter(disponible=True)
        self.initial['date_heure'] = ''


# ============================================================
# FORMULAIRE CONSULTATION
# ============================================================
class ConsultationForm(forms.ModelForm):
    class Meta:
        model = Consultation
        fields = [
            'symptomes', 'diagnostic', 'traitement',
            'tension_arterielle', 'poids', 'taille',
            'temperature', 'frequence_cardiaque',
            'examens_demandes', 'notes'
        ]
        widgets = {
            'symptomes': forms.Textarea(attrs={'rows': 3, 'class': 'form-control'}),
            'diagnostic': forms.Textarea(attrs={'rows': 3, 'class': 'form-control'}),
            'traitement': forms.Textarea(attrs={'rows': 3, 'class': 'form-control'}),
            'examens_demandes': forms.Textarea(attrs={'rows': 2, 'class': 'form-control'}),
            'notes': forms.Textarea(attrs={'rows': 2, 'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            if not isinstance(field.widget, forms.Textarea):
                field.widget.attrs['class'] = 'form-control'


# ============================================================
# FORMULAIRE ORDONNANCE
# ============================================================
class OrdonnanceForm(forms.ModelForm):
    class Meta:
        model = Ordonnance
        fields = ['date_expiration', 'instructions_generales']
        widgets = {
            'date_expiration': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'instructions_generales': forms.Textarea(attrs={'rows': 2, 'class': 'form-control'}),
        }


# ============================================================
# FORMULAIRE MÉDICAMENT
# ============================================================
class MedicamentForm(forms.ModelForm):
    class Meta:
        model = Medicament
        fields = ['nom', 'dosage', 'frequence', 'duree', 'instructions']
        widgets = {
            'instructions': forms.Textarea(attrs={'rows': 2, 'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            if not isinstance(field.widget, forms.Textarea):
                field.widget.attrs['class'] = 'form-control'


# Formset pour ajouter plusieurs médicaments d'un coup
MedicamentFormSet = forms.inlineformset_factory(
    Ordonnance, Medicament,
    form=MedicamentForm,
    extra=3,
    can_delete=True
)
