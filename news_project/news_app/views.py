"""Views for the news_app application."""

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.mail import send_mass_mail
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from rest_framework.decorators import api_view
from rest_framework.response import Response

from .models import Article, Newsletter
from .serializers import ArticleSerializer, NewsletterSerializer


@login_required
def create_article(request):
    """Allow a journalist to create a new article via POST, or display a form via GET."""
    if request.user.role != "journalist":
        return HttpResponse("Forbidden", status=403)

    if request.method == "POST":
        title = request.POST.get("title", "").strip()
        content = request.POST.get("content", "").strip()

        if not title or not content:
            messages.error(request, "Title and content are required.")
            return render(request, "news_app/create_article.html")

        Article.objects.create(
            title=title,
            content=content,
            journalist=request.user,
            publisher_id=1,
        )
        messages.success(request, "Article submitted for review.")
        return redirect("create_article")

    return render(request, "news_app/create_article.html")


@login_required
def article_list(request):
    """Display all articles for an editor to review and approve."""
    if request.user.role != "editor":
        return HttpResponse("Forbidden", status=403)

    pending_articles = Article.objects.filter(approved=False).select_related(
        "journalist", "publisher"
    )
    approved_articles = Article.objects.filter(approved=True).select_related(
        "journalist", "publisher"
    )

    return render(
        request,
        "news_app/article_list.html",
        {
            "pending_articles": pending_articles,
            "approved_articles": approved_articles,
        },
    )


def _get_subscriber_emails(article):
    """Return a deduplicated list of email addresses for all subscribers of an article.

    Collects emails from users subscribed to either the article's publisher
    or the article's journalist.
    """
    from django.contrib.auth import get_user_model

    User = get_user_model()

    publisher_subscribers = User.objects.filter(
        subscribed_publishers=article.publisher
    ).values_list("email", flat=True)

    journalist_subscribers = User.objects.filter(
        subscribed_journalists=article.journalist
    ).values_list("email", flat=True)

    # Combine and deduplicate, filtering out blank emails
    all_emails = set(publisher_subscribers) | set(journalist_subscribers)
    return [email for email in all_emails if email]


def _send_article_notification(article):
    """Send an email notification about a newly approved article to all subscribers.

    Uses send_mass_mail for efficiency — one connection, one message per recipient.
    Returns the number of emails successfully sent.
    """
    recipient_emails = _get_subscriber_emails(article)

    if not recipient_emails:
        return 0

    subject = f"New Article Published: {article.title}"
    body = (
        f"A new article has been published that you may be interested in.\n\n"
        f"Title: {article.title}\n"
        f"Author: {article.journalist.get_full_name() or article.journalist.username}\n"
        f"Publisher: {article.publisher.name}\n\n"
        f"{article.content}\n\n"
        f"---\n"
        f"You are receiving this email because you subscribed to this publisher or journalist."
    )

    from django.conf import settings

    datatuple = tuple(
        (subject, body, settings.DEFAULT_FROM_EMAIL, [email])
        for email in recipient_emails
    )

    try:
        return send_mass_mail(datatuple, fail_silently=False)
    except Exception as e:
        # Log the error but don't prevent the approval from completing
        print(f"Email notification error: {e}")
        return 0


@login_required
def approve_article(request, id):
    """Allow an editor to review and approve an article by its ID.

    On POST, marks the article as approved and sends email notifications
    to all subscribers of the article's publisher and journalist.
    """
    if request.user.role != "editor":
        return HttpResponse("Forbidden", status=403)

    article = get_object_or_404(Article, id=id)

    if request.method == "POST":
        article.approved = True
        article.save()

        emails_sent = _send_article_notification(article)

        if emails_sent > 0:
            messages.success(
                request,
                f'"{article.title}" approved and {emails_sent} subscriber(s) notified by email.',
            )
        else:
            messages.success(
                request,
                f'"{article.title}" has been approved and published.',
            )

        return redirect("article_list")

    return render(request, "news_app/approve_article.html", {"article": article})


@api_view(["GET"])
def get_articles(request):
    """Return approved articles filtered by the requesting user's subscriptions.

    If the user is authenticated, only articles from their subscribed publishers
    and journalists are returned. Anonymous users receive all approved articles.
    """
    articles = Article.objects.filter(approved=True)

    if request.user.is_authenticated:
        subscribed_publishers = request.user.subscribed_publishers.all()
        subscribed_journalists = request.user.subscribed_journalists.all()

        if subscribed_publishers.exists() or subscribed_journalists.exists():
            articles = articles.filter(
                publisher__in=subscribed_publishers
            ) | articles.filter(journalist__in=subscribed_journalists)

    serializer = ArticleSerializer(articles.distinct(), many=True)
    return Response(serializer.data)


@api_view(["GET"])
def get_newsletters(request):
    """Return newsletters filtered by the requesting user's subscriptions.

    If the user is authenticated, only newsletters from their subscribed publishers
    and journalists are returned. Anonymous users receive all newsletters.
    """
    newsletters = Newsletter.objects.all()

    if request.user.is_authenticated:
        subscribed_publishers = request.user.subscribed_publishers.all()
        subscribed_journalists = request.user.subscribed_journalists.all()

        if subscribed_publishers.exists() or subscribed_journalists.exists():
            newsletters = newsletters.filter(
                publisher__in=subscribed_publishers
            ) | newsletters.filter(journalist__in=subscribed_journalists)

    serializer = NewsletterSerializer(newsletters.distinct(), many=True)
    return Response(serializer.data)
