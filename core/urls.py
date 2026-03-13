from django.urls import path
from . import views

urlpatterns = [
    path('', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('patients/', views.patient_liste, name='patient_liste'),
    path('patients/nouveau/', views.patient_nouveau, name='patient_nouveau'),
    path('patients/<int:pk>/', views.patient_detail, name='patient_detail'),
    path('patients/<int:pk>/modifier/', views.patient_modifier, name='patient_modifier'),
    path('patients/<int:patient_pk>/dossier/', views.dossier_modifier, name='dossier_modifier'),
    path('medecins/', views.medecin_liste, name='medecin_liste'),
    path('medecins/<int:pk>/', views.medecin_detail, name='medecin_detail'),
    path('rendez-vous/', views.rdv_liste, name='rdv_liste'),
    path('rendez-vous/nouveau/', views.rdv_nouveau, name='rdv_nouveau'),
    path('rendez-vous/<int:pk>/modifier/', views.rdv_modifier, name='rdv_modifier'),
    path('rendez-vous/<int:pk>/annuler/', views.rdv_annuler, name='rdv_annuler'),
    path('rendez-vous/<int:pk>/confirmer/', views.rdv_confirmer, name='rdv_confirmer'),
    path('consultations/', views.consultation_liste, name='consultation_liste'),
    path('consultations/nouvelle/', views.consultation_nouvelle, name='consultation_nouvelle'),
    path('consultations/nouvelle/<int:rdv_pk>/', views.consultation_nouvelle, name='consultation_depuis_rdv'),
    path('consultations/<int:pk>/', views.consultation_detail, name='consultation_detail'),
    path('ordonnances/nouvelle/<int:consultation_pk>/', views.ordonnance_nouvelle, name='ordonnance_nouvelle'),
    path('ordonnances/<int:pk>/', views.ordonnance_detail, name='ordonnance_detail'),
]
