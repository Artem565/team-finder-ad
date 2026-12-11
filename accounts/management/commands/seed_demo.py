"""Seed fictional demonstration users and projects."""
from secrets import token_urlsafe

from django.core.management.base import BaseCommand
from django.db import transaction

from accounts.models import User
from projects.models import Project, Skill


class Command(BaseCommand):
    help = 'Создать демонстрационного пользователя и проекты для каждого профиля.'

    @transaction.atomic
    def handle(self, *args, **options):
        for index, (name, surname, title, skill_name) in enumerate((
            ('Анна', 'Орлова', 'Сервис заметок', 'Python'),
            ('Максим', 'Иванов', 'Планировщик задач', 'JavaScript'),
            ('Мария', 'Котова', 'Каталог книг', 'Django'),
        ), start=1):
            email = f'demo{index}@example.test'
            user, created = User.objects.get_or_create(email=email, defaults={
                'name': name, 'surname': surname, 'about': 'Демонстрационный профиль',
            })
            if created:
                password = token_urlsafe(16)
                user.set_password(password)
                user.save(update_fields=['password'])
                self.stdout.write(f'{email}: {password}')
            project, _ = Project.objects.get_or_create(owner=user, name=title, defaults={
                'description': 'Учебный проект для совместной разработки.',
            })
            skill, _ = Skill.objects.get_or_create(name=skill_name)
            project.skills.add(skill)
            project.participants.add(user)
        self.stdout.write(self.style.SUCCESS('Демонстрационные данные готовы.'))
