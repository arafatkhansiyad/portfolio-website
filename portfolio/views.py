from django.shortcuts import redirect, render

from .models import (
    Certification,
    ContactMessage,
    Education,
    Experience,
    Profile,
    Project,
    Service,
    SkillCategory,
    SocialLink,
)


def home(request):
    if request.method == "POST":
        # Hidden "website" field is a trap for spam bots; real people leave it empty
        if not request.POST.get("website"):
            name = request.POST.get("name", "").strip()
            email = request.POST.get("email", "").strip()
            subject = request.POST.get("subject", "").strip()
            message = request.POST.get("message", "").strip()
            if name and email and message:
                ContactMessage.objects.create(
                    name=name[:100],
                    email=email[:254],
                    subject=subject[:200],
                    message=message[:5000],
                )
                return redirect("/?sent=1#contact")
        return redirect("/?sent=0#contact")

    context = {
        "profile": Profile.objects.first(),
        "social_links": SocialLink.objects.filter(is_active=True),
        "services": Service.objects.all(),
        "projects": Project.objects.select_related("category"),
        "skill_categories": SkillCategory.objects.prefetch_related("skills"),
        "experiences": Experience.objects.all(),
        "educations": Education.objects.all(),
        "certifications": Certification.objects.all(),
        "sent": request.GET.get("sent"),
    }
    return render(request, "home.html", context)