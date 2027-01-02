from django.conf import settings
from django.core.mail import EmailMessage
from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from django.utils.translation import gettext_lazy as _
from django.views.decorators.http import require_POST
from django.views.generic import TemplateView

from apps.core.forms import ContactForm


class ToastView(TemplateView):
    template_name = "core/partials/toasts.html"


class IndexView(TemplateView):
    template_name = "core/index.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(
            {
                "selected": "index",
                "form": ContactForm(),
            }
        )
        return context


@login_required
@require_POST
def send_features_view(request):
    form = ContactForm(request.POST)
    if not form.is_valid():
        return render(
            request,
            "core/partials/send_form_btn.html",
            {"message": _("Form cannot be sent. Please try again later")},
        )

    full_name = form.cleaned_data["full_name"]
    email = form.cleaned_data["email"]
    message = form.cleaned_data["message"]

    try:
        # The user's address goes to Reply-To: mail servers reject or rewrite
        # a sender that is not the authenticated account
        EmailMessage(
            subject=f"Message from {full_name} ({email})!",
            body=message,
            from_email=settings.EMAIL_HOST_USER,
            to=[settings.EMAIL_HOST_USER],
            reply_to=[email],
        ).send()
        return render(
            request,
            "core/partials/send_form_btn.html",
            {"message": _("Form sent successfully!")},
        )
    except Exception:
        return render(
            request,
            "core/partials/send_form_btn.html",
            {"message": _("Form cannot be sent. Please try again later")},
        )
