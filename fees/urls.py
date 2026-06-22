from django.urls import path
from . import views

urlpatterns = [
    path('structure/', views.fee_structure_list, name='fee_structure_list'),
    path('overview/', views.fee_overview, name='fee_overview'),
    path('student/<int:student_id>/', views.student_fee_detail, name='student_fee_detail'),
]