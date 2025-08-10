# views.py

from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.core.cache import cache


def switch_mode(request, mode):
    if mode in ["safe", "unsafe"]:
        request.session["mode"] = mode
    return redirect("index")
    
# A simple logout view for convenience
def logout_view(request):
    logout(request)
    return redirect("login_safe")


# Example index view that requires login (use login_required in production)
@login_required
def index_view(request):
    return render(request, "index.html", {"username": request.user.username})
    
def error_view(request):
    1 / 0  # this will raise ZeroDivisionError and cause a 500 error