from django.contrib import admin
from django.urls import path
from django.contrib.auth import views as auth_views
from dashboard import views

urlpatterns = [
    path("admin/", admin.site.urls),
    path("connexion/", auth_views.LoginView.as_view(
        template_name="dashboard/connexion.html",
        redirect_authenticated_user=True,
    ), name="connexion"),
    path("deconnexion/", auth_views.LogoutView.as_view(), name="deconnexion"),
    path("", views.tableau_de_bord, name="tableau_de_bord"),
    path("api/synchroniser/", views.api_synchroniser, name="api_synchroniser"),
]
