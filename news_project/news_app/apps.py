"""App configuration for the news_app application."""

from django.apps import AppConfig


class NewsAppConfig(AppConfig):
    """Configuration class for the news_app Django application."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "news_app"
