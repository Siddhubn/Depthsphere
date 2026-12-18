from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from teacher.models import Quiz
from .models import Attempt


def visible_quizzes(student):
    return Quiz.objects.filter(assigned_class__students=student).select_related('subject', 'assigned_class')


@login_required
def student_dashboard(request):
    if request.user.role != 'Student':
        return redirect('login')
    attempts = Attempt.objects.filter(student=request.user).select_related('quiz', 'quiz__subject').order_by('-pk')
    attempted = set(attempts.values_list('quiz_id', flat=True))
    now = timezone.now()
    quizzes = visible_quizzes(request.user).order_by('scheduled_time')
    cards = [{'quiz': quiz, 'submitted': quiz.pk in attempted, 'open': quiz.scheduled_time <= now} for quiz in quizzes]
    return render(request, 'student/student_dashboard.html', {'cards': cards, 'attempts': attempts})


@login_required
def take_quiz(request, quiz_id):
    if request.user.role != 'Student':
        return redirect('login')
    quiz = get_object_or_404(visible_quizzes(request.user), pk=quiz_id)
    if quiz.scheduled_time > timezone.now():
        messages.info(request, 'This quiz has not opened yet.')
        return redirect('student_dashboard')
    if Attempt.objects.filter(student=request.user, quiz=quiz).exists():
        messages.info(request, 'You have already submitted this quiz.')
        return redirect('student_dashboard')

    questions = list(quiz.questions.order_by('pk'))
    if not questions:
        messages.info(request, 'No questions are available yet.')
        return redirect('student_dashboard')
    answers = {}
    error = False
    if request.method == 'POST':
        answers = {str(q.pk): request.POST.get(f'question_{q.pk}', '') for q in questions}
        error = any(answer not in ('A', 'B', 'C', 'D') for answer in answers.values())
        if not error:
            with transaction.atomic():
                quiz = Quiz.objects.select_for_update().get(pk=quiz.pk)
                if not Attempt.objects.filter(student=request.user, quiz=quiz).exists():
                    Attempt.objects.create(student=request.user, quiz=quiz, answers=answers, score=sum(
                        q.points for q in questions if answers[str(q.pk)] == q.correct_option
                    ))
            messages.success(request, 'Quiz submitted. Your score is in Attempt history.')
            return redirect('student_dashboard')
    items = [{'question': q, 'options': [('A', q.option_a), ('B', q.option_b), ('C', q.option_c), ('D', q.option_d)], 'selected': answers.get(str(q.pk), '')} for q in questions]
    return render(request, 'student/take_quiz.html', {'quiz': quiz, 'items': items, 'error': error})
