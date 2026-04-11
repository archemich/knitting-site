from django.db import models
from django.contrib.auth.models import User

from taggit.managers import TaggableManager


class Profile(models.Model):
    class Role(models.TextChoices):
        CREATOR = "creator", "Создатель"
        MODERATOR = "moderator", "Модератор"
        ADMIN = "admin", "Админ"

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="profile")
    role = models.CharField(max_length=20, choices=Role.choices, default=Role.CREATOR)

    class Meta:
        verbose_name = "Профиль"
        verbose_name_plural = "Профили"

    def __str__(self):
        return f"{self.user.username} ({self.get_role_display()})"

    def is_creator(self):
        return self.role in (self.Role.CREATOR, self.Role.MODERATOR, self.Role.ADMIN)

    def is_moderator(self):
        return self.role in (self.Role.MODERATOR, self.Role.ADMIN)

    def is_admin(self):
        return self.role == self.Role.ADMIN


## Portfolio


class PortfolioItem(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField(default="")
    created_at = models.DateTimeField(auto_now_add=True)
    creator = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, related_name="portfolio_items"
    )
    tags = TaggableManager()


class PortfolioImage(models.Model):
    item = models.ForeignKey(
        PortfolioItem, related_name="images", on_delete=models.CASCADE
    )
    image = models.ImageField(upload_to="portfolio_photos/")
    is_main = models.BooleanField(default=False)

    class Meta:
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
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.NEW)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.name} - {self.created_at:%d.%m.%Y}"
