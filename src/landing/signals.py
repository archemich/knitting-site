from django.conf import settings
from django.contrib.auth.models import Group
from django.db.models.signals import post_save
from django.dispatch import receiver

from landing.constants import ROLE_CREATORS
from landing.models import Profile


@receiver(post_save, sender=settings.AUTH_USER_MODEL)
def ensure_profile_and_creator_group(sender, instance, created, **kwargs):
    """Создать ``Profile`` и добавить нового пользователя в группу Creators.

    Раньше роль хранилась в ``Profile.role``. После перехода на
    штатный RBAC источником роли является ``auth.Group``, поэтому
    новый пользователь автоматически получает членство в Creators.
    """

    if created:
        Profile.objects.get_or_create(user=instance)
        creators, _ = Group.objects.get_or_create(name=ROLE_CREATORS)
        instance.groups.add(creators)
