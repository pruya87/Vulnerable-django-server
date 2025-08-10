# safe_views.py

from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.core.cache import cache
from django.core.exceptions import PermissionDenied
from django.db import connection


# ----------------------
# SAFE IMPLEMENTATION
# ----------------------

# A04:2021 — Insecure Design: No Account Lockout FIX


MAX_ATTEMPTS = 5
LOCKOUT_TIME = 300   

# A03:2021 Injection and  A04:2021 — Insecure Design: No Account Lockout FIX

def login_view(request):
    """
    Proper Django authentication using built-in helpers.

    Security features:
      - Uses `authenticate()` and `login()` which handle password hashing safely.
      - Does not expose detailed error messages that allow enumeration.
      - Integrates with Django's password hashing framework (salted, adaptive).
      - CSRF protection should be enabled via middleware + template {% csrf_token %}.
    """
    
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        cache_key = f'login_attempts_{username}'
        attempts = cache.get(cache_key, 0)

        if attempts >= MAX_ATTEMPTS:
            return render(request, 'login.html', {'error': 'Account locked. Try again later.'})
            
        # Authenticate handles hashing, timing-safe checks, etc.
        user = authenticate(request, username=username, password=password)
        if user:
            # Successful login
            
            cache.delete(cache_key)
            login(request, user)
            return redirect('index')
        else:
            # Generic failure message — Not leaking information
            
            cache.set(cache_key, attempts + 1, LOCKOUT_TIME)
            return render(request, 'login.html', {'error': 'Invalid username or password', 'mode': 'safe'}, status=401)

    return render(request, "login.html", {"mode": "safe"})

# A02:2021 Cryptographic Failures FIX


def register(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = User(username=username)
        user.set_password(password)  # securely hashes the password
        user.save()
        return HttpResponse("Registered securely!")

    return render(request, "pages/register.html", {"mode": "safe"})

"""
        
This goes along with the following in settings.py

SECURE_SSL_REDIRECT = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True

"""

# A01:2021 Broken Access Control FIX


@login_required
def profile_view(request, user_id):
    # Ensure the profile belongs to the current user
    if request.user.id != user_id:
        return render(request, "403.html", status=403)
    
    # Mock some admin data to display
    context = {
        'total_users': 1234,
        'active_sessions': 57,
        'server_uptime': "3 days 12 hours",
        'pending_reports': 8,
    }
    
    return render(request, "profile.html", {"profile_user": request.user})

@login_required
def admin_dashboard(request):
    if not request.user.is_staff:  # or use is_superuser
        return render(request, "403.html", status=403)
    return render(request, 'admin_dashboard.html')

@login_required
def dump_db(request):
    if not request.user.is_staff:  # or use is_superuser
        return render(request, "403.html", status=403)
    else:
        with connection.cursor() as cursor:
            cursor.execute("SELECT username, password FROM auth_user")
            rows = cursor.fetchall()
        output = "\n".join([f"{row[0]} : {row[1]}" for row in rows])
        return HttpResponse(f"<pre>{output}</pre>")
    
@login_required
def logout_view(request):
    logout(request)
    return redirect('login_safe')
