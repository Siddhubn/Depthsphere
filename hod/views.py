from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import IntegrityError
from django.shortcuts import redirect, render

from users.models import CustomUser
from .models import ClassModel, SubjectModel, TeacherAssignment


@login_required
def hod_dashboard(request):
    if request.user.role != 'HOD':
        return redirect('login')

    classes = ClassModel.objects.order_by('name', 'semester', 'section').prefetch_related('students')
    subjects = SubjectModel.objects.select_related('assigned_class').order_by('name')
    teachers = CustomUser.objects.filter(role='Teacher').order_by('username')
    students = CustomUser.objects.filter(role='Student').order_by('username')
    assignments = TeacherAssignment.objects.select_related('teacher', 'subject', 'assigned_class').order_by('teacher__username')

    if request.method == 'POST':
        data = request.POST
        try:
            action = data.get('action')
            if action == 'create_class':
                fields = {k: data.get(k, '').strip() for k in ('name', 'semester', 'section')}
                if not all(0 < len(fields[k]) <= limit for k, limit in [('name', 50), ('semester', 10), ('section', 10)]):
                    raise ValueError
                _, created = ClassModel.objects.get_or_create(**fields)
                messages.success(request, 'Class created.') if created else messages.error(request, 'That class already exists.')
            elif action == 'create_subject':
                name = data.get('name', '').strip()
                if not 0 < len(name) <= 100:
                    raise ValueError
                SubjectModel.objects.create(name=name, assigned_class=classes.get(pk=data.get('assigned_class')))
                messages.success(request, 'Subject created.')
            elif action == 'assign_teacher':
                subject = subjects.get(pk=data.get('subject'), assigned_class_id=data.get('assigned_class'))
                teacher = teachers.get(pk=data.get('teacher'))
                _, created = TeacherAssignment.objects.get_or_create(teacher=teacher, subject=subject, assigned_class=subject.assigned_class)
                messages.success(request, 'Teacher assigned.') if created else messages.error(request, 'That assignment already exists.')
            elif action == 'enroll_student':
                classroom = classes.get(pk=data.get('assigned_class'))
                student = students.get(pk=data.get('student'))
                classroom.students.add(student)
                messages.success(request, 'Student enrolled.')
        except IntegrityError:
            messages.error(request, 'That subject name already exists.')
        except (ValueError, ClassModel.DoesNotExist, SubjectModel.DoesNotExist, CustomUser.DoesNotExist):
            messages.error(request, 'Check the fields and make sure your selections belong to the same class.')
        return redirect('hod_dashboard')

    return render(request, 'hod/hod_dashboard.html', {
        'classes': classes, 'subjects': subjects, 'teachers': teachers,
        'students': students, 'assignments': assignments,
    })
