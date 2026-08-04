from django.shortcuts import render


def home(request):
    return render(request, "core/home.html")


def about(request):
    return render(request, "core/about.html")


def permission_denied(request, exception=None):
    return render(request, "403.html", status=403)
