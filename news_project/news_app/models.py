"""Models for the news_app application."""

from django.conf import settings
from django.db import models


class Publisher(models.Model):
    """Represents a news publisher organisation."""

    name = models.CharField(max_length=255)

    def __str__(self):
        """Return the publisher's name as its string representation."""
        return self.name


class Article(models.Model):
    """Represents a news article written by a journalist."""

    title = models.CharField(max_length=255)
    content = models.TextField()
    approved = models.BooleanField(default=False)
    publisher = models.ForeignKey(Publisher, on_delete=models.CASCADE)
    journalist = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)

    def __str__(self):
        """Return the article title as its string representation."""
        return self.title


class Newsletter(models.Model):
    """Represents a newsletter published by a journalist or publisher."""

    title = models.CharField(max_length=255)
    content = models.TextField()
    publisher = models.ForeignKey(
        Publisher,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="newsletters",
    )
    journalist = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="independent_newsletters",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        """Return the newsletter title as its string representation."""
        return self.title
