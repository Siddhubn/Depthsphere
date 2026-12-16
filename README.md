# Depthsphere

A classroom quiz-management prototype with separate dashboards for department heads, teachers, and students. Department heads set up classes and subjects and assign teachers. Teachers schedule quizzes and add scored multiple-choice questions.

## Run locally

Use Python 3.10–3.13. From the repository root:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install "Django==5.1.3"
python manage.py migrate
python manage.py runserver
```

Open [the login page](http://127.0.0.1:8000/users/login/) or [create a demo login](http://127.0.0.1:8000/users/create_login/). Start by setting up a class and assigning a teacher, then sign in as that teacher to build a quiz. Use synthetic data and a disposable checkout for local testing.

Django templates render the dashboards and the Django ORM uses SQLite. The `hod/`, `teacher/`, `student/`, and `users/` apps split the workflows. Student quiz completion and results are not fully implemented.
