"""
Tests for the Django-only to-do app.

These cover the traditional full-page-reload behavior: every mutating action
(create / toggle / delete) answers with a 302 redirect back to the list. The
htmx-enhanced branch adds a second set of tests for the partial-response path.
"""

from django.test import TestCase
from django.urls import reverse

from .models import Task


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
    def test_get_renders_list_template(self):
        response = self.client.get(reverse("task_list"))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "tasks/task_list.html")

    def test_empty_state_when_no_tasks(self):
        response = self.client.get(reverse("task_list"))
        self.assertContains(response, "No tasks yet")

    def test_create_redirects_and_persists(self):
        response = self.client.post(reverse("task_list"), {"title": "Write tests"})
        self.assertRedirects(response, reverse("task_list"))
        self.assertTrue(Task.objects.filter(title="Write tests").exists())


class TaskToggleViewTests(TestCase):
    def test_toggle_flips_completed_and_redirects(self):
        task = Task.objects.create(title="Toggle me")
        response = self.client.post(reverse("task_toggle", args=[task.pk]))
        self.assertEqual(response.status_code, 302)
        task.refresh_from_db()
        self.assertTrue(task.completed)

        # Toggling again flips it back.
        self.client.post(reverse("task_toggle", args=[task.pk]))
        task.refresh_from_db()
        self.assertFalse(task.completed)


class TaskDeleteViewTests(TestCase):
    def test_delete_removes_task_and_redirects(self):
        task = Task.objects.create(title="Delete me")
        response = self.client.post(reverse("task_delete", args=[task.pk]))
        self.assertEqual(response.status_code, 302)
        self.assertFalse(Task.objects.filter(pk=task.pk).exists())


class PaginationTests(TestCase):
    def test_five_tasks_per_page_with_overflow_to_page_two(self):
        for i in range(6):
            Task.objects.create(title=f"task {i}")

        page_one = self.client.get(reverse("task_list"))
        self.assertEqual(len(page_one.context["tasks"]), 5)

        page_two = self.client.get(reverse("task_list"), {"page": 2})
        self.assertEqual(len(page_two.context["tasks"]), 1)


# --- HTMX-enhanced branch: the partial-response path ---------------------------
#
# The same views answer HTMX requests (HX-Request header) with partial HTML
# instead of a 302. Django's test client maps the header to HTTP_HX_REQUEST.
# The non-HTMX tests above still pass — that's progressive enhancement.

HX = {"HTTP_HX_REQUEST": "true"}


class HtmxCreateTests(TestCase):
    def test_create_returns_list_partial_not_full_page(self):
        response = self.client.post(reverse("task_list"), {"title": "via htmx"}, **HX)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "tasks/partials/task_list.html")
        self.assertContains(response, 'id="task-list"')
        self.assertContains(response, "via htmx")
        # A partial, not the whole document.
        self.assertNotContains(response, "<html")


class HtmxToggleTests(TestCase):
    def test_toggle_returns_single_row_partial(self):
        task = Task.objects.create(title="row swap")
        response = self.client.post(reverse("task_toggle", args=[task.pk]), **HX)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "tasks/partials/task_row.html")
        self.assertContains(response, "task-item")
        self.assertContains(response, "checked")  # now completed
        self.assertNotContains(response, "<html")
        task.refresh_from_db()
        self.assertTrue(task.completed)


class HtmxDeleteTests(TestCase):
    def test_delete_returns_empty_200_and_removes_task(self):
        task = Task.objects.create(title="gone via htmx")
        response = self.client.post(reverse("task_delete", args=[task.pk]), **HX)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.content, b"")
        self.assertFalse(Task.objects.filter(pk=task.pk).exists())


class HtmxPaginationTests(TestCase):
    def test_paged_get_returns_list_partial_not_full_page(self):
        for i in range(6):
            Task.objects.create(title=f"task {i}")

        response = self.client.get(reverse("task_list"), {"page": 2}, **HX)
        self.assertEqual(response.status_code, 200)
        # Pagination links hx-get this view, so it answers with just the list
        # region — not the whole document — to swap into #task-list.
        self.assertTemplateUsed(response, "tasks/partials/task_list.html")
        self.assertContains(response, 'id="task-list"')
        self.assertContains(response, "hx-get")  # the swapped-in links stay HTMX
        self.assertNotContains(response, "<html")
        # Page 2 holds the single overflow row.
        self.assertEqual(len(response.context["tasks"]), 1)

    def test_plain_get_still_returns_full_page(self):
        # No HX-Request header -> the full document, unchanged by the partial path.
        response = self.client.get(reverse("task_list"))
        self.assertTemplateUsed(response, "tasks/task_list.html")
        self.assertContains(response, "<html")


class HtmxLoadedTests(TestCase):
    def test_htmx_cdn_present_on_page(self):
        response = self.client.get(reverse("task_list"))
        self.assertContains(response, "htmx.org")
