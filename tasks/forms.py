from django import forms
from .models import Task


class TaskForm(forms.ModelForm):
    """
    Simple form for creating tasks.
    Only needs the title field - completed status handled separately.
    """
    class Meta:
        model = Task
        fields = ['title']
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'task-input',
                'placeholder': 'What needs to be done?',
                'autofocus': True,
            })
        }
