from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('django-admin/', admin.site.urls),
    path('', include('accounts.urls')),
    path('students/', include('students.urls')),
    path('attendance/', include('attendance.urls')),
    path('grades/', include('grades.urls')),
    path('fees/', include('fees.urls')),
    path('announcements/', include('announcements.urls')),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)