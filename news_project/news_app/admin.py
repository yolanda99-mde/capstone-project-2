"""Admin configuration for the news_app models."""

from django.contrib import admin

from .models import Article, Newsletter, Publisher


@admin.register(Publisher)
class PublisherAdmin(admin.ModelAdmin):
    """Admin interface for the Publisher model."""

    list_display = ("id", "name")


@admin.register(Article)
class ArticleAdmin(admin.ModelAdmin):
    """Admin interface for the Article model."""

    list_display = ("id", "title", "approved", "journalist", "publisher")
    list_filter = ("approved",)


@admin.register(Newsletter)
class NewsletterAdmin(admin.ModelAdmin):
    """Admin interface for the Newsletter model."""

    list_display = ("id", "title", "publisher", "journalist", "created_at")
