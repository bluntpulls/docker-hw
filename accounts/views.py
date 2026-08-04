from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required, permission_required
from django.contrib.auth.views import LoginView, LogoutView
from django.shortcuts import redirect, render
from django.urls import reverse_lazy
from django.views.generic import CreateView

from .forms import LoginForm, RegisterForm


class RegisterView(CreateView):
    form_class = RegisterForm
    template_name = "accounts/register.html"
    success_url = reverse_lazy("core:home")

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            return redirect("core:home")
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        response = super().form_valid(form)
        login(self.request, self.object)
        messages.success(self.request, "Account created. You are now signed in.")
        return response


class UserLoginView(LoginView):
    form_class = LoginForm
    template_name = "accounts/login.html"
    redirect_authenticated_user = True

    def form_valid(self, form):
        messages.success(self.request, "Welcome back!")
        return super().form_valid(form)


class UserLogoutView(LogoutView):
    next_page = reverse_lazy("core:home")

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            messages.info(request, "You have been signed out.")
        return super().dispatch(request, *args, **kwargs)


@login_required
def profile(request):
    groups = list(request.user.groups.values_list("name", flat=True))
    permissions = sorted(request.user.get_all_permissions())
    return render(
        request,
        "accounts/profile.html",
        {
            "groups": groups,
            "permissions": permissions,
        },
    )


@login_required
@permission_required("accounts.can_view_dashboard", raise_exception=True)
def dashboard(request):
    return render(request, "accounts/dashboard.html")


@login_required
@permission_required("accounts.can_moderate_content", raise_exception=True)
def moderate(request):
    return render(request, "accounts/moderate.html")
