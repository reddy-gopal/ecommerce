from django.shortcuts import redirect
from django.contrib import messages
from functools import wraps

def allowed_roles(roles=[]):
    def decorator(view_func):
        @wraps(view_func)
        def wrapper_func(request, *args, **kwargs):
            if request.user.is_authenticated:
                user_role = request.user.profile.role.strip().lower()
                allowed_roles_lower = [r.lower() for r in roles]
                
                if user_role in allowed_roles_lower:
                    return view_func(request, *args, **kwargs)
                else:
                    messages.error(request, "You are not authorized to view this page.")
                    return redirect('not_authorized')  # avoid dashboard loop
            else:
                return redirect('login')
        return wrapper_func
    return decorator
