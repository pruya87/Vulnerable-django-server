# unsafe_views.py

from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.core.cache import cache
from django.db import connection

# WARNING: The functions in this file are for demonstration only.
# Do NOT use the unsafe_login_view in production.

# ----------------------
# UNSAFE IMPLEMENTATION
# ----------------------

# A04:2021 — Insecure Design: No Account Lockout  
# A03:2021 Injection

def login_view(request):
    """
    Unsafe authentication that demonstrates how NOT to implement login.

    A03:2021 Injection + A04:2021 Insecure Design — Unsafe raw SQL, no lockout, user enumeration.
    
    Vulnerabilities:
      - Uses raw SQL string construction (SQL injection).
      - Gives different responses for "user not found" vs "bad password" (user enumeration).
      - No rate limiting or account lockout.
      - Might encourage storing or exposing plaintext errors.

    How an attacker abuses it:
      - By sending specially crafted 'username' values with quotes and SQL fragments
        they can manipulate the SQL (extract data, bypass auth, etc.)
    """
        # Insecure: Trying to compare password manually is error-prone.
        # This example purposefully does NOT use Django's password check helpers,
        # so an attacker could exploit timing differences or bypass logic.
            # This branch is nonsensical for Django (hash != plain pwd) but
            # it's here to illustrate naive comparisons attackers can abuse.    

    if request.method == "POST":
        username = request.POST.get("username", "")
        password = request.POST.get("password", "")
        
        # Danger: vulnerable to injection on username and password
        sql = "SELECT id FROM auth_user WHERE username = '%s' AND password = '%s'" % (username, password)
        
        with connection.cursor() as cursor:
            try:
                cursor.execute(sql)
                row = cursor.fetchone()
            except Exception as e:
                return HttpResponse(f"DB error: {e}", status=500)
        
        if row:
            # Get user object and login
            user = User.objects.get(id=row[0])
            login(request, user)
            return redirect("index")
        else:
            return HttpResponse("Invalid username or password", status=401)
    
    return render(request, "login.html", {"mode": "unsafe"})

#### FIX FUNCTION #####

"""
def login_view(request):
    
    Proper Django authentication using built-in helpers.

    Security features:
      - Uses `authenticate()` and `login()` which handle password hashing safely.
      - Does not expose detailed error messages that allow enumeration.
      - Integrates with Django's password hashing framework (salted, adaptive).
      - CSRF protection should be enabled via middleware + template {% csrf_token %}.
    
    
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
"""


# A02:2021 Cryptographic Failures

# Vulnerable password storage example:
def register(request):
    """A02:2021 Cryptographic Failures — Storing plaintext passwords."""
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']  # Raw password
        # BAD: storing raw password directly in DB
        user = User(username=username, password=password)  
        user.save()
        return HttpResponse("Registered insecurely!")
    
    return render(request, "pages/register.html", {"mode": "unsafe"})

#### FIX FUNCTION BY USING THE SECURE FUNCTIONS AVAILABLE IN DJANGO (HASHED AND SALTED BEFORE STORING)
    
"""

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

# A01:2021 Broken Access Control 

@login_required

# Horizontal scalation

def profile_view(request, user_id):
    """A01:2021 Broken Access Control — No ownership check allows access to others' profiles."""
    # ❌ Vulnerable: No check that this profile belongs to the logged-in user
    user = User.objects.get(id=user_id)
    return render(request, "profile.html", {"profile_user": user})

##### FIX FUNCTION BY VERIFYING THE UID OF THE REQUEST AND THE PROFILE LOOKUP MATCH

"""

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

"""

# Vertical scalation

@login_required
def admin_dashboard(request):
    """A01:2021 Broken Access Control — Missing admin permission check allows unauthorized access
    Allows vertical escalation and hidden UI exploitation"""
    # NO check if user is admin
    
    # Mock some admin data to display
    context = {
        'total_users': 1234,
        'active_sessions': 57,
        'server_uptime': "3 days 12 hours",
        'pending_reports': 8,
    }
    
    return render(request, 'admin_dashboard.html')

### FIX VERIFY THAT USER IS IN THE STAFF LIST

"""
@login_required
def admin_dashboard(request):
    if not request.user.is_staff:  # or use is_superuser
        return render(request, "403.html", status=403)
    return render(request, 'admin_dashboard.html')
"""


# A simple logout view for convenience
def logout_view(request):
    logout(request)
    return redirect("login_unsafe")

def dump_db(request):
    with connection.cursor() as cursor:
        cursor.execute("SELECT username, password FROM auth_user")
        rows = cursor.fetchall()
    output = "\n".join([f"{row[0]} : {row[1]}" for row in rows])
    return HttpResponse(f"<pre>{output}</pre>")

### FIX VERIFY THAT USER IS IN THE STAFF LIST

"""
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
"""
        
# Example index view that requires login (use login_required in production)
def index_view(request):
    if not request.user.is_authenticated:
        return redirect("login_unsafe")
    return render(request, "index.html", {"username": request.user.username})
    
def error_view(request):
    # Intentional error to trigger 500 Internal Server Error to demonstrate leakage of information if debug is on
    1 / 0  # this will raise ZeroDivisionError and cause a 500 error
