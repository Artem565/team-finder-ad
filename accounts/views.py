"""Регистрация, аутентификация и страницы пользователей."""
from django.contrib.auth import login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import PasswordChangeForm
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect, render

from .forms import LoginForm, ProfileForm, RegisterForm
from .models import User


def register(request):
    """Создать учётную запись и направить на страницу входа."""
    form = RegisterForm(request.POST if request.method == 'POST' else None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        return redirect('users:login')
    return render(request, 'users/register.html', {'form': form})


def login_view(request):
    """Войти с помощью почты и пароля."""
    form = LoginForm(request.POST if request.method == 'POST' else None)
    if request.method == 'POST' and form.is_valid():
        login(request, form.user)
        return redirect('projects:list')
    return render(request, 'users/login.html', {'form': form})


def logout_view(request):
    """Завершить сессию пользователя."""
    if request.method == 'POST':
        logout(request)
        return redirect('projects:list')
    return render(request, 'users/logout.html')


def user_list(request):
    """Показать пользователей от новых к старым."""
    users = User.objects.filter(is_active=True).order_by('-date_joined', '-pk')
    page = Paginator(users, 12).get_page(request.GET.get('page'))
    return render(request, 'users/participants.html', {'page_obj': page, 'query_prefix': ''})


def user_detail(request, pk):
    """Показать публичный профиль."""
    profile = get_object_or_404(
        User.objects.prefetch_related('owned_projects__participants'), pk=pk, is_active=True,
    )
    return render(request, 'users/user-details.html', {'user': profile})


@login_required
def edit_profile(request):
    """Разрешить пользователю редактировать только свой профиль."""
    form = ProfileForm(
        request.POST if request.method == 'POST' else None,
        request.FILES or None, instance=request.user,
    )
    if request.method == 'POST' and form.is_valid():
        form.save()
        return redirect('users:detail', pk=request.user.pk)
    return render(request, 'users/edit_profile.html', {'form': form})


@login_required
def change_password(request):
    """Изменить пароль с сохранением текущей сессии."""
    form = PasswordChangeForm(request.user, request.POST if request.method == 'POST' else None)
    if request.method == 'POST' and form.is_valid():
        user = form.save()
        update_session_auth_hash(request, user)
        return redirect('users:detail', pk=user.pk)
    return render(request, 'users/change_password.html', {'form': form})
