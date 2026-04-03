"""Automated unit tests for the news_app RESTful API."""

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient

from .models import Article, Newsletter, Publisher

User = get_user_model()


class BaseTestCase(TestCase):
    """Base test case that sets up shared fixtures for all API tests."""

    def setUp(self):
        """Create publishers, users, and articles used across tests."""
        self.client = APIClient()

        # Create publishers
        self.publisher_a = Publisher.objects.create(name="Publisher A")
        self.publisher_b = Publisher.objects.create(name="Publisher B")

        # Create journalist users
        self.journalist_a = User.objects.create_user(
            username="journalist_a",
            password="testpass123",
            email="journo_a@example.com",
            role="journalist",
        )
        self.journalist_b = User.objects.create_user(
            username="journalist_b",
            password="testpass123",
            email="journo_b@example.com",
            role="journalist",
        )

        # Create a reader subscribed to publisher_a and journalist_a
        self.reader = User.objects.create_user(
            username="reader",
            password="testpass123",
            email="reader@example.com",
            role="reader",
        )
        self.reader.subscribed_publishers.add(self.publisher_a)
        self.reader.subscribed_journalists.add(self.journalist_a)

        # Create a reader with no subscriptions
        self.unsubscribed_reader = User.objects.create_user(
            username="unsubscribed_reader",
            password="testpass123",
            email="unsub@example.com",
            role="reader",
        )

        # Create an editor
        self.editor = User.objects.create_user(
            username="editor",
            password="testpass123",
            email="editor@example.com",
            role="editor",
        )

        # Create articles
        self.article_a = Article.objects.create(
            title="Article from Publisher A",
            content="Content A",
            approved=True,
            publisher=self.publisher_a,
            journalist=self.journalist_a,
        )
        self.article_b = Article.objects.create(
            title="Article from Publisher B",
            content="Content B",
            approved=True,
            publisher=self.publisher_b,
            journalist=self.journalist_b,
        )
        self.pending_article = Article.objects.create(
            title="Pending Article",
            content="Not yet approved",
            approved=False,
            publisher=self.publisher_a,
            journalist=self.journalist_a,
        )

        # Create newsletters
        self.newsletter_a = Newsletter.objects.create(
            title="Newsletter from Publisher A",
            content="Newsletter content A",
            publisher=self.publisher_a,
        )
        self.newsletter_b = Newsletter.objects.create(
            title="Newsletter from Journalist A",
            content="Newsletter content B",
            journalist=self.journalist_a,
        )
        self.newsletter_c = Newsletter.objects.create(
            title="Newsletter from Publisher B",
            content="Newsletter content C",
            publisher=self.publisher_b,
        )


class ArticleAPITest(BaseTestCase):
    """Tests for the /api/articles/ endpoint."""

    def test_unauthenticated_user_sees_all_approved_articles(self):
        """Anonymous users should receive all approved articles."""
        response = self.client.get(reverse("get_articles"))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        titles = [a["title"] for a in response.data]
        self.assertIn("Article from Publisher A", titles)
        self.assertIn("Article from Publisher B", titles)

    def test_unauthenticated_user_does_not_see_pending_articles(self):
        """Anonymous users should not see unapproved articles."""
        response = self.client.get(reverse("get_articles"))
        titles = [a["title"] for a in response.data]
        self.assertNotIn("Pending Article", titles)

    def test_subscribed_reader_sees_only_subscribed_articles(self):
        """A reader with subscriptions should only receive articles from those sources."""
        self.client.force_authenticate(user=self.reader)
        response = self.client.get(reverse("get_articles"))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        titles = [a["title"] for a in response.data]
        self.assertIn("Article from Publisher A", titles)
        self.assertNotIn("Article from Publisher B", titles)

    def test_subscribed_reader_does_not_see_pending_articles(self):
        """A subscribed reader should not see unapproved articles from their subscriptions."""
        self.client.force_authenticate(user=self.reader)
        response = self.client.get(reverse("get_articles"))
        titles = [a["title"] for a in response.data]
        self.assertNotIn("Pending Article", titles)

    def test_unsubscribed_reader_sees_all_approved_articles(self):
        """A reader with no subscriptions should receive all approved articles."""
        self.client.force_authenticate(user=self.unsubscribed_reader)
        response = self.client.get(reverse("get_articles"))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2)

    def test_reader_subscribed_to_journalist_sees_their_articles(self):
        """A reader subscribed to a journalist should see that journalist's articles."""
        # Subscribe only to journalist_b, not their publisher
        reader2 = User.objects.create_user(
            username="reader2", password="pass", role="reader"
        )
        reader2.subscribed_journalists.add(self.journalist_b)
        self.client.force_authenticate(user=reader2)
        response = self.client.get(reverse("get_articles"))
        titles = [a["title"] for a in response.data]
        self.assertIn("Article from Publisher B", titles)
        self.assertNotIn("Article from Publisher A", titles)

    def test_api_returns_200_status(self):
        """The articles API endpoint should always return HTTP 200."""
        response = self.client.get(reverse("get_articles"))
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_api_response_contains_expected_fields(self):
        """Each article in the response should contain the required fields."""
        response = self.client.get(reverse("get_articles"))
        self.assertTrue(len(response.data) > 0)
        article = response.data[0]
        self.assertIn("id", article)
        self.assertIn("title", article)
        self.assertIn("content", article)
        self.assertIn("approved", article)
        self.assertIn("publisher", article)
        self.assertIn("journalist", article)


