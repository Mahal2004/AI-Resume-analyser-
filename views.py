from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q, Count
from django.http import FileResponse, Http404
from django.conf import settings
from .models import (
    CandidateProfile, HRProfile, Resume, Subscription, 
    HRRequirement, DownloadHistory, Skill
)
from .forms import (
    CandidateRegistrationForm, HRRegistrationForm, 
    ResumeUploadForm, HRRequirementForm, SkillSearchForm
)
from .utils import extract_text_from_resume, extract_skills_from_text
from datetime import datetime, timedelta
import os


def home(request):
    """Home page view"""
    context = {
        'total_candidates': CandidateProfile.objects.count(),
        'total_hr': HRProfile.objects.count(),
        'total_resumes': Resume.objects.filter(is_active=True).count(),
    }
    return render(request, 'core/home.html', context)


def candidate_register(request):
    """Candidate registration view"""
    if request.method == 'POST':
        form = CandidateRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            
            # Create candidate profile
            CandidateProfile.objects.create(
                user=user,
                phone=form.cleaned_data['phone'],
                location=form.cleaned_data.get('location', ''),
                experience_years=form.cleaned_data.get('experience_years', 0),
                current_company=form.cleaned_data.get('current_company', '')
            )
            
            messages.success(request, 'Registration successful! Please login.')
            return redirect('login')
    else:
        form = CandidateRegistrationForm()
    
    return render(request, 'core/candidate_register.html', {'form': form})


def hr_register(request):
    """HR registration view"""
    if request.method == 'POST':
        form = HRRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            
            # Create HR profile
            HRProfile.objects.create(
                user=user,
                company_name=form.cleaned_data['company_name'],
                phone=form.cleaned_data['phone'],
                location=form.cleaned_data.get('location', ''),
                website=form.cleaned_data.get('website', '')
            )
            
            messages.success(request, 'Registration successful! Please proceed with payment.')
            return redirect('login')
    else:
        form = HRRegistrationForm()
    
    return render(request, 'core/hr_register.html', {'form': form})


def user_login(request):
    """User login view"""
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            login(request, user)
            messages.success(request, 'Login successful!')
            return redirect('dashboard')
        else:
            messages.error(request, 'Invalid username or password.')
    
    return render(request, 'core/login.html')


@login_required
def user_logout(request):
    """User logout view"""
    logout(request)
    messages.success(request, 'Logged out successfully!')
    return redirect('home')


@login_required
def dashboard(request):
    """Main dashboard - redirects based on user type"""
    # Check if user is candidate
    if hasattr(request.user, 'candidate_profile'):
        return redirect('candidate_dashboard')
    # Check if user is HR
    elif hasattr(request.user, 'hr_profile'):
        return redirect('hr_dashboard')
    else:
        messages.error(request, 'Profile not found. Please contact administrator.')
        return redirect('home')


@login_required
def candidate_dashboard(request):
    """Candidate dashboard view"""
    try:
        profile = request.user.candidate_profile
        resumes = Resume.objects.filter(candidate=profile, is_active=True)
        
        context = {
            'profile': profile,
            'resumes': resumes,
            'total_resumes': resumes.count(),
        }
        return render(request, 'core/candidate_dashboard.html', context)
    except CandidateProfile.DoesNotExist:
        messages.error(request, 'Candidate profile not found.')
        return redirect('home')


@login_required
def upload_resume(request):
    """Resume upload view for candidates"""
    try:
        profile = request.user.candidate_profile
    except CandidateProfile.DoesNotExist:
        messages.error(request, 'Only candidates can upload resumes.')
        return redirect('home')
    
    if request.method == 'POST':
        form = ResumeUploadForm(request.POST, request.FILES)
        if form.is_valid():
            resume = form.save(commit=False)
            resume.candidate = profile
            resume.original_filename = request.FILES['file'].name
            resume.save()
            
            # Extract text from resume
            file_path = resume.file.path
            extracted_text = extract_text_from_resume(file_path)
            resume.extracted_text = extracted_text
            
            # Extract skills
            skills = extract_skills_from_text(extracted_text)
            resume.skills.set(skills)
            resume.save()
            
            messages.success(request, f'Resume uploaded successfully! {len(skills)} skills detected.')
            return redirect('candidate_dashboard')
    else:
        form = ResumeUploadForm()
    
    return render(request, 'core/upload_resume.html', {'form': form})


