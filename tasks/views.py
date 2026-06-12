from django.shortcuts import render, redirect, get_object_or_404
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
            return redirect("task_list")
    else:
        form = TaskForm()

    # Pagination: 5 tasks per page
    tasks_list = Task.objects.all()
    paginator = Paginator(tasks_list, 5)
    page_number = request.GET.get("page")
    tasks = paginator.get_page(page_number)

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
    return redirect(f"/?page={page}")
