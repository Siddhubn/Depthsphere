from django.test import TestCase
from django.urls import reverse

from .models import CustomUser


class WorkspaceAccountsTests(TestCase):
    password = "piano-coral-0-sheets"

    def test_public_signup_cannot_create_privileged_account(self):
        response = self.client.post(reverse("create_user"), {
            "username": "new-student", "password1": self.password,
            "password2": self.password, "role": "HOD",
        })
        self.assertRedirects(response, reverse("login"), fetch_redirect_response=False)
        self.assertEqual(CustomUser.objects.get(username="new-student").role, "Student")

    def test_department_creates_teacher_and_uses_post_to_sign_out(self):
        head = CustomUser.objects.create_user(username="head", password=self.password, role="HOD")
        self.client.force_login(head)
        response = self.client.post(reverse("create_user"), {
            "username": "new-teacher", "password1": self.password, "password2": self.password,
        })
        self.assertRedirects(response, reverse("hod_dashboard"), fetch_redirect_response=False)
        self.assertEqual(CustomUser.objects.get(username="new-teacher").role, "Teacher")
        self.assertEqual(self.client.get(reverse("logout")).status_code, 405)
        self.assertRedirects(self.client.post(reverse("logout")), reverse("login"))

    def test_login_routes_to_role_workspace(self):
        CustomUser.objects.create_user(username="teacher", password=self.password, role="Teacher")
        result = self.client.post(reverse("login"), {"username": "teacher", "password": self.password}, follow=True)
        self.assertEqual(result.redirect_chain[-1][0], reverse("teacher_dashboard"))
        self.assertContains(result, "Depthsphere")