@login_required
def hr_dashboard(request):
    """HR dashboard view"""
    try:
        profile = request.user.hr_profile
        
        # Check subscription status
        has_subscription = profile.has_active_subscription()
        active_subscription = profile.get_active_subscription()
        
        # Get requirements
        requirements = HRRequirement.objects.filter(hr_profile=profile, is_active=True)
        
        # Get download history
        recent_downloads = DownloadHistory.objects.filter(hr_profile=profile).order_by('-downloaded_at')[:10]
        
        context = {
            'profile': profile,
            'has_subscription': has_subscription,
            'subscription': active_subscription,
            'requirements': requirements,
            'recent_downloads': recent_downloads,
        }
        return render(request, 'core/hr_dashboard.html', context)
    except HRProfile.DoesNotExist:
        messages.error(request, 'HR profile not found.')
        return redirect('home')


@login_required
def subscription_payment(request):
    """Subscription payment view for HR"""
    try:
        profile = request.user.hr_profile
    except HRProfile.DoesNotExist:
        messages.error(request, 'Only HR can subscribe.')
        return redirect('home')
    
    # Check if already has active subscription
    if profile.has_active_subscription():
        messages.info(request, 'You already have an active subscription.')
        return redirect('hr_dashboard')
    
    if request.method == 'POST':
        # Mock payment - In production, integrate with Razorpay
        subscription = Subscription.objects.create(
            hr_profile=profile,
            amount=settings.SUBSCRIPTION_AMOUNT,
            payment_status='completed',
            payment_id=f'PAY_{datetime.now().timestamp()}',
            download_limit=settings.DOWNLOAD_LIMIT,
            is_active=True
        )
        
        messages.success(request, 'Subscription activated successfully!')
        return redirect('hr_dashboard')
    
    context = {
        'amount': settings.SUBSCRIPTION_AMOUNT,
        'download_limit': settings.DOWNLOAD_LIMIT,
    }
    return render(request, 'core/subscription_payment.html', context)


@login_required
def create_requirement(request):
    """Create job requirement view for HR"""
    try:
        profile = request.user.hr_profile
    except HRProfile.DoesNotExist:
        messages.error(request, 'Only HR can create requirements.')
        return redirect('home')
    
    if not profile.has_active_subscription():
        messages.warning(request, 'Please subscribe to create requirements.')
        return redirect('subscription_payment')
    
    if request.method == 'POST':
        form = HRRequirementForm(request.POST)
        if form.is_valid():
            requirement = form.save(commit=False)
            requirement.hr_profile = profile
            requirement.save()
            form.save_m2m()  # Save many-to-many relationships
            
            messages.success(request, 'Requirement created successfully!')
            return redirect('view_matching_resumes', requirement_id=requirement.id)
    else:
        form = HRRequirementForm()
    
    return render(request, 'core/create_requirement.html', {'form': form})


@login_required
def view_matching_resumes(request, requirement_id):
    """View resumes matching a specific requirement"""
    try:
        profile = request.user.hr_profile
    except HRProfile.DoesNotExist:
        messages.error(request, 'Only HR can view resumes.')
        return redirect('home')
    
    if not profile.has_active_subscription():
        messages.warning(request, 'Please subscribe to view resumes.')
        return redirect('subscription_payment')
    
    requirement = get_object_or_404(HRRequirement, id=requirement_id, hr_profile=profile)
    required_skills = requirement.required_skills.all()
    
    # Get all active resumes
    all_resumes = Resume.objects.filter(is_active=True).prefetch_related('skills')
    
    # Calculate match percentage for each resume
    matched_resumes = []
    for resume in all_resumes:
        match_percentage = resume.get_skill_match_percentage(required_skills)
        if match_percentage > 0:
            matched_resumes.append({
                'resume': resume,
                'match_percentage': match_percentage,
                'matched_skills': set(resume.skills.all()).intersection(set(required_skills))
            })
    
    # Sort by match percentage (highest first)
    matched_resumes.sort(key=lambda x: x['match_percentage'], reverse=True)
    
    context = {
        'requirement': requirement,
        'matched_resumes': matched_resumes,
        'total_matches': len(matched_resumes),
        'subscription': profile.get_active_subscription(),
    }
    return render(request, 'core/view_matching_resumes.html', context)


