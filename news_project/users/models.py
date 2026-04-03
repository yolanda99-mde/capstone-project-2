"""Models for the users application."""

from django.contrib.auth.models import AbstractUser, Group
from django.db import models


class CustomUser(AbstractUser):
    """Custom user model extending AbstractUser with role and subscription fields."""

    ROLE_CHOICES = (
        ("reader", "Reader"),
        ("editor", "Editor"),
        ("journalist", "Journalist"),
    )

    role = models.CharField(max_length=20, choices=ROLE_CHOICES)

    # Reader-only fields: subscriptions to publishers and journalists
    subscribed_publishers = models.ManyToManyField(
        "news_app.Publisher",
        blank=True,
        related_name="subscribers",
        help_text="Publishers this reader has subscribed to.",
    )
    subscribed_journalists = models.ManyToManyField(
        "self",
        blank=True,
        symmetrical=False,
        related_name="reader_subscribers",
        help_text="Journalists this reader has subscribed to.",
    )

    # Journalist-only fields: independently published content
    independent_articles = models.ManyToManyField(
        "news_app.Article",
        blank=True,
        related_name="independent_journalists",
        help_text="Articles published independently by this journalist.",
    )

    def save(self, *args, **kwargs):
        """Save the user and automatically assign them to the appropriate group."""
        super().save(*args, **kwargs)

        if self.role:
            group, _ = Group.objects.get_or_create(name=self.role.capitalize())
            self.groups.clear()
            self.groups.add(group)

            # Clear fields that don't apply to this role
            if self.role == "journalist":
                self.subscribed_publishers.clear()
                self.subscribed_journalists.clear()
            elif self.role in ("reader", "editor"):
                self.independent_articles.clear()

    def __str__(self):
        """Return the username as the string representation."""
        return self.username