class NewsletterAPITest(BaseTestCase):
    """Tests for the /api/newsletters/ endpoint."""

    def test_unauthenticated_user_sees_all_newsletters(self):
        """Anonymous users should receive all newsletters."""
        response = self.client.get(reverse("get_newsletters"))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 3)

    def test_subscribed_reader_sees_only_subscribed_newsletters(self):
        """A reader with subscriptions should only see newsletters from those sources."""
        self.client.force_authenticate(user=self.reader)
        response = self.client.get(reverse("get_newsletters"))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        titles = [n["title"] for n in response.data]
        self.assertIn("Newsletter from Publisher A", titles)
        self.assertIn("Newsletter from Journalist A", titles)
        self.assertNotIn("Newsletter from Publisher B", titles)

    def test_newsletter_api_returns_200_status(self):
        """The newsletters API endpoint should always return HTTP 200."""
        response = self.client.get(reverse("get_newsletters"))
        self.assertEqual(response.status_code, status.HTTP_200_OK)


class ApprovalWorkflowTest(BaseTestCase):
    """Tests for the article approval workflow."""

    def test_editor_can_approve_article(self):
        """An editor should be able to approve a pending article."""
        self.client.force_login(self.editor)
        response = self.client.post(
            reverse("approve_article", args=[self.pending_article.id])
        )
        self.pending_article.refresh_from_db()
        self.assertTrue(self.pending_article.approved)

    def test_non_editor_cannot_approve_article(self):
        """A journalist should receive a 403 Forbidden when trying to approve an article."""
        self.client.force_login(self.journalist_a)
        response = self.client.post(
            reverse("approve_article", args=[self.pending_article.id])
        )
        self.assertEqual(response.status_code, 403)
        self.pending_article.refresh_from_db()
        self.assertFalse(self.pending_article.approved)

    def test_unauthenticated_user_cannot_approve_article(self):
        """An unauthenticated user should be redirected away from the approval page."""
        response = self.client.post(
            reverse("approve_article", args=[self.pending_article.id])
        )
        self.assertNotEqual(response.status_code, 200)
        self.pending_article.refresh_from_db()
        self.assertFalse(self.pending_article.approved)


class UserRoleTest(BaseTestCase):
    """Tests for user role and group assignment."""

    def test_journalist_is_assigned_journalist_group(self):
        """A journalist user should automatically be placed in the Journalist group."""
        groups = self.journalist_a.groups.values_list("name", flat=True)
        self.assertIn("Journalist", groups)

    def test_reader_is_assigned_reader_group(self):
        """A reader user should automatically be placed in the Reader group."""
        groups = self.reader.groups.values_list("name", flat=True)
        self.assertIn("Reader", groups)

    def test_editor_is_assigned_editor_group(self):
        """An editor user should automatically be placed in the Editor group."""
        groups = self.editor.groups.values_list("name", flat=True)
        self.assertIn("Editor", groups)

    def test_reader_can_subscribe_to_publisher(self):
        """A reader should be able to subscribe to a publisher."""
        self.assertIn(self.publisher_a, self.reader.subscribed_publishers.all())

    def test_reader_can_subscribe_to_journalist(self):
        """A reader should be able to subscribe to a journalist."""
        self.assertIn(self.journalist_a, self.reader.subscribed_journalists.all())
