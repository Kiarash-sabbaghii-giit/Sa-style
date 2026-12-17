from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser

@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    list_display = ("username", "first_name", "last_name", "email", "phone", "national_code", "is_staff")
    search_fields = ("username", "first_name", "last_name", "phone", "national_code")
    fieldsets = UserAdmin.fieldsets + (
        ("اطلاعات تکمیلی", {"fields": ("phone", "national_code", "postal_code", "address")}),
    )