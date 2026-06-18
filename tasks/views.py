from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse
from django.views.decorators.http import require_http_methods
from django.core.paginator import Paginator
from .models import Task
from .forms import TaskForm


def task_list(request):
    """
    Main view - shows all tasks and handles task creation.
    Classic Django pattern: GET shows form, POST processes it.
    Pagination kicks in after 5 tasks.
    """
    if request.method == "POST":
        form = TaskForm(request.POST)
        if form.is_valid():
            form.save()
            if request.headers.get("HX-Request"):
                # New task is newest-first, so it lands at the top of page 1 and
                # bumps the 5th row off. Re-render the whole list region instead
                # of appending a single row — keeps pagination honest.
                tasks = Paginator(Task.objects.all(), 5).get_page(1)
                return render(
                    request, "tasks/partials/task_list.html", {"tasks": tasks}
                )
            return redirect("task_list")
    else:
        form = TaskForm()

    # Pagination: 5 tasks per page
    tasks_list = Task.objects.all()
    paginator = Paginator(tasks_list, 5)
    page_number = request.GET.get("page")
    tasks = paginator.get_page(page_number)

    if request.headers.get("HX-Request"):
        # Pagination links use hx-get, so swap just the list region instead of
        # serving the whole page. hx-push-url keeps the ?page= in the address bar.
        return render(request, "tasks/partials/task_list.html", {"tasks": tasks})

    return render(
        request,
        "tasks/task_list.html",
        {
            "tasks": tasks,
            "form": form,
        },
    )


@require_http_methods(["POST"])
def task_toggle(request, pk):
    """
    Toggle task completion status.
    Full-page reload in Django-only version.
    Preserves pagination page.
    """
    task = get_object_or_404(Task, pk=pk)
    task.completed = not task.completed
    task.save()

    # Preserve current page in pagination
    page = request.GET.get("page", "1")
    if request.headers.get("HX-Request"):
        # Toggling changes a single row — swap just that <li>.
        return render(
            request, "tasks/partials/task_row.html", {"task": task, "page": page}
        )
    return redirect(f"/?page={page}")


@require_http_methods(["POST"])
def task_delete(request, pk):
    """
    Delete a task.
    Full-page reload in Django-only version.
    Preserves pagination page.
    """
    task = get_object_or_404(Task, pk=pk)
    task.delete()

    # Preserve current page in pagination
    page = request.GET.get("page", "1")
    if request.headers.get("HX-Request"):
        # hx-swap="delete" removes the <li> client-side; we just need a 200.
        # Workshop note: the "Page X of Y" counter is intentionally NOT updated
        # and we don't backfill the 5th row from the next page. Deliberate
        # simplification — discuss the re-render-the-list alternative in Q&A.
        return HttpResponse("")
    return redirect(f"/?page={page}")
