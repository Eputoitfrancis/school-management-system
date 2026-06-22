from django.urls import path
from . import views

urlpatterns = [
    path('', views.take_attendance, name='take_attendance'),
    path('history/', views.attendance_history, name='attendance_history'),
]