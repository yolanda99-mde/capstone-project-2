"""Admin configuration for the users models."""

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import CustomUser


@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    """Admin interface for the CustomUser model."""

    list_display = ("username", "email", "role", "is_staff")
    fieldsets = UserAdmin.fieldsets + (
        (
            "Role & Subscriptions",
            {
                "fields": (
                    "role",
                    "subscribed_publishers",
                    "subscribed_journalists",
                    "independent_articles",
                )
            },
        ),
    )
    filter_horizontal = (
        "subscribed_publishers",
        "subscribed_journalists",
        "independent_articles",
        "groups",
        "user_permissions",
    )
