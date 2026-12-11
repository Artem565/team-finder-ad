"""Учётные записи пользователей TeamFinder."""
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models


class UserManager(BaseUserManager):
    """Создание пользователей с входом по электронной почте."""

    def create_user(self, email, password=None, **extra_fields):
        """Создать пользователя."""
        if not email:
            raise ValueError('Укажите адрес электронной почты.')
        email = self.normalize_email(email).lower()
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        """Создать администратора."""
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        if not extra_fields['is_staff'] or not extra_fields['is_superuser']:
            raise ValueError('Администратору необходимы все права.')
        return self.create_user(email, password, **extra_fields)


class User(AbstractBaseUser, PermissionsMixin):
    """Публичный профиль и учётная запись."""

    email = models.EmailField('Электронная почта', unique=True)
    name = models.CharField('Имя', max_length=150)
    surname = models.CharField('Фамилия', max_length=150)
    avatar = models.ImageField('Аватар', upload_to='avatars/', blank=True)
    about = models.TextField('О себе', blank=True)
    phone = models.CharField('Телефон', max_length=40, blank=True)
    github_url = models.URLField('GitHub', blank=True)
    date_joined = models.DateTimeField('Дата регистрации', auto_now_add=True)
    is_staff = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    objects = UserManager()
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['name', 'surname']

    def __str__(self):
        """Вернуть имя пользователя."""
        return f'{self.name} {self.surname}'
