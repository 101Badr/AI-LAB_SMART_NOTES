from django.test import Client, TestCase
from django.urls import reverse

from .models import Note


class NoteTests(TestCase):
    def setUp(self):
        self.note = Note.objects.create(title="Python lists", body="A list keeps items in order.")

    def test_list_page_shows_the_note(self):
        response = self.client.get(reverse("note_list"))
        self.assertContains(response, "Python lists")

    def test_detail_page_shows_the_body(self):
        response = self.client.get(reverse("note_detail", args=[self.note.pk]))
        self.assertContains(response, "A list keeps items in order.")

    def test_can_create_a_note(self):
        self.client.post(reverse("note_create"), {"title": "Django", "body": "A web framework."})
        self.assertTrue(Note.objects.filter(title="Django").exists())


class NoteEditTests(TestCase):
    def setUp(self):
        self.note = Note.objects.create(title="Original", body="Original text")
        self.edit_url = reverse("note_edit", args=[self.note.pk])
        self.detail_url = reverse("note_detail", args=[self.note.pk])
        self.changes = {"title": "Updated", "body": "Updated text"}

    def test_detail_links_to_edit(self):
        response = self.client.get(self.detail_url)
        self.assertContains(response, f'<a href="{self.edit_url}">Edit</a>', html=True)

    def test_edit_form_is_prefilled(self):
        response = self.client.get(self.edit_url)
        self.assertContains(response, "<h1>Edit note</h1>")
        form = response.context["form"]
        self.assertEqual(form["title"].value(), self.note.title)
        self.assertEqual(form["body"].value(), self.note.body)

    def test_edit_updates_existing_note_and_redirects(self):
        response = self.client.post(self.edit_url, self.changes)
        self.assertRedirects(response, self.detail_url)
        self.assertEqual(Note.objects.count(), 1)
        self.note.refresh_from_db()
        self.assertEqual(self.note.title, self.changes["title"])
        self.assertEqual(self.note.body, self.changes["body"])

    def test_invalid_edit_preserves_original_note(self):
        response = self.client.post(self.edit_url, {"title": "", "body": "Changed"})
        self.assertEqual(response.status_code, 200)
        self.assertIn("title", response.context["form"].errors)
        self.note.refresh_from_db()
        self.assertEqual(self.note.title, "Original")
        self.assertEqual(self.note.body, "Original text")

    def test_missing_note_returns_404(self):
        self.note.delete()
        self.assertEqual(self.client.get(self.edit_url).status_code, 404)
        self.assertEqual(self.client.post(self.edit_url, self.changes).status_code, 404)

    def test_edit_requires_csrf_token(self):
        client = Client(enforce_csrf_checks=True)
        page = client.get(self.edit_url)
        self.assertContains(page, 'name="csrfmiddlewaretoken"')
        response = client.post(self.edit_url, self.changes)
        self.assertEqual(response.status_code, 403)
        self.note.refresh_from_db()
        self.assertEqual(self.note.title, "Original")
