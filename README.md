# Depthsphere

**More Clarity at :** https://siddhubn.github.io/Depthsphere/

Depthsphere is a Django classroom assessment workspace. Department heads set up classes and enrollment, teachers schedule scored quizzes for their assignments, and students take quizzes and see their scores.

## Run locally

Use Python 3.10–3.13. Run these commands from the project root in a disposable checkout. The repository already tracks a development SQLite file, so don't use it for testing or commit local database changes.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install "Django==5.1.3"
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

1. Sign in to [Django admin](http://127.0.0.1:8000/admin/) with your local superuser. Under Users, create a demo user and set the Depthsphere role to **Head of Department**.
2. Open [Depthsphere](http://127.0.0.1:8000/) and sign in as that department head. Create a class and subject, create a teacher account, and assign that teacher to the subject.
3. Create a student account from the sign-in screen, then enroll that student in the class from the department workspace.
4. Sign in as the teacher, schedule a quiz and add questions. Scheduling uses UTC. Once it opens, the enrolled student can submit it once and see their score. The teacher can review submissions from the quiz library.

The UI uses Django templates and plain CSS, with no separate frontend build. SQLite stores the development data. The Django test runner creates a separate test database:

```sh
python manage.py test
```
