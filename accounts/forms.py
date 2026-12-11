"""Формы регистрации, входа и профиля."""
from django import forms
from django.contrib.auth import authenticate, password_validation
from django.core.exceptions import ValidationError

from .models import User


class RegisterForm(forms.ModelForm):
    """Регистрация с обязательными личными данными."""
    password = forms.CharField(label='Пароль', widget=forms.PasswordInput)

    class Meta:
        model = User
        fields = ('name', 'surname', 'email', 'password')

    def clean_email(self):
        email = self.cleaned_data['email'].lower()
        if User.objects.filter(email__iexact=email).exists():
            raise ValidationError('Пользователь с таким адресом уже существует.')
        return email

    def clean_password(self):
        password = self.cleaned_data['password']
        password_validation.validate_password(password)
        return password

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data['password'])
        if commit:
            user.save()
        return user


class LoginForm(forms.Form):
    """Вход по адресу электронной почты."""
    email = forms.EmailField(label='Электронная почта')
    password = forms.CharField(label='Пароль', widget=forms.PasswordInput)

    def clean(self):
        data = super().clean()
        if data.get('email') and data.get('password'):
            self.user = authenticate(email=data['email'].lower(), password=data['password'])
            if self.user is None:
                raise ValidationError('Неверный адрес электронной почты или пароль.')
        return data


class ProfileForm(forms.ModelForm):
    """Редактирование собственного профиля."""
    class Meta:
        model = User
        fields = ('name', 'surname', 'email', 'avatar', 'about', 'phone', 'github_url')

    def clean_email(self):
        email = self.cleaned_data['email'].lower()
        if User.objects.exclude(pk=self.instance.pk).filter(email__iexact=email).exists():
            raise ValidationError('Пользователь с таким адресом уже существует.')
        return email
