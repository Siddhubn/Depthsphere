from django import forms
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Exists, OuterRef
from django.shortcuts import get_object_or_404, redirect, render

from hod.models import TeacherAssignment
from student.models import Attempt
from .models import Quiz, QuizQuestion, Result


class QuizScheduleForm(forms.Form):
    title = forms.CharField(max_length=200)
    scheduled_time = forms.DateTimeField()


def assigned_quizzes(user):
    matches = TeacherAssignment.objects.filter(teacher=user, subject_id=OuterRef('subject_id'), assigned_class_id=OuterRef('assigned_class_id'))
    return Quiz.objects.filter(Exists(matches)).select_related('subject', 'assigned_class')


@login_required
def teacher_dashboard(request):
    if request.user.role != 'Teacher':
        return redirect('login')

    assignments = TeacherAssignment.objects.filter(teacher=request.user).select_related('subject', 'assigned_class').order_by('subject__name')
    quizzes = assigned_quizzes(request.user).order_by('-scheduled_time')
    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'create_quiz':
            assignment = assignments.filter(pk=request.POST.get('assignment_id') or None).first() if (request.POST.get('assignment_id') or '').isdigit() else None
            form = QuizScheduleForm(request.POST)
            if assignment and form.is_valid():
                Quiz.objects.create(subject=assignment.subject, assigned_class=assignment.assigned_class, **form.cleaned_data)
                messages.success(request, 'Quiz scheduled. Add questions before it opens.')
                return redirect('teacher_dashboard')
            return render(request, 'teacher/teacher_dashboard.html', {'assignments': assignments, 'quizzes': quizzes, 'data': request.POST, 'invalid': True})
        if action == 'view_results':
            return redirect('quiz_results', quiz_id=get_object_or_404(quizzes, pk=request.POST.get('quiz_id')).pk)

    return render(request, 'teacher/teacher_dashboard.html', {'assignments': assignments, 'quizzes': quizzes})


class QuestionForm(forms.ModelForm):
    points = forms.IntegerField(min_value=1, max_value=1000)
    class Meta:
        model = QuizQuestion
        fields = ('question_text', 'option_a', 'option_b', 'option_c', 'option_d', 'correct_option', 'points')


@login_required
def create_question(request, quiz_id):
    if request.user.role != 'Teacher':
        return redirect('login')
    quiz = get_object_or_404(assigned_quizzes(request.user), pk=quiz_id)
    locked = Attempt.objects.filter(quiz=quiz).exists()
    form = QuestionForm(request.POST if request.method == 'POST' else None, initial={'points': 1})
    if request.method == 'POST' and not locked and form.is_valid():
        question = form.save(commit=False)
        question.quiz = quiz
        question.save()
        messages.success(request, 'Question added.')
        return redirect('create_question', quiz_id=quiz.pk)
    return render(request, 'teacher/create_question.html', {'quiz': quiz, 'form': form, 'locked': locked})


@login_required
def quiz_results(request, quiz_id):
    if request.user.role != 'Teacher':
        return redirect('login')
    quiz = get_object_or_404(assigned_quizzes(request.user), pk=quiz_id)
    attempts = Attempt.objects.filter(quiz=quiz).select_related('student').order_by('student__username', '-pk')
    historical = Result.objects.filter(quiz=quiz).exclude(student_id__in=attempts.values('student_id')).select_related('student').order_by('student__username')
    return render(request, 'teacher/view_results.html', {'quiz': quiz, 'attempts': attempts, 'historical': historical})
