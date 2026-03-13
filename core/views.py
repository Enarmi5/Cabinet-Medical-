from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.db.models import Q, Count
from django.http import HttpResponseForbidden

from .models import (
    Utilisateur, Patient, Medecin, Specialite,
    RendezVous, Consultation, Ordonnance, Medicament, DossierMedical
)
from .forms import (
    UtilisateurCreationForm, PatientForm, MedecinForm, RendezVousForm,
    ConsultationForm, OrdonnanceForm, MedicamentFormSet, DossierMedicalForm
)


# ============================================================
# VUE : TABLEAU DE BORD (accueil après connexion)
# ============================================================
@login_required
def dashboard(request):
    user = request.user
    context = {'user': user}

    # Stats pour l'admin / réceptionniste
    if user.role in ['admin', 'receptionniste']:
        today = timezone.now().date()
        context.update({
            'nb_patients': Patient.objects.filter(actif=True).count(),
            'nb_medecins': Medecin.objects.filter(disponible=True).count(),
            'rdv_today': RendezVous.objects.filter(
                date_heure__date=today
            ).exclude(statut='annule').count(),
            'rdv_recents': RendezVous.objects.select_related('patient', 'medecin').order_by('-date_creation')[:5],
            'patients_recents': Patient.objects.order_by('-date_inscription')[:5],
        })

    # Stats pour un médecin
    elif user.role == 'medecin':
        try:
            medecin = user.medecin_profil
            today = timezone.now().date()
            context.update({
                'medecin': medecin,
                'rdv_today': medecin.rendez_vous.filter(
                    date_heure__date=today
                ).exclude(statut='annule').order_by('date_heure'),
                'nb_consultations': medecin.consultations.count(),
                'nb_patients': medecin.consultations.values('patient').distinct().count(),
            })
        except Exception:
            pass

    # Stats pour un patient
    elif user.role == 'patient':
        try:
            patient = user.patient_profil
            context.update({
                'patient': patient,
                'rdv_a_venir': patient.rendez_vous.filter(
                    date_heure__gte=timezone.now(),
                    statut__in=['planifie', 'confirme']
                ).order_by('date_heure')[:3],
                'consultations_recentes': patient.consultations.order_by('-date')[:3],
            })
        except Exception:
            pass

    return render(request, 'core/dashboard.html', context)


# ============================================================
# AUTHENTIFICATION
# ============================================================
def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            messages.success(request, f'Bienvenue, {user.get_full_name() or user.username} !')
            return redirect('dashboard')
        else:
            messages.error(request, 'Identifiant ou mot de passe incorrect.')
    return render(request, 'registration/login.html')


@login_required
def logout_view(request):
    logout(request)
    messages.info(request, 'Vous avez été déconnecté.')
    return redirect('login')


# ============================================================
# GESTION DES PATIENTS
# ============================================================
@login_required
def patient_liste(request):
    query = request.GET.get('q', '')
    patients = Patient.objects.filter(actif=True)
    if query:
        patients = patients.filter(
            Q(nom__icontains=query) | Q(prenom__icontains=query) |
            Q(telephone__icontains=query) | Q(email__icontains=query)
        )
    patients = patients.order_by('nom', 'prenom')
    return render(request, 'patients/liste.html', {'patients': patients, 'query': query})


@login_required
def patient_detail(request, pk):
    patient = get_object_or_404(Patient, pk=pk)
    dossier = patient.get_dossier()
    consultations = patient.consultations.select_related('medecin').order_by('-date')
    rdv = patient.rendez_vous.select_related('medecin').order_by('-date_heure')[:5]
    ordonnances = Ordonnance.objects.filter(
        consultation__patient=patient
    ).select_related('consultation').order_by('-date_emission')

    return render(request, 'patients/detail.html', {
        'patient': patient,
        'dossier': dossier,
        'consultations': consultations,
        'rdv': rdv,
        'ordonnances': ordonnances,
    })


@login_required
def patient_nouveau(request):
    if request.method == 'POST':
        form = PatientForm(request.POST)
        if form.is_valid():
            patient = form.save()
            # Créer automatiquement le dossier médical
            DossierMedical.objects.create(patient=patient)
            messages.success(request, f'Patient {patient} enregistré avec succès !')
            return redirect('patient_detail', pk=patient.pk)
    else:
        form = PatientForm()
    return render(request, 'patients/form.html', {'form': form, 'titre': 'Nouveau patient'})


