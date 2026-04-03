"""URL configuration for the news_app application."""

from django.urls import path

from .views import (
    approve_article,
    article_list,
    create_article,
    get_articles,
    get_newsletters,
)

urlpatterns = [
    path("", create_article, name="create_article"),
    path("articles/", article_list, name="article_list"),
    path("approve/<int:id>/", approve_article, name="approve_article"),
    path("api/articles/", get_articles, name="get_articles"),
    path("api/newsletters/", get_newsletters, name="get_newsletters"),
]
