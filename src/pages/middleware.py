from django.shortcuts import redirect
from django.conf import settings
from django.urls import resolve

class LoginModeRedirectMiddleware:
    """
    Middleware to rewrite all redirects to LOGIN_URL based on
    session['mode'] (safe/unsafe).
    """

    def __init__(self, get_response):
        self.get_response = get_response
        self.login_url = settings.LOGIN_URL  # '/login/'

    def __call__(self, request):
        response = self.get_response(request)

        # Check if this response is a redirect to LOGIN_URL
        if response.status_code in (301, 302, 303, 307, 308):
            location = response.get('Location', '')

            # We want to catch redirects to LOGIN_URL or URLs starting with it
            if location.startswith(self.login_url):
                # Get mode from session or fallback to safe
                mode = request.session.get("mode", "safe")
                # Construct the correct login URL
                # e.g. '/login_safe/' or '/login_unsafe/'
                new_location = f"/login_{mode}/"

                # Replace redirect location
                response['Location'] = new_location

        return response