@login_required
def patient_modifier(request, pk):
    patient = get_object_or_404(Patient, pk=pk)
    if request.method == 'POST':
        form = PatientForm(request.POST, instance=patient)
        if form.is_valid():
            form.save()
            messages.success(request, 'Patient mis à jour.')
            return redirect('patient_detail', pk=patient.pk)
    else:
        form = PatientForm(instance=patient)
    return render(request, 'patients/form.html', {'form': form, 'titre': 'Modifier patient', 'patient': patient})


@login_required
def dossier_modifier(request, patient_pk):
    patient = get_object_or_404(Patient, pk=patient_pk)
    dossier, created = DossierMedical.objects.get_or_create(patient=patient)
    if request.method == 'POST':
        form = DossierMedicalForm(request.POST, instance=dossier)
        if form.is_valid():
            form.save()
            messages.success(request, 'Dossier médical mis à jour.')
            return redirect('patient_detail', pk=patient.pk)
    else:
        form = DossierMedicalForm(instance=dossier)
    return render(request, 'patients/dossier_form.html', {'form': form, 'patient': patient})


# ============================================================
# GESTION DES MÉDECINS
# ============================================================
@login_required
def medecin_liste(request):
    medecins = Medecin.objects.select_related('utilisateur', 'specialite').filter(disponible=True)
    specialites = Specialite.objects.all()
    spec_filter = request.GET.get('specialite')
    if spec_filter:
        medecins = medecins.filter(specialite_id=spec_filter)
    return render(request, 'medecins/liste.html', {
        'medecins': medecins,
        'specialites': specialites,
        'spec_filter': spec_filter
    })


@login_required
def medecin_detail(request, pk):
    medecin = get_object_or_404(Medecin, pk=pk)
    today = timezone.now().date()
    rdv_today = medecin.rendez_vous.filter(
        date_heure__date=today
    ).exclude(statut='annule').order_by('date_heure')
    consultations_recentes = medecin.consultations.select_related('patient').order_by('-date')[:10]
    return render(request, 'medecins/detail.html', {
        'medecin': medecin,
        'rdv_today': rdv_today,
        'consultations_recentes': consultations_recentes,
    })


# ============================================================
# GESTION DES RENDEZ-VOUS
# ============================================================
@login_required
def rdv_liste(request):
    today = timezone.now().date()
    filtre = request.GET.get('filtre', 'aujourd_hui')
    rdv = RendezVous.objects.select_related('patient', 'medecin')

    if filtre == 'aujourd_hui':
        rdv = rdv.filter(date_heure__date=today)
    elif filtre == 'semaine':
        from datetime import timedelta
        fin_semaine = today + timedelta(days=7)
        rdv = rdv.filter(date_heure__date__range=[today, fin_semaine])
    elif filtre == 'tous':
        rdv = rdv.all()
    elif filtre == 'annules':
        rdv = rdv.filter(statut='annule')

    rdv = rdv.order_by('date_heure')
    return render(request, 'rendez_vous/liste.html', {'rdv': rdv, 'filtre': filtre, 'today': today})


@login_required
def rdv_nouveau(request):
    if request.method == 'POST':
        form = RendezVousForm(request.POST)
        if form.is_valid():
            rdv = form.save(commit=False)
            rdv.cree_par = request.user
            rdv.save()
            messages.success(request, 'Rendez-vous créé avec succès !')
            return redirect('rdv_liste')
    else:
        # Pré-remplir patient si passé en paramètre
        initial = {}
        patient_id = request.GET.get('patient')
        medecin_id = request.GET.get('medecin')
        if patient_id:
            initial['patient'] = patient_id
        if medecin_id:
            initial['medecin'] = medecin_id
        form = RendezVousForm(initial=initial)
    return render(request, 'rendez_vous/form.html', {'form': form, 'titre': 'Nouveau rendez-vous'})


