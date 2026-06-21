"""Шаблонные имена ролей проекта.

В Django роль — это просто ``auth.Group`` с фиксированным именем.
Все имена и их иерархия собраны здесь, чтобы остальной код
не зашивал строки.
"""

ROLE_CREATORS = "Creators"
ROLE_MODERATORS = "Moderators"
ROLE_ADMINS = "Admins"

ROLE_GROUPS = (
    (ROLE_CREATORS, "Создатели"),
    (ROLE_MODERATORS, "Модераторы"),
    (ROLE_ADMINS, "Администраторы"),
)

ROLE_LEVEL = {
    ROLE_CREATORS: 1,
    ROLE_MODERATORS: 2,
    ROLE_ADMINS: 3,
}

ROLE_ORDER = (ROLE_CREATORS, ROLE_MODERATORS, ROLE_ADMINS)


def role_level(user):
    """Числовой уровень роли пользователя по его группам."""
    if not user.is_authenticated:
        return 0
    names = set(user.groups.values_list("name", flat=True))
    levels = [ROLE_LEVEL[name] for name in names if name in ROLE_LEVEL]
    return max(levels) if levels else 0


def primary_role_name(user):
    """Отображаемое имя основной роли пользователя."""
    if not user.is_authenticated:
        return "Гость"
    names = set(user.groups.values_list("name", flat=True))
    for candidate in ROLE_ORDER:
        if candidate in names:
            return dict(ROLE_GROUPS).get(candidate, candidate)
    return "Гость"
