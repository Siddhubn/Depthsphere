from django.urls import path
from . import views

urlpatterns = [
    path('quiz/<int:quiz_id>/', views.take_quiz, name='take_quiz'),
    path('student_dashboard/', views.student_dashboard, name="student_dashboard"),
]
