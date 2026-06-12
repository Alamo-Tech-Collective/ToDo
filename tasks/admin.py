from django.contrib import admin
from .models import Task


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    """
    Admin interface for Task model.
    Simple and clear - shows all relevant fields.
    """
    list_display = ('title', 'completed', 'created_at', 'updated_at')
    list_filter = ('completed', 'created_at')
    search_fields = ('title',)
    list_editable = ('completed',)
    readonly_fields = ('created_at', 'updated_at')
