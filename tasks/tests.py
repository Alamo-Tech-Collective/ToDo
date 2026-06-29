"""
Tests for the Django + HTMX to-do app.

The first GET returns a full page; every mutation (create / toggle / delete)
returns an HTMX fragment, so those views answer with a 200 and a partial rather
than a redirect. A couple of tests assert the partial template directly.
"""

from django.test import TestCase
from django.urls import reverse

from .models import Task

# HTMX sets this header on every request it makes; some views branch on it.
HTMX = {"HTTP_HX_REQUEST": "true"}


class TaskModelTests(TestCase):
    def test_str_is_title(self):
        task = Task.objects.create(title="Buy coffee")
        self.assertEqual(str(task), "Buy coffee")

    def test_defaults_to_incomplete(self):
        task = Task.objects.create(title="Ship the thing")
        self.assertFalse(task.completed)

    def test_ordering_is_newest_first(self):
        first = Task.objects.create(title="first")
        second = Task.objects.create(title="second")
        # Meta.ordering = ['-created_at'] -> most recent comes back first.
        self.assertEqual(list(Task.objects.all()), [second, first])


class TaskListViewTests(TestCase):
    def test_get_renders_full_page(self):
        response = self.client.get(reverse("task_list"))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "tasks/task_list.html")

    def test_empty_state_when_no_tasks(self):
        response = self.client.get(reverse("task_list"))
        self.assertContains(response, "No tasks yet")

    def test_htmx_get_returns_list_partial_only(self):
        response = self.client.get(reverse("task_list"), **HTMX)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "tasks/partials/task_list.html")
        self.assertTemplateNotUsed(response, "tasks/task_list.html")

    def test_create_persists_and_returns_list_partial(self):
        response = self.client.post(
            reverse("task_list"), {"title": "Write tests"}, **HTMX
        )
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "tasks/partials/task_list.html")
        self.assertContains(response, "Write tests")
        self.assertTrue(Task.objects.filter(title="Write tests").exists())


class TaskToggleViewTests(TestCase):
    def test_toggle_flips_completed_and_returns_row(self):
        task = Task.objects.create(title="Toggle me")
        response = self.client.post(reverse("task_toggle", args=[task.pk]), **HTMX)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "tasks/partials/task_row.html")
        task.refresh_from_db()
        self.assertTrue(task.completed)

        # Toggling again flips it back.
        self.client.post(reverse("task_toggle", args=[task.pk]), **HTMX)
        task.refresh_from_db()
        self.assertFalse(task.completed)


class TaskDeleteViewTests(TestCase):
    def test_delete_removes_task_and_returns_empty_200(self):
        task = Task.objects.create(title="Delete me")
        response = self.client.post(reverse("task_delete", args=[task.pk]), **HTMX)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.content, b"")
        self.assertFalse(Task.objects.filter(pk=task.pk).exists())


class PaginationTests(TestCase):
    def test_five_tasks_per_page_with_overflow_to_page_two(self):
        for i in range(6):
            Task.objects.create(title=f"task {i}")

        page_one = self.client.get(reverse("task_list"))
        self.assertEqual(len(page_one.context["tasks"]), 5)

        page_two = self.client.get(reverse("task_list"), {"page": 2})
        self.assertEqual(len(page_two.context["tasks"]), 1)
