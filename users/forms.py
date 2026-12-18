from django.contrib.auth.forms import UserCreationForm

from .models import CustomUser


class WorkspaceAccountForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = CustomUser
        fields = ("username",)
