"""Управление пользователями через административную панель."""
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.forms import UserChangeForm, BaseUserCreationForm
from .models import User


class TeamUserCreationForm(BaseUserCreationForm):
    class Meta:
        model = User
        fields = ('email', 'name', 'surname')


class TeamUserChangeForm(UserChangeForm):
    class Meta:
        model = User
        fields = '__all__'


@admin.register(User)
class TeamUserAdmin(UserAdmin):
    """Настройки административной формы пользователя."""
    add_form = TeamUserCreationForm
    form = TeamUserChangeForm
    ordering = ('email',)
    list_display = ('email', 'name', 'surname', 'is_staff')
    search_fields = ('email', 'name', 'surname')
    fieldsets = (
        (None, {'fields': ('email', 'password')}),
        ('Профиль', {'fields': ('name', 'surname', 'avatar', 'about', 'phone', 'github_url')}),
        ('Права', {'fields': (
            'is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions',
        )}),
    )
    add_fieldsets = ((None, {'classes': ('wide',),
                             'fields': ('email', 'name', 'surname', 'password1', 'password2')}),)
    filter_horizontal = ('groups', 'user_permissions')
