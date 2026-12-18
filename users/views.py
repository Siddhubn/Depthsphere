from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST

from .forms import WorkspaceAccountForm

DASHBOARDS = {"HOD": "hod_dashboard", "Teacher": "teacher_dashboard", "Student": "student_dashboard"}


def home(request):
    if request.user.is_authenticated:
        dashboard = DASHBOARDS.get(request.user.role)
        if dashboard:
            return redirect(dashboard)
        if request.user.is_staff:
            return redirect("admin:index")
        logout(request)
    return redirect("login")


def login_view(request):
    if request.user.is_authenticated:
        return redirect("home")

    username = ""
    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        user = authenticate(request, username=username, password=request.POST.get("password", ""))
        if user is not None and (user.role in DASHBOARDS or user.is_staff):
            login(request, user)
            return redirect("home")
        messages.error(request, "We couldn't sign you in. Check your username and password.")

    return render(request, "users/login.html", {"username": username})


def create_login(request):
    staff_signup = request.user.is_authenticated and request.user.role == "HOD"
    if request.user.is_authenticated and not staff_signup:
        return redirect("home")

    account_type = "Teacher" if staff_signup else "Student"
    form = WorkspaceAccountForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        user = form.save(commit=False)
        user.role = account_type
        user.save()
        if staff_signup:
            messages.success(request, "Teacher account created. You can now assign a subject.")
            return redirect("hod_dashboard")
        messages.success(request, "Student account created. Sign in to get started.")
        return redirect("login")

    return render(request, "users/create_login.html", {
        "form": form, "account_type": account_type, "staff_signup": staff_signup,
    })


@require_POST
def logout_view(request):
    logout(request)
    messages.success(request, "You’ve signed out.")
    return redirect("login")
