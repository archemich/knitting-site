from django.db import models

from taggit.managers import TaggableManager
# Create your models here.

## Portfolio

class PortfolioItem(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField(default='')
    created_at = models.DateTimeField(auto_now_add=True)
    
    # Гибкие теги вместо категорий
    tags = TaggableManager()  # из django-taggit


class PortfolioImage(models.Model):
    item = models.ForeignKey(PortfolioItem, related_name='images', on_delete=models.CASCADE)
    image = models.ImageField(upload_to='portfolio_photos/')
    is_main = models.BooleanField(default=False)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['item'],
                condition=models.Q(is_main=True),
                name='unique_main_image_per_item'
            )
        ]

class Feedback(models.Model):
    class Status(models.TextChoices):
        NEW = 'new', 'Новое'
        REVIEWED = 'reviewed', 'Просмотрено'
        COMPLETED = 'completed', 'Обработано'
    name = models.CharField(max_length=100, editable=False)
    email = models.EmailField(editable=False)
    phone = models.CharField(max_length=20, blank=True, editable=False)
    message = models.TextField(editable=False)
    created_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.NEW
    )
    class Meta:
        ordering = ['-created_at']
    def __str__(self):
        return f"{self.name} - {self.created_at:%d.%m.%Y}"
