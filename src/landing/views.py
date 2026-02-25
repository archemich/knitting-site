from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from .forms import ContactForm
from .models import Feedback, PortfolioItem


def landing(request):
    if request.method == "POST":
        form = ContactForm(request.POST)
        if form.is_valid():
            Feedback.objects.create(
                name=form.cleaned_data["name"],
                email=form.cleaned_data["email"],
                phone=form.cleaned_data.get("phone", ""),
                message=form.cleaned_data["message"],
            )
            form.send_email()
            messages.success(request, "Спасибо! Ваша заявка отправлена.")
            return redirect("landing")
    else:
        form = ContactForm()

    return render(request, "landing/index.html", {"form": form})


def portfolio(request):
    items = PortfolioItem.objects.prefetch_related("images").all()
    return render(request, "landing/portfolio.html", {"items": items})


def portfolio_detail(request, pk):
    item = get_object_or_404(PortfolioItem.objects.prefetch_related("images"), pk=pk)
    return render(request, "landing/portfolio_detail.html", {"item": item})
