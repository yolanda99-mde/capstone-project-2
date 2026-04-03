"""Migration to add subscription and journalist fields to CustomUser."""

from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):
    """Add subscription fields to CustomUser for readers and journalists."""

    dependencies = [
        ("users", "0001_initial"),
        ("news_app", "0002_newsletter"),
    ]

    operations = [
        migrations.AddField(
            model_name="customuser",
            name="subscribed_publishers",
            field=models.ManyToManyField(
                blank=True,
                help_text="Publishers this reader has subscribed to.",
                related_name="subscribers",
                to="news_app.publisher",
            ),
        ),
        migrations.AddField(
            model_name="customuser",
            name="subscribed_journalists",
            field=models.ManyToManyField(
                blank=True,
                help_text="Journalists this reader has subscribed to.",
                related_name="reader_subscribers",
                symmetrical=False,
                to=settings.AUTH_USER_MODEL,
            ),
        ),
        migrations.AddField(
            model_name="customuser",
            name="independent_articles",
            field=models.ManyToManyField(
                blank=True,
                help_text="Articles published independently by this journalist.",
                related_name="independent_journalists",
                to="news_app.article",
            ),
        ),
    ]
