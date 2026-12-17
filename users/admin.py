from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import CustomUser


@admin.register(CustomUser)
class WorkspaceUserAdmin(UserAdmin):
    fieldsets = (*UserAdmin.fieldsets, ("Depthsphere", {"fields": ("role",)}))
    add_fieldsets = (*UserAdmin.add_fieldsets, ("Depthsphere", {"fields": ("role",)}))
    list_filter = (*UserAdmin.list_filter, "role")
