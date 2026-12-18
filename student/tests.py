from datetime import timedelta

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from hod.models import ClassModel, SubjectModel, TeacherAssignment
from teacher.models import Quiz, QuizQuestion
from users.models import CustomUser
from .models import Attempt


class ClassroomFlowTests(TestCase):
    def setUp(self):
        self.hod = CustomUser.objects.create_user('department', role='HOD')
        self.teacher = CustomUser.objects.create_user('teacher', role='Teacher')
        self.student = CustomUser.objects.create_user('student', role='Student')
        self.outsider = CustomUser.objects.create_user('outsider', role='Student')

    def test_department_to_teacher_to_student_and_results(self):
        self.client.force_login(self.hod)
        hod = reverse('hod_dashboard')
        self.assertContains(self.client.get(hod), 'Enroll a student')
        self.client.post(hod, {'action': 'create_class', 'name': 'Computing', 'semester': '3', 'section': 'A'})
        classroom = ClassModel.objects.get(name='Computing')
        self.client.post(hod, {'action': 'create_subject', 'name': 'Systems', 'assigned_class': classroom.pk})
        subject = SubjectModel.objects.get()
        self.client.post(hod, {'action': 'assign_teacher', 'teacher': self.teacher.pk, 'subject': subject.pk, 'assigned_class': classroom.pk})
        assignment = TeacherAssignment.objects.get()
        self.client.post(hod, {'action': 'enroll_student', 'student': self.student.pk, 'assigned_class': classroom.pk})
        self.assertEqual(classroom.students.get(), self.student)

        self.client.force_login(self.teacher)
        workspace = reverse('teacher_dashboard')
        self.assertContains(self.client.get(workspace), 'Schedule a quiz')
        self.client.post(workspace, {'action': 'create_quiz', 'assignment_id': assignment.pk, 'title': 'Review quiz', 'scheduled_time': (timezone.now() - timedelta(days=1)).strftime('%Y-%m-%dT%H:%M')})
        quiz = Quiz.objects.get()
        add = reverse('create_question', args=[quiz.pk])
        self.assertContains(self.client.get(add), 'Add a question')
        self.client.post(add, {'question_text': 'Which label fits?', 'option_a': 'Alpha', 'option_b': 'Beta', 'option_c': 'Gamma', 'option_d': 'Delta', 'correct_option': 'B', 'points': 3})
        question = QuizQuestion.objects.get()
        url = reverse('take_quiz', args=[quiz.pk])
        self.client.force_login(self.outsider)
        self.assertEqual(self.client.get(url).status_code, 404)
        self.client.force_login(self.student)
        self.assertContains(self.client.get(reverse('student_dashboard')), 'Review quiz')
        quiz.scheduled_time = timezone.now() + timedelta(days=1)
        quiz.save()
        self.assertRedirects(self.client.get(url), reverse('student_dashboard'))
        quiz.scheduled_time = timezone.now() - timedelta(days=1)
        quiz.save()
        page = self.client.get(url)
        self.assertContains(page, 'Which label fits?')
        self.assertNotContains(page, 'Answer key')
        self.assertContains(self.client.post(url, {}), 'Choose one answer')
        answer = {f'question_{question.pk}': 'B', 'question_99999': 'B'}
        self.assertRedirects(self.client.post(url, answer), reverse('student_dashboard'))
        self.assertRedirects(self.client.post(url, answer), reverse('student_dashboard'))
        attempt = Attempt.objects.get()
        self.assertEqual(attempt.answers, {str(question.pk): 'B'})
        self.assertEqual(attempt.score, 3)
        results = reverse('quiz_results', args=[quiz.pk])
        self.assertRedirects(self.client.get(results), reverse('login'), fetch_redirect_response=False)
        self.client.force_login(self.teacher)
        self.assertContains(self.client.get(results), 'Quiz submission')
        self.assertContains(self.client.get(add), 'question set is now locked')
        other = CustomUser.objects.create_user('other-teacher', role='Teacher')
        self.client.force_login(other)
        self.assertEqual(self.client.get(add).status_code, 404)
        self.assertEqual(self.client.get(results).status_code, 404)
