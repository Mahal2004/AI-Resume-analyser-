from django.contrib import admin
from .models import (
    Skill, CandidateProfile, HRProfile, Resume, 
    Subscription, HRRequirement, DownloadHistory
)


@admin.register(Skill)
class SkillAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'created_at']
    search_fields = ['name', 'category']
    list_filter = ['category']


@admin.register(CandidateProfile)
class CandidateProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'phone', 'location', 'experience_years', 'created_at']
    search_fields = ['user__username', 'user__email', 'phone']
    list_filter = ['experience_years', 'created_at']


@admin.register(HRProfile)
class HRProfileAdmin(admin.ModelAdmin):
    list_display = ['company_name', 'user', 'phone', 'is_verified', 'created_at']
    search_fields = ['company_name', 'user__username', 'user__email']
    list_filter = ['is_verified', 'created_at']
    actions = ['verify_hr']

    def verify_hr(self, request, queryset):
        queryset.update(is_verified=True)
    verify_hr.short_description = "Verify selected HR profiles"


@admin.register(Resume)
class ResumeAdmin(admin.ModelAdmin):
    list_display = ['candidate', 'original_filename', 'upload_date', 'is_active']
    search_fields = ['candidate__user__username', 'original_filename']
    list_filter = ['upload_date', 'is_active']
    filter_horizontal = ['skills']


@admin.register(Subscription)
class SubscriptionAdmin(admin.ModelAdmin):
    list_display = ['hr_profile', 'amount', 'payment_status', 'start_date', 'end_date', 'is_active', 'downloads_used', 'download_limit']
    search_fields = ['hr_profile__company_name', 'payment_id']
    list_filter = ['payment_status', 'is_active', 'created_at']
    readonly_fields = ['created_at']


@admin.register(HRRequirement)
class HRRequirementAdmin(admin.ModelAdmin):
    list_display = ['title', 'hr_profile', 'min_experience', 'max_experience', 'is_active', 'created_at']
    search_fields = ['title', 'hr_profile__company_name']
    list_filter = ['is_active', 'created_at']
    filter_horizontal = ['required_skills']


@admin.register(DownloadHistory)
class DownloadHistoryAdmin(admin.ModelAdmin):
    list_display = ['hr_profile', 'resume', 'subscription', 'downloaded_at']
    search_fields = ['hr_profile__company_name', 'resume__candidate__user__username']
    list_filter = ['downloaded_at']
    readonly_fields = ['downloaded_at']