"""Pages and actions for projects and their skills."""
import json
from urllib.parse import urlencode

from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db import IntegrityError, transaction
from django.http import JsonResponse, HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.http import require_POST

from .forms import ProjectForm
from .models import Project, Skill


def project_list(request):
    projects = Project.objects.select_related('owner').prefetch_related('participants')
    skill = request.GET.get('skill', '')
    if skill:
        projects = projects.filter(skills__name__iexact=skill)
    page = Paginator(projects, 12).get_page(request.GET.get('page'))
    skills = Skill.objects.filter(projects__isnull=False).distinct()
    return render(request, 'projects/project_list.html', {
        'projects': page.object_list, 'page_obj': page,
        'all_skills': skills.values_list('name', flat=True),
        'active_skill': skill, 'query_prefix': urlencode({'skill': skill}) + '&' if skill else '',
    })


@ensure_csrf_cookie
def project_detail(request, pk):
    project = get_object_or_404(Project.objects.select_related('owner').prefetch_related(
        'participants', 'skills'), pk=pk)
    return render(request, 'projects/project-details.html', {'project': project})


@login_required
def create_project(request):
    form = ProjectForm(request.POST if request.method == 'POST' else None)
    if form.is_valid():
        project = form.save(commit=False)
        project.owner = request.user
        project.save()
        project.participants.add(request.user)
        return redirect('projects:detail', pk=project.pk)
    return render(request, 'projects/create-project.html', {'form': form})


@login_required
def edit_project(request, pk):
    project = get_object_or_404(Project, pk=pk)
    if project.owner_id != request.user.pk:
        return HttpResponseForbidden()
    form = ProjectForm(request.POST if request.method == 'POST' else None, instance=project)
    if form.is_valid():
        form.save()
        return redirect('projects:detail', pk=pk)
    return render(request, 'projects/create-project.html', {'form': form, 'is_edit': True})


@login_required
@require_POST
def complete_project(request, pk):
    project = get_object_or_404(Project, pk=pk)
    if project.owner_id != request.user.pk:
        return JsonResponse({'error': 'Только автор может завершить проект.'}, status=403)
    project.status = 'closed'
    project.save(update_fields=['status'])
    return JsonResponse({'status': 'ok'})


@login_required
@require_POST
@transaction.atomic
def toggle_participate(request, pk):
    project = get_object_or_404(Project.objects.select_for_update(), pk=pk)
    if project.owner_id == request.user.pk:
        return JsonResponse({'error': 'Автор уже участвует в проекте.'}, status=400)
    joined = project.participants.filter(pk=request.user.pk).exists()
    if joined:
        project.participants.remove(request.user)
    elif project.status == 'open':
        project.participants.add(request.user)
    else:
        return JsonResponse({'error': 'Проект закрыт.'}, status=400)
    return JsonResponse({'status': 'ok', 'participant': not joined})


def skill_search(request):
    query = request.GET.get('q', '').strip()
    skills = Skill.objects.filter(name__icontains=query).values('id', 'name')[:15]
    return JsonResponse(list(skills), safe=False)


@login_required
@require_POST
def add_skill(request, pk):
    project = get_object_or_404(Project, pk=pk)
    if project.owner_id != request.user.pk:
        return JsonResponse({'error': 'Нет доступа.'}, status=403)
    try:
        data = json.loads(request.body)
        if not isinstance(data, dict):
            raise ValueError
        if 'skill_id' in data:
            skill = get_object_or_404(Skill, pk=int(data['skill_id']))
        else:
            name = data.get('name', '')
            if not isinstance(name, str):
                raise ValueError
            name = ' '.join(name.split())
            if not name or len(name) > 80:
                raise ValueError
            skill = Skill.objects.filter(name__iexact=name).first()
            if skill is None:
                try:
                    with transaction.atomic():
                        skill = Skill.objects.create(name=name)
                except IntegrityError:
                    skill = Skill.objects.get(name__iexact=name)
    except (ValueError, TypeError):
        return JsonResponse({'error': 'Укажите корректный навык.'}, status=400)
    project.skills.add(skill)
    return JsonResponse({'id': skill.pk, 'name': skill.name})


@login_required
@require_POST
def remove_skill(request, pk, skill_id):
    project = get_object_or_404(Project, pk=pk)
    if project.owner_id != request.user.pk:
        return JsonResponse({'error': 'Нет доступа.'}, status=403)
    project.skills.remove(get_object_or_404(Skill, pk=skill_id))
    return JsonResponse({'status': 'ok'})
