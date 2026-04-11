from functools import wraps
from django.http import HttpResponseForbidden


def require_role(role):
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return view_func(request, *args, **kwargs)

            profile = getattr(request.user, "profile", None)
            if not profile:
                return view_func(request, *args, **kwargs)

            roleHierarchy = {
                "admin": 3,
                "moderator": 2,
                "creator": 1,
            }

            user_level = roleHierarchy.get(profile.role, 0)
            required_level = roleHierarchy.get(role, 0)

            if user_level >= required_level:
                return view_func(request, *args, **kwargs)

            return HttpResponseForbidden("Недостаточно прав")

        return wrapper

    return decorator


def creator_required(view_func):
    return require_role("creator")(view_func)


def moderator_required(view_func):
    return require_role("moderator")(view_func)


def admin_required(view_func):
    return require_role("admin")(view_func)