@login_required
def search_resumes(request):
    """Advanced resume search view for HR"""
    try:
        profile = request.user.hr_profile
    except HRProfile.DoesNotExist:
        messages.error(request, 'Only HR can search resumes.')
        return redirect('home')
    
    if not profile.has_active_subscription():
        messages.warning(request, 'Please subscribe to search resumes.')
        return redirect('subscription_payment')
    
    matched_resumes = []
    form = SkillSearchForm(request.GET or None)
    
    if request.GET and form.is_valid():
        selected_skills = form.cleaned_data.get('skills')
        min_match = form.cleaned_data.get('min_match_percentage', 50)
        
        if selected_skills:
            all_resumes = Resume.objects.filter(is_active=True).prefetch_related('skills')
            
            for resume in all_resumes:
                match_percentage = resume.get_skill_match_percentage(selected_skills)
                if match_percentage >= min_match:
                    matched_resumes.append({
                        'resume': resume,
                        'match_percentage': match_percentage,
                        'matched_skills': set(resume.skills.all()).intersection(set(selected_skills))
                    })
            
            matched_resumes.sort(key=lambda x: x['match_percentage'], reverse=True)
    
    context = {
        'form': form,
        'matched_resumes': matched_resumes,
        'subscription': profile.get_active_subscription(),
    }
    return render(request, 'core/search_resumes.html', context)


@login_required
def download_resume(request, resume_id):
    """Download resume view for HR"""
    try:
        profile = request.user.hr_profile
    except HRProfile.DoesNotExist:
        messages.error(request, 'Only HR can download resumes.')
        return redirect('home')
    
    subscription = profile.get_active_subscription()
    if not subscription:
        messages.warning(request, 'Please subscribe to download resumes.')
        return redirect('subscription_payment')
    
    if not subscription.can_download():
        messages.error(request, 'Download limit reached. Please renew subscription.')
        return redirect('hr_dashboard')
    
    resume = get_object_or_404(Resume, id=resume_id, is_active=True)
    
    # Record download
    DownloadHistory.objects.create(
        hr_profile=profile,
        resume=resume,
        subscription=subscription
    )
    
    # Increment download count
    subscription.increment_download()
    
    # Serve file
    try:
        file_path = resume.file.path
        if os.path.exists(file_path):
            response = FileResponse(open(file_path, 'rb'))
            response['Content-Disposition'] = f'attachment; filename="{resume.original_filename}"'
            messages.success(request, 'Resume downloaded successfully!')
            return response
        else:
            raise Http404('File not found.')
    except Exception as e:
        messages.error(request, f'Error downloading file: {str(e)}')
        return redirect('hr_dashboard')


@login_required
def view_resume_details(request, resume_id):
    """View detailed resume information"""
    try:
        profile = request.user.hr_profile
    except HRProfile.DoesNotExist:
        messages.error(request, 'Only HR can view resume details.')
        return redirect('home')
    
    if not profile.has_active_subscription():
        messages.warning(request, 'Please subscribe to view resume details.')
        return redirect('subscription_payment')
    
    resume = get_object_or_404(Resume, id=resume_id, is_active=True)
    
    context = {
        'resume': resume,
        'candidate': resume.candidate,
        'skills': resume.skills.all(),
    }
    return render(request, 'core/resume_details.html', context)


@login_required
def my_requirements(request):
    """View all requirements created by HR"""
    try:
        profile = request.user.hr_profile
    except HRProfile.DoesNotExist:
        messages.error(request, 'Only HR can view requirements.')
        return redirect('home')
    
    requirements = HRRequirement.objects.filter(hr_profile=profile).order_by('-created_at')
    
    context = {
        'requirements': requirements,
    }
    return render(request, 'core/my_requirements.html', context)