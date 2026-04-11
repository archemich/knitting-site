from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import User

from .models import PortfolioItem, PortfolioImage, Feedback, Profile


class ProfileInline(admin.StackedInline):
    model = Profile
    can_delete = False
    verbose_name = "Профиль"
    verbose_name_plural = "Профили"


class PortfolioImageInline(admin.StackedInline):
    model = PortfolioImage
    extra = 1
    fields = ("image", "is_main")


class UserAdmin(BaseUserAdmin):
    inlines = (ProfileInline,)

    def get_form(self, request, obj=None, **kwargs):
        form = super().get_form(request, obj, **kwargs)
        if obj and not request.user.profile.is_admin():
            for field in ["is_staff", "is_superuser", "groups", "user_permissions"]:
                if field in form.base_fields:
                    form.base_fields[field].disabled = True
        return form


@admin.register(PortfolioItem)
class PortfolioItemAdmin(admin.ModelAdmin):
    inlines = [PortfolioImageInline]
    list_display = ("title", "creator", "created_at")
    list_filter = ("created_at",)
    search_fields = ("title", "description")
    readonly_fields = ("created_at",)

    def save_model(self, request, obj, form, change):
        if not obj.creator:
            obj.creator = request.user
        super().save_model(request, obj, form, change)


@admin.register(Feedback)
class FeedbackAdmin(admin.ModelAdmin):
    list_display = ("name", "email", "status", "created_at")
    list_filter = ("status", "created_at")
    search_fields = ("name", "email", "message")
    readonly_fields = ("name", "email", "phone", "message", "created_at")


admin.site.unregister(User)
admin.site.register(User, UserAdmin)