@login_required
def rdv_modifier(request, pk):
    rdv = get_object_or_404(RendezVous, pk=pk)
    if request.method == 'POST':
        form = RendezVousForm(request.POST, instance=rdv)
        if form.is_valid():
            form.save()
            messages.success(request, 'Rendez-vous mis à jour.')
            return redirect('rdv_liste')
    else:
        form = RendezVousForm(instance=rdv)
    return render(request, 'rendez_vous/form.html', {'form': form, 'titre': 'Modifier le rendez-vous', 'rdv': rdv})


@login_required
def rdv_annuler(request, pk):
    rdv = get_object_or_404(RendezVous, pk=pk)
    rdv.annuler()
    messages.warning(request, 'Rendez-vous annulé.')
    return redirect('rdv_liste')


@login_required
def rdv_confirmer(request, pk):
    rdv = get_object_or_404(RendezVous, pk=pk)
    rdv.confirmer()
    messages.success(request, 'Rendez-vous confirmé.')
    return redirect('rdv_liste')


# ============================================================
# GESTION DES CONSULTATIONS
# ============================================================
@login_required
def consultation_nouvelle(request, rdv_pk=None):
    rdv = None
    initial = {}
    if rdv_pk:
        rdv = get_object_or_404(RendezVous, pk=rdv_pk)
        initial = {'patient': rdv.patient, 'medecin': rdv.medecin}

    if request.method == 'POST':
        form = ConsultationForm(request.POST)
        if form.is_valid():
            consultation = form.save(commit=False)
            if rdv:
                consultation.patient = rdv.patient
                consultation.medecin = rdv.medecin
                consultation.rendez_vous = rdv
                rdv.statut = 'termine'
                rdv.save()
            else:
                patient_id = request.POST.get('patient_id')
                medecin_id = request.POST.get('medecin_id')
                consultation.patient = get_object_or_404(Patient, pk=patient_id)
                consultation.medecin = get_object_or_404(Medecin, pk=medecin_id)
            consultation.save()
            messages.success(request, 'Consultation enregistrée !')
            return redirect('ordonnance_nouvelle', consultation_pk=consultation.pk)
    else:
        form = ConsultationForm()

    patients = Patient.objects.filter(actif=True).order_by('nom')
    medecins = Medecin.objects.filter(disponible=True)
    return render(request, 'consultations/form.html', {
        'form': form, 'rdv': rdv, 'patients': patients, 'medecins': medecins
    })


@login_required
def consultation_detail(request, pk):
    consultation = get_object_or_404(Consultation, pk=pk)
    try:
        ordonnance = consultation.ordonnance
    except Ordonnance.DoesNotExist:
        ordonnance = None
    return render(request, 'consultations/detail.html', {
        'consultation': consultation,
        'ordonnance': ordonnance,
    })


@login_required
def consultation_liste(request):
    consultations = Consultation.objects.select_related('patient', 'medecin').order_by('-date')
    query = request.GET.get('q', '')
    if query:
        consultations = consultations.filter(
            Q(patient__nom__icontains=query) | Q(patient__prenom__icontains=query)
        )
    return render(request, 'consultations/liste.html', {
        'consultations': consultations, 'query': query
    })


# ============================================================
# GESTION DES ORDONNANCES
# ============================================================
@login_required
def ordonnance_nouvelle(request, consultation_pk):
    consultation = get_object_or_404(Consultation, pk=consultation_pk)

    # Vérifier si une ordonnance existe déjà
    try:
        existing = consultation.ordonnance
        return redirect('ordonnance_detail', pk=existing.pk)
    except Ordonnance.DoesNotExist:
        pass

    if request.method == 'POST':
        form = OrdonnanceForm(request.POST)
        formset = MedicamentFormSet(request.POST)
        if form.is_valid() and formset.is_valid():
            ordonnance = form.save(commit=False)
            ordonnance.consultation = consultation
            ordonnance.save()
            formset.instance = ordonnance
            formset.save()
            messages.success(request, 'Ordonnance créée avec succès !')
            return redirect('ordonnance_detail', pk=ordonnance.pk)
    else:
        form = OrdonnanceForm()
        formset = MedicamentFormSet()

    return render(request, 'consultations/ordonnance_form.html', {
        'form': form,
        'formset': formset,
        'consultation': consultation,
    })


@login_required
def ordonnance_detail(request, pk):
    ordonnance = get_object_or_404(Ordonnance, pk=pk)
    return render(request, 'consultations/ordonnance_detail.html', {'ordonnance': ordonnance})
