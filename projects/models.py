"""Проекты и необходимые для них навыки."""
from django.conf import settings
from django.db import models
from django.db.models.functions import Lower


class Skill(models.Model):
    """Навык участника проекта."""

    name = models.CharField('Название', max_length=80, unique=True)

    class Meta:
        """Уникальность названий без учёта регистра."""
        ordering = ('name',)
        constraints = [models.UniqueConstraint(Lower('name'), name='unique_skill_name_ci')]

    def __str__(self):
        """Вернуть название навыка."""
        return self.name


class Project(models.Model):
    """Проект и его участники."""

    name = models.CharField('Название', max_length=200)
    description = models.TextField('Описание', blank=True)
    github_url = models.URLField('Ссылка на GitHub', blank=True)
    status = models.CharField('Статус', max_length=10, default='open', choices=(
        ('open', 'Открыт'), ('closed', 'Закрыт'),
    ))
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='owned_projects',
    )
    participants = models.ManyToManyField(
        settings.AUTH_USER_MODEL, blank=True, related_name='joined_projects',
    )
    skills = models.ManyToManyField(Skill, blank=True, related_name='projects')
    created_at = models.DateTimeField('Дата публикации', auto_now_add=True)

    class Meta:
        """Показывать новые проекты первыми."""
        ordering = ('-created_at', '-pk')

    def __str__(self):
        """Вернуть название проекта."""
        return self.name
