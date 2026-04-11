from django.urls import path
from . import views

urlpatterns = [
    path("", views.landing, name="landing"),
    path("portfolio/", views.portfolio, name="portfolio"),
    path("portfolio/<int:pk>/", views.portfolio_detail, name="portfolio_detail"),
    path("portfolio/<int:pk>/delete/", views.portfolio_delete, name="portfolio_delete"),
]
