from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import (
    Utilisateur, Specialite, Medecin, Patient,
    DossierMedical, RendezVous, Consultation, Ordonnance, Medicament
)


@admin.register(Utilisateur)
class UtilisateurAdmin(UserAdmin):
    list_display = ['username', 'first_name', 'last_name', 'email', 'role', 'is_active']
    list_filter = ['role', 'is_active']
    fieldsets = UserAdmin.fieldsets + (
        ('Informations Cabinet', {'fields': ('role', 'telephone', 'photo')}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Informations Cabinet', {'fields': ('role', 'telephone')}),
    )


@admin.register(Specialite)
class SpecialiteAdmin(admin.ModelAdmin):
    list_display = ['nom', 'description']
    search_fields = ['nom']


class MedicamentInline(admin.TabularInline):
    model = Medicament
    extra = 1


@admin.register(Medecin)
class MedecinAdmin(admin.ModelAdmin):
    list_display = ['__str__', 'specialite', 'numero_ordre', 'disponible', 'tarif_consultation']
    list_filter = ['specialite', 'disponible']
    search_fields = ['utilisateur__first_name', 'utilisateur__last_name', 'numero_ordre']


@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):
    list_display = ['nom', 'prenom', 'date_naissance', 'sexe', 'telephone', 'groupe_sanguin', 'date_inscription']
    list_filter = ['sexe', 'groupe_sanguin', 'actif']
    search_fields = ['nom', 'prenom', 'telephone', 'email']
    date_hierarchy = 'date_inscription'


@admin.register(DossierMedical)
class DossierMedicalAdmin(admin.ModelAdmin):
    list_display = ['patient', 'date_creation']
    search_fields = ['patient__nom', 'patient__prenom']


@admin.register(RendezVous)
class RendezVousAdmin(admin.ModelAdmin):
    list_display = ['patient', 'medecin', 'date_heure', 'motif', 'statut']
    list_filter = ['statut', 'medecin', 'date_heure']
    search_fields = ['patient__nom', 'patient__prenom', 'motif']
    date_hierarchy = 'date_heure'


@admin.register(Consultation)
class ConsultationAdmin(admin.ModelAdmin):
    list_display = ['patient', 'medecin', 'date', 'diagnostic']
    list_filter = ['medecin', 'date']
    search_fields = ['patient__nom', 'diagnostic']
    date_hierarchy = 'date'


@admin.register(Ordonnance)
class OrdonnanceAdmin(admin.ModelAdmin):
    list_display = ['consultation', 'date_emission', 'date_expiration', 'valide']
    list_filter = ['valide', 'date_emission']
    inlines = [MedicamentInline]


@admin.register(Medicament)
class MedicamentAdmin(admin.ModelAdmin):
    list_display = ['nom', 'dosage', 'frequence', 'duree', 'ordonnance']
    search_fields = ['nom']
