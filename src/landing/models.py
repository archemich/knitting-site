from django.db import models
from django.contrib.auth.models import User

from taggit.managers import TaggableManager


class Profile(models.Model):
    """Профиль пользователя с дополнительными (неавторизационными) полями.

    Роли и права хранятся штатно в ``auth.Group`` и ``auth.Permission``.
    Эта модель существует исключительно для расширения пользователя
    биографией, телефоном и аватаром.
    """

    user = models.OneToOneField(
        User, on_delete=models.CASCADE, related_name="profile"
    )
    bio = models.TextField(blank=True, default="")
    phone = models.CharField(max_length=20, blank=True, default="")
    avatar = models.ImageField(
        upload_to="avatars/", blank=True, null=True
    )

    class Meta:
        verbose_name = "Профиль"
        verbose_name_plural = "Профили"
        ordering = ["user__username"]

    def __str__(self):
        return self.user.username

    @property
    def primary_role(self):
        """Отображаемое имя основной роли пользователя."""
        from landing.constants import primary_role_name

        return primary_role_name(self.user)

    def role_level(self):
        """Числовой уровень роли для иерархических проверок."""
        from landing.constants import role_level

        return role_level(self.user)


## Portfolio


class PortfolioItem(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField(default="")
    created_at = models.DateTimeField(auto_now_add=True)
    creator = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        related_name="portfolio_items",
    )
    tags = TaggableManager()

    class Meta:
        verbose_name = "Работа"
        verbose_name_plural = "Работы"
        ordering = ["-created_at"]
        permissions = (
            (
                "moderate_portfolioitem",
                "Может модерировать работы (удалять, скрывать)",
            ),
            (
                "publish_portfolioitem",
                "Может публиковать работы, одобренные модератором",
            ),
        )

    def __str__(self):
        return self.title

    def can_be_deleted_by(self, user):
        if not user.is_authenticated:
            return False
        if user.has_perm("landing.delete_portfolioitem"):
            return True
        return self.creator_id == user.id


class PortfolioImage(models.Model):
    item = models.ForeignKey(
        PortfolioItem, related_name="images", on_delete=models.CASCADE
    )
    image = models.ImageField(upload_to="portfolio_photos/")
    is_main = models.BooleanField(default=False)

    class Meta:
        verbose_name = "Фотография работы"
        verbose_name_plural = "Фотографии работ"
        constraints = [
            models.UniqueConstraint(
                fields=["item"],
                condition=models.Q(is_main=True),
                name="unique_main_image_per_item",
            )
        ]


class Feedback(models.Model):
    class Status(models.TextChoices):
        NEW = "new", "Новое"
        REVIEWED = "reviewed", "Просмотрено"
        COMPLETED = "completed", "Обработано"

    name = models.CharField(max_length=100, editable=False)
    email = models.EmailField(editable=False)
    phone = models.CharField(max_length=20, blank=True, editable=False)
    message = models.TextField(editable=False)
    created_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(
        max_length=20, choices=Status.choices, default=Status.NEW
    )

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Заявка/отзыв"
        verbose_name_plural = "Заявки и отзывы"
        permissions = (
            (
                "change_feedback_status",
                "Может менять статус заявки (new → reviewed → completed)",
            ),
        )

    def __str__(self):
        return f"{self.name} - {self.created_at:%d.%m.%Y}"
