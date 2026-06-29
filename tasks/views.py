from django.shortcuts import render, get_object_or_404
from django.http import HttpResponse
from django.views.decorators.http import require_http_methods
from django.core.paginator import Paginator
from .models import Task
from .forms import TaskForm


# A note on this file for the workshop:
#
# This is a Django + HTMX app. The browser loads one full HTML page on the first
# request; after that, HTMX swaps in small fragments instead of reloading. So most
# views return a *partial* template (just the piece that changed) rather than a
# whole page. The only full-page render is the initial GET of task_list — every
# other response is a fragment HTMX drops into the DOM.


def task_list(request):
    """
    The home view.

    GET (normal navigation) -> the full page.
    GET (HTMX, e.g. a pagination link) -> just the list region.
    POST (add a task) -> the re-rendered list region.
    """
    if request.method == "POST":
        form = TaskForm(request.POST)
        if form.is_valid():
            form.save()
        # A new task is newest-first, so it lands at the top of page 1 and bumps
        # the 5th row off. Re-render the whole list region instead of appending a
        # single row — keeps pagination honest.
        tasks = Paginator(Task.objects.all(), 5).get_page(1)
        return render(request, "tasks/partials/task_list.html", {"tasks": tasks})

    paginator = Paginator(Task.objects.all(), 5)
    tasks = paginator.get_page(request.GET.get("page"))

    # Pagination links use hx-get, so swap just the list region instead of
    # serving the whole page. hx-push-url keeps the ?page= in the address bar.
    if request.headers.get("HX-Request"):
        return render(request, "tasks/partials/task_list.html", {"tasks": tasks})

    return render(
        request,
        "tasks/task_list.html",
        {"tasks": tasks, "form": TaskForm()},
    )


@require_http_methods(["POST"])
def task_toggle(request, pk):
    """Flip a task's completion status and swap just that row back in."""
    task = get_object_or_404(Task, pk=pk)
    task.completed = not task.completed
    task.save()

    # The toggle changes a single row — re-render just that <li>. `page` rides
    # along so the row's toggle/delete links keep pointing at the current page.
    page = request.GET.get("page", "1")
    return render(request, "tasks/partials/task_row.html", {"task": task, "page": page})


@require_http_methods(["POST"])
def task_delete(request, pk):
    """Delete a task. hx-swap='delete' removes the row client-side."""
    task = get_object_or_404(Task, pk=pk)
    task.delete()

    # hx-swap="delete" drops the <li> for us, so a bare 200 is all we owe.
    # Workshop note: the "Page X of Y" counter is intentionally NOT updated and
    # we don't backfill the 5th row from the next page. Deliberate simplification
    # — discuss the re-render-the-list alternative in Q&A.
    return HttpResponse("")
