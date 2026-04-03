"""Serializers for the news_app application."""

from rest_framework import serializers

from .models import Article, Newsletter


class ArticleSerializer(serializers.ModelSerializer):
    """Serialize Article model instances to and from JSON for the REST API."""

    class Meta:
        """Meta options for ArticleSerializer."""

        model = Article
        fields = "__all__"


class NewsletterSerializer(serializers.ModelSerializer):
    """Serialize Newsletter model instances to and from JSON for the REST API."""

    class Meta:
        """Meta options for NewsletterSerializer."""

        model = Newsletter
        fields = "__all__"
