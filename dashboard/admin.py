from django.contrib import admin
from .models import StatistiquesGenerales, StatistiqueEmploye

@admin.register(StatistiquesGenerales)
class StatistiquesGeneralesAdmin(admin.ModelAdmin):
    list_display = ("total_documents", "documents_valides", "documents_en_attente", "mis_a_jour_le")
    def has_add_permission(self, request):
        return False
    def has_delete_permission(self, request, obj=None):
        return False

@admin.register(StatistiqueEmploye)
class StatistiqueEmployeAdmin(admin.ModelAdmin):
    list_display = ("username", "documents_importes", "documents_valides")
    search_fields = ("username",)
