"""Integration tests for TeamFinder workflows and permissions."""
from django.test import TestCase
from django.urls import reverse

from accounts.models import User
from .models import Project, Skill


class TeamFinderTests(TestCase):
    def setUp(self):
        self.owner = User.objects.create_user('owner@example.test', 'Test-pass-1',
                                              name='Анна', surname='Орлова')
        self.member = User.objects.create_user('member@example.test', 'Test-pass-2',
                                               name='Иван', surname='Соколов')
        self.project = Project.objects.create(owner=self.owner, name='Первый проект')
        self.detail = reverse('projects:detail', args=[self.project.pk])
        self.add = reverse('projects:add_skill', args=[self.project.pk])

    def test_public_pages_and_pagination(self):
        Project.objects.bulk_create([Project(owner=self.owner, name=f'Проект {i}')
                                     for i in range(13)])
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context['page_obj']), 12)
        self.assertEqual(self.client.get(self.detail).status_code, 200)
        self.assertEqual(self.client.get('/users/list/').status_code, 200)
        self.assertEqual(self.client.get(f'/users/{self.owner.pk}/').status_code, 200)
        self.assertRedirects(self.client.get('/projects/create-project/'),
                             '/users/login/?next=/projects/create-project/')

    def test_registration_and_login(self):
        response = self.client.post('/users/register/', {
            'name': 'Ирина', 'surname': 'Волкова', 'email': 'new@example.test',
            'password': 'A-long-demo-password-123',
        })
        self.assertRedirects(response, '/users/login/')
        response = self.client.post('/users/login/', {
            'email': 'new@example.test', 'password': 'A-long-demo-password-123',
        })
        self.assertRedirects(response, '/projects/list/')
        self.assertEqual(self.client.get('/users/edit-profile/').status_code, 200)
        self.assertEqual(self.client.get('/users/change-password/').status_code, 200)
        self.assertRedirects(self.client.post('/users/logout/'), '/projects/list/')

    def test_skills_and_filter(self):
        self.client.force_login(self.owner)
        response = self.client.post(self.add, {'name': 'Python'}, content_type='application/json')
        self.assertEqual(response.status_code, 200)
        skill_id = response.json()['id']
        self.assertEqual(self.client.get('/projects/skills/?q=py').json()[0]['id'], skill_id)
        self.client.post(self.add, {'name': 'python'}, content_type='application/json')
        self.assertEqual(Skill.objects.count(), 1)
        Project.objects.create(owner=self.member, name='Другой проект')
        response = self.client.get('/project/list/?skill=Python')
        self.assertEqual(list(response.context['projects']), [self.project])
        self.client.force_login(self.member)
        self.assertEqual(self.client.post(self.add, {'name': 'Django'},
                                          content_type='application/json').status_code, 403)
        remove = reverse('projects:remove_skill', args=[self.project.pk, skill_id])
        self.assertEqual(self.client.post(remove).status_code, 403)
        self.client.force_login(self.owner)
        self.assertEqual(self.client.post(remove).status_code, 200)
        self.assertEqual(self.project.skills.count(), 0)

    def test_project_access_and_participation(self):
        edit = reverse('projects:edit', args=[self.project.pk])
        join = reverse('projects:participate', args=[self.project.pk])
        close = reverse('projects:complete', args=[self.project.pk])
        self.client.force_login(self.member)
        self.assertEqual(self.client.get(edit).status_code, 403)
        self.assertEqual(self.client.post(close).status_code, 403)
        self.assertTrue(self.client.post(join).json()['participant'])
        self.assertFalse(self.client.post(join).json()['participant'])
        self.client.force_login(self.owner)
        self.assertEqual(self.client.get(edit).status_code, 200)
        self.assertEqual(self.client.post(close).status_code, 200)
        self.client.force_login(self.member)
        self.assertEqual(self.client.post(join).status_code, 400)
        response = self.client.post('/projects/create-project/', {
            'name': 'Новый проект', 'status': 'open', 'description': 'Описание',
        })
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Project.objects.filter(owner=self.member, name='Новый проект').exists())

    def test_edit_profile_password_and_admin(self):
        self.client.force_login(self.owner)
        response = self.client.post('/users/edit-profile/', {
            'name': 'Анна', 'surname': 'Орлова', 'email': 'updated@example.test',
            'about': 'Новое описание', 'phone': '', 'github_url': '',
        })
        self.assertEqual(response.status_code, 302)
        self.owner.refresh_from_db()
        self.assertEqual(self.owner.email, 'updated@example.test')
        response = self.client.post('/users/change-password/', {
            'old_password': 'Test-pass-1', 'new_password1': 'Long-new-password-123',
            'new_password2': 'Long-new-password-123',
        })
        self.assertEqual(response.status_code, 302)
        self.owner.refresh_from_db()
        self.assertTrue(self.owner.check_password('Long-new-password-123'))
        self.owner.is_staff = self.owner.is_superuser = True
        self.owner.save()
        self.assertEqual(self.client.get('/admin/accounts/user/add/').status_code, 200)
        self.assertEqual(self.client.get('/admin/projects/project/').status_code, 200)
