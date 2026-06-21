"""Переход с кастомной Profile.role на штатный auth.Group.

Шаги:
1. Добавить в Profile неавторизационные поля (bio, phone, avatar).
2. Создать группы ролей (Creators / Moderators / Admins) и привязать к
   ним разрешения через data-миграцию.
3. Добавить каждого существующего пользователя с непустым
   Profile.role в соответствующую группу.
4. Удалить поле Profile.role, ставшее неиспользуемым.
"""

from django.conf import settings
from django.db import migrations, models


CUSTOM_PERMS = (
    (
        "portfolioitem",
        "moderate_portfolioitem",
        "Может модерировать работы (удалять, скрывать)",
    ),
    (
        "portfolioitem",
        "publish_portfolioitem",
        "Может публиковать работы, одобренные модератором",
    ),
    (
        "feedback",
        "change_feedback_status",
        "Может менять статус заявки (new → reviewed → completed)",
    ),
)


ROLE_BY_NAME = {
    "Creators": ["view_portfolioitem", "view_feedback"],
    "Moderators": [
        "view_portfolioitem",
        "change_portfolioitem",
        "delete_portfolioitem",
        "moderate_portfolioitem",
        "publish_portfolioitem",
        "view_feedback",
        "change_feedback_status",
    ],
    "Admins": [
        "view_portfolioitem",
        "add_portfolioitem",
        "change_portfolioitem",
        "delete_portfolioitem",
        "moderate_portfolioitem",
        "publish_portfolioitem",
        "view_feedback",
        "add_feedback",
        "change_feedback_status",
        "delete_feedback",
    ],
}


def forwards_seed(apps, schema_editor):
    Group = apps.get_model("auth", "Group")
    Permission = apps.get_model("auth", "Permission")
    ContentType = apps.get_model("contenttypes", "ContentType")

    for model_label, codename, name in CUSTOM_PERMS:
        try:
            app_label, model_name = model_label.split(".")
            ct = ContentType.objects.get(
                app_label=app_label, model=model_name
            )
            Permission.objects.get_or_create(
                content_type=ct, codename=codename, defaults={"name": name}
            )
        except (ContentType.DoesNotExist, ValueError):
            continue

    for group_name, codenames in ROLE_BY_NAME.items():
        grp, _ = Group.objects.get_or_create(name=group_name)
        for codename in codenames:
            try:
                perm = Permission.objects.get(codename=codename)
                grp.permissions.add(perm)
            except Permission.DoesNotExist:
                continue


def forwards_migrate_users(apps, schema_editor):
    User = apps.get_model(settings.AUTH_USER_MODEL)
    Profile = apps.get_model("landing", "Profile")
    Group = apps.get_model("auth", "Group")

    creators, _ = Group.objects.get_or_create(name="Creators")
    moderators, _ = Group.objects.get_or_create(name="Moderators")
    admins, _ = Group.objects.get_or_create(name="Admins")

    role_to_group = {
        "creator": creators,
        "moderator": moderators,
        "admin": admins,
    }

    for profile in Profile.objects.select_related("user").all():
        target = role_to_group.get(profile.role, creators)
        target.user_set.add(profile.user)


def backwards_drop_groups(apps, schema_editor):
    Group = apps.get_model("auth", "Group")
    Group.objects.filter(name__in=["Creators", "Moderators", "Admins"]).delete()


def backwards_restore_role(apps, schema_editor):
    Profile = apps.get_model("landing", "Profile")

    inverse = {
        "Creators": "creator",
        "Moderators": "moderator",
        "Admins": "admin",
    }
    for profile in Profile.objects.select_related("user").all():
        names = set(profile.user.groups.values_list("name", flat=True))
        for group_name, role in inverse.items():
            if group_name in names:
                profile.role = role
                profile.save(update_fields=["role"])
                break


class Migration(migrations.Migration):
    dependencies = [
        ("landing", "0004_portfolioitem_creator_profile"),
        ("auth", "0012_alter_user_first_name_max_length"),
    ]

    operations = [
        migrations.AddField(
            model_name="profile",
            name="bio",
            field=models.TextField(blank=True, default=""),
        ),
        migrations.AddField(
            model_name="profile",
            name="phone",
            field=models.CharField(blank=True, default="", max_length=20),
        ),
        migrations.AddField(
            model_name="profile",
            name="avatar",
            field=models.ImageField(
                blank=True, null=True, upload_to="avatars/"
            ),
        ),
        migrations.RunPython(forwards_seed, backwards_drop_groups),
        migrations.RunPython(forwards_migrate_users, backwards_restore_role),
        migrations.RemoveField(
            model_name="profile",
            name="role",
        ),
    ]
