from django.urls import path
from . import views

urlpatterns = [
    path('quiz/<int:quiz_id>/results/', views.quiz_results, name='quiz_results'),
    path('teacher_dashboard/', views.teacher_dashboard, name="teacher_dashboard"),
    path('quiz/<int:quiz_id>/add-question/', views.create_question, name='create_question'),
]
