"""Иерархический RBAC на штатных механизмах Django.

Роли проекта хранятся в ``auth.Group`` (Creators / Moderators / Admins),
права — в ``auth.Permission``. Декораторы ниже добавляют поверх два
дополнительных удобства: иерархический «уровень роли» через Group
(админ > модератор > создатель) и короткие пресеты.
"""

from functools import wraps

from django.contrib.auth.decorators import login_required, permission_required
from django.http import HttpResponseForbidden


ROLE_GROUPS = {
    "Admins": 3,
    "Moderators": 2,
    "Creators": 1,
}

ROLE_ORDER = ("Creators", "Moderators", "Admins")


def _highest_role_level(user):
    """Возвращает максимальный уровень роли пользователя среди групп проекта."""
    names = set(user.groups.values_list("name", flat=True))
    levels = [ROLE_GROUPS[name] for name in names if name in ROLE_GROUPS]
    return max(levels) if levels else 0


def require_role(min_role):
    """Иерархическая ролевая проверка по членству в ``auth.Group``.

    Используется в дополнение к ``@permission_required`` для операций,
    у которых нет штатного ``codename``. Возвращает ``403`` для
    анонимов и для пользователей без нужной роли — deny-by-default.
    """

    required_level = ROLE_GROUPS[min_role]

    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            user = request.user
            if not user.is_authenticated:
                return HttpResponseForbidden("Требуется аутентификация")
            if _highest_role_level(user) < required_level:
                return HttpResponseForbidden("Недостаточно прав")
            return view_func(request, *args, **kwargs)

        return wrapper

    return decorator


def require_permission(perm, *, min_role=None):
    """Совмещает штатное ``@permission_required`` и (опционально) ролевую проверку.

    Использовать для типовых операций CRUD, у которых Django
    автоматически создал ``codename`` (``delete_<model>`` и т. п.).
    """

    decorators = [login_required, permission_required(perm, raise_exception=True)]
    if min_role is not None:
        decorators.append(require_role(min_role))

    def wrap(view_func):
        for deco in reversed(decorators):
            view_func = deco(view_func)
        return view_func

    return wrap


def creator_required(view_func):
    return login_required(require_role("Creators")(view_func))


def moderator_required(view_func):
    return login_required(require_role("Moderators")(view_func))


def admin_required(view_func):
    return login_required(require_role("Admins")(view_func))
