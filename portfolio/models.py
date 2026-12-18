from django.db import models
from django.utils.text import slugify


class Profile(models.Model):
    AVAILABILITY_CHOICES = [
        ("open", "Open to Work"),
        ("internship", "Open to Internships"),
        ("freelance", "Available for Freelance"),
        ("busy", "Currently Unavailable"),
    ]

    full_name = models.CharField(max_length=100)
    title = models.CharField(max_length=150, help_text="e.g. Aspiring Automation Specialist")
    tagline = models.CharField(max_length=250, blank=True)
    short_intro = models.TextField(help_text="Short text shown on the Home page")
    about_text = models.TextField(blank=True)
    career_objective = models.TextField(blank=True)
    email = models.EmailField()
    location = models.CharField(max_length=100, blank=True)
    availability = models.CharField(max_length=20, choices=AVAILABILITY_CHOICES, default="open")
    resume = models.FileField(upload_to="resume/", blank=True, null=True)

    class Meta:
        verbose_name = "Profile"
        verbose_name_plural = "Profile"

    def __str__(self):
        return self.full_name


class SocialLink(models.Model):
    name = models.CharField(max_length=50, help_text="e.g. GitHub")
    url = models.URLField()
    order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["order"]

    def __str__(self):
        return self.name


class Service(models.Model):
    title = models.CharField(max_length=100)
    description = models.TextField()
    icon = models.CharField(max_length=10, default="⚙️", help_text="An emoji, e.g. ⚙️")
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order"]

    def __str__(self):
        return self.title


class SkillCategory(models.Model):
    name = models.CharField(max_length=100)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order"]
        verbose_name_plural = "Skill categories"

    def __str__(self):
        return self.name


class Skill(models.Model):
    category = models.ForeignKey(SkillCategory, on_delete=models.CASCADE, related_name="skills")
    name = models.CharField(max_length=100)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order"]

    def __str__(self):
        return self.name


class ProjectCategory(models.Model):
    name = models.CharField(max_length=100)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order"]
        verbose_name_plural = "Project categories"

    def __str__(self):
        return self.name


class Project(models.Model):
    STATUS_CHOICES = [
        ("completed", "Completed"),
        ("in_progress", "In Progress"),
    ]
    GRADIENT_CHOICES = [
        ("blue", "Blue"),
        ("indigo", "Indigo"),
        ("cyan", "Cyan"),
        ("emerald", "Emerald"),
        ("orange", "Orange"),
        ("pink", "Pink"),
    ]

    title = models.CharField(max_length=150)
    slug = models.SlugField(max_length=170, unique=True, blank=True)
    category = models.ForeignKey(
        ProjectCategory, on_delete=models.SET_NULL, null=True, blank=True, related_name="projects"
    )
    short_description = models.CharField(max_length=250)
    problem = models.TextField(blank=True, help_text="What problem did this solve?")
    solution = models.TextField(blank=True, help_text="How did you solve it?")
    process = models.TextField(blank=True, help_text="Steps you followed")
    results = models.TextField(blank=True, help_text="Outcome / what you learned")
    technologies = models.CharField(max_length=300, help_text="Comma separated, e.g. Zapier, Python, Django")
    github_url = models.URLField(blank=True)
    live_url = models.URLField(blank=True)
    video_url = models.URLField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="completed")
    is_featured = models.BooleanField(default=False)
    gradient = models.CharField(max_length=20, choices=GRADIENT_CHOICES, default="blue")
    icon = models.CharField(max_length=10, default="🚀", help_text="An emoji for the card")
    order = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["order", "-created_at"]

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.title) or "project"
            slug = base
            n = 2
            while Project.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug = f"{base}-{n}"
                n += 1
            self.slug = slug
        super().save(*args, **kwargs)

    @property
    def technologies_list(self):
        return [t.strip() for t in self.technologies.split(",") if t.strip()]

    def __str__(self):
        return self.title


class Experience(models.Model):
    TYPE_CHOICES = [
        ("job", "Work Experience"),
        ("internship", "Internship"),
        ("volunteer", "Volunteer"),
    ]

    organization = models.CharField(max_length=150)
    position = models.CharField(max_length=150)
    type = models.CharField(max_length=20, choices=TYPE_CHOICES, default="job")
    start_date = models.DateField()
    end_date = models.DateField(blank=True, null=True)
    is_current = models.BooleanField(default=False)
    description = models.TextField(blank=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "-start_date"]

    def __str__(self):
        return f"{self.position} at {self.organization}"


class Education(models.Model):
    institution = models.CharField(max_length=150)
    degree = models.CharField(max_length=150)
    field_of_study = models.CharField(max_length=150, blank=True)
    start_year = models.PositiveIntegerField()
    end_year = models.PositiveIntegerField(blank=True, null=True, help_text="Leave empty if ongoing")
    description = models.TextField(blank=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "-start_year"]
        verbose_name_plural = "Education"

    def __str__(self):
        return f"{self.degree} - {self.institution}"


class Certification(models.Model):
    name = models.CharField(max_length=200)
    issuer = models.CharField(max_length=150)
    issue_date = models.DateField(blank=True, null=True)
    credential_url = models.URLField(blank=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "-issue_date"]

    def __str__(self):
        return self.name


class ContactMessage(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField()
    subject = models.CharField(max_length=200, blank=True)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.name} - {self.subject or 'No subject'}"
