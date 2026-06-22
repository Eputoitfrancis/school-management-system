from django.urls import path
from . import views

urlpatterns = [
    path('subjects/', views.subject_list, name='subject_list'),
    path('enter/', views.enter_grades, name='enter_grades'),
    path('report-cards/', views.report_card_list, name='report_card_list'),
    path('report-card/<int:student_id>/', views.report_card, name='report_card'),
]