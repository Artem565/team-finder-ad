"""Форма создания и изменения проекта."""
from django import forms
from .models import Project


class ProjectForm(forms.ModelForm):
    """Заполняемые владельцем поля проекта."""
    class Meta:
        model = Project
        fields = ('name', 'description', 'github_url', 'status')
