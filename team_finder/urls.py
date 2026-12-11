"""Main routes."""
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
from projects.views import project_list

urlpatterns = [
    path('', project_list, name='home'),
    path('admin/', admin.site.urls),
    path('users/', include('accounts.urls')),
    path('projects/', include('projects.urls')),
    path('project/list/', project_list),
]
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
