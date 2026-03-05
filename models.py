from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import timedelta


class Skill(models.Model):
    """Model for storing skills"""
    name = models.CharField(max_length=100, unique=True)
    category = models.CharField(max_length=50, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name


class CandidateProfile(models.Model):
    """Extended profile for candidates"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='candidate_profile')
    phone = models.CharField(max_length=15, blank=True)
    location = models.CharField(max_length=100, blank=True)
    experience_years = models.IntegerField(default=0)
    current_company = models.CharField(max_length=200, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user.get_full_name()} - Candidate"


class HRProfile(models.Model):
    """Extended profile for HR/Recruiters"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='hr_profile')
    company_name = models.CharField(max_length=200)
    phone = models.CharField(max_length=15)
    location = models.CharField(max_length=100, blank=True)
    website = models.URLField(blank=True)
    is_verified = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.company_name} - {self.user.get_full_name()}"

    def has_active_subscription(self):
        """Check if HR has an active subscription"""
        return self.subscriptions.filter(
            is_active=True,
            end_date__gte=timezone.now()
        ).exists()

    def get_active_subscription(self):
        """Get the active subscription"""
        return self.subscriptions.filter(
            is_active=True,
            end_date__gte=timezone.now()
        ).first()


class Resume(models.Model):
    """Model for storing candidate resumes"""
    candidate = models.ForeignKey(CandidateProfile, on_delete=models.CASCADE, related_name='resumes')
    file = models.FileField(upload_to='resumes/%Y/%m/')
    original_filename = models.CharField(max_length=255)
    extracted_text = models.TextField(blank=True)
    skills = models.ManyToManyField(Skill, related_name='resumes', blank=True)
    upload_date = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['-upload_date']

    def __str__(self):
        return f"{self.candidate.user.get_full_name()} - {self.original_filename}"

    def get_skill_match_percentage(self, required_skills):
        """Calculate skill match percentage"""
        if not required_skills:
            return 0
        
        candidate_skills = set(self.skills.values_list('id', flat=True))
        required_skill_ids = set(required_skills.values_list('id', flat=True))
        
        if not required_skill_ids:
            return 0
            
        matched = candidate_skills.intersection(required_skill_ids)
        percentage = (len(matched) / len(required_skill_ids)) * 100
        return round(percentage, 2)


class Subscription(models.Model):
    """Model for HR subscription management"""
    PAYMENT_STATUS = [
        ('pending', 'Pending'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
    ]

    hr_profile = models.ForeignKey(HRProfile, on_delete=models.CASCADE, related_name='subscriptions')
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    payment_status = models.CharField(max_length=20, choices=PAYMENT_STATUS, default='pending')
    payment_id = models.CharField(max_length=100, blank=True)
    start_date = models.DateTimeField(default=timezone.now)
    end_date = models.DateTimeField()
    is_active = models.BooleanField(default=True)
    download_limit = models.IntegerField(default=100)
    downloads_used = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.hr_profile.company_name} - {self.payment_status}"

    def save(self, *args, **kwargs):
        if not self.end_date:
            self.end_date = self.start_date + timedelta(days=365)
        super().save(*args, **kwargs)

    def can_download(self):
        """Check if HR can download more resumes"""
        return self.is_active and self.downloads_used < self.download_limit

    def increment_download(self):
        """Increment download count"""
        if self.can_download():
            self.downloads_used += 1
            self.save()
            return True
        return False


class HRRequirement(models.Model):
    """Model for HR job requirements"""
    hr_profile = models.ForeignKey(HRProfile, on_delete=models.CASCADE, related_name='requirements')
    title = models.CharField(max_length=200)
    required_skills = models.ManyToManyField(Skill, related_name='requirements')
    min_experience = models.IntegerField(default=0)
    max_experience = models.IntegerField(default=20)
    location = models.CharField(max_length=100, blank=True)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.title} - {self.hr_profile.company_name}"


class DownloadHistory(models.Model):
    """Model for tracking resume downloads"""
    hr_profile = models.ForeignKey(HRProfile, on_delete=models.CASCADE, related_name='downloads')
    resume = models.ForeignKey(Resume, on_delete=models.CASCADE, related_name='downloads')
    subscription = models.ForeignKey(Subscription, on_delete=models.CASCADE, related_name='download_records')
    downloaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-downloaded_at']

    def __str__(self):
        return f"{self.hr_profile.company_name} downloaded {self.resume.candidate.user.get_full_name()}'s resume"