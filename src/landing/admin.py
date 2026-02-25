from django.contrib import admin

from .models import PortfolioItem, PortfolioImage, Feedback
# Register your models here.

class PortfolioImageInline(admin.StackedInline):
    model = PortfolioImage
    extra = 1  # количество пустых форм для добавления
    fields = ('image', 'is_main')

@admin.register(PortfolioItem)
class PortfolioItemAdmin(admin.ModelAdmin):
    inlines = [PortfolioImageInline]


@admin.register(Feedback)
class FeedbackAdmin(admin.ModelAdmin):
    pass