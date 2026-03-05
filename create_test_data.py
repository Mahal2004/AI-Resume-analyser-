"""
Script to create sample test data for demonstration
Run: python manage.py shell < create_test_data.py
"""

from django.contrib.auth.models import User
from core.models import CandidateProfile, HRProfile, Skill, Subscription
from datetime import datetime, timedelta
from django.utils import timezone

print("Creating test data...")

# Create test candidate
try:
    candidate_user = User.objects.create_user(
        username='john_doe',
        email='john@example.com',
        password='password123',
        first_name='John',
        last_name='Doe'
    )
    
    candidate_profile = CandidateProfile.objects.create(
        user=candidate_user,
        phone='9876543210',
        location='Bangalore, India',
        experience_years=3,
        current_company='TechCorp Solutions'
    )
    print("✓ Created test candidate: john_doe / password123")
except Exception as e:
    print(f"Candidate already exists or error: {e}")

# Create test HR
try:
    hr_user = User.objects.create_user(
        username='hr_manager',
        email='hr@techcompany.com',
        password='password123',
        first_name='Sarah',
        last_name='Johnson'
    )
    
    hr_profile = HRProfile.objects.create(
        user=hr_user,
        company_name='Tech Innovations Pvt Ltd',
        phone='9876543211',
        location='Mumbai, India',
        website='https://techinnovations.com',
        is_verified=True
    )
    
    # Create active subscription for HR
    subscription = Subscription.objects.create(
        hr_profile=hr_profile,
        amount=5000,
        payment_status='completed',
        payment_id='TEST_PAY_001',
        start_date=timezone.now(),
        end_date=timezone.now() + timedelta(days=365),
        is_active=True,
        download_limit=100,
        downloads_used=5
    )
    print("✓ Created test HR: hr_manager / password123")
    print("✓ Created active subscription for HR")
except Exception as e:
    print(f"HR already exists or error: {e}")

# Create more test candidates
test_candidates = [
    {
        'username': 'priya_sharma',
        'email': 'priya@example.com',
        'first_name': 'Priya',
        'last_name': 'Sharma',
        'phone': '9876543212',
        'location': 'Delhi, India',
        'experience': 5,
        'company': 'DataSoft Technologies'
    },
    {
        'username': 'rajesh_kumar',
        'email': 'rajesh@example.com',
        'first_name': 'Rajesh',
        'last_name': 'Kumar',
        'phone': '9876543213',
        'location': 'Pune, India',
        'experience': 2,
        'company': 'WebSolutions India'
    },
    {
        'username': 'anita_verma',
        'email': 'anita@example.com',
        'first_name': 'Anita',
        'last_name': 'Verma',
        'phone': '9876543214',
        'location': 'Chennai, India',
        'experience': 4,
        'company': 'CloudTech Services'
    }
]

for candidate_data in test_candidates:
    try:
        user = User.objects.create_user(
            username=candidate_data['username'],
            email=candidate_data['email'],
            password='password123',
            first_name=candidate_data['first_name'],
            last_name=candidate_data['last_name']
        )
        
        CandidateProfile.objects.create(
            user=user,
            phone=candidate_data['phone'],
            location=candidate_data['location'],
            experience_years=candidate_data['experience'],
            current_company=candidate_data['company']
        )
        print(f"✓ Created candidate: {candidate_data['username']}")
    except Exception as e:
        print(f"Candidate {candidate_data['username']} already exists or error: {e}")

print("\n" + "="*50)
print("Test Data Creation Complete!")
print("="*50)
print("\nTest Credentials:")
print("-" * 50)
print("Candidate Login:")
print("  Username: john_doe")
print("  Password: password123")
print("")
print("HR Login:")
print("  Username: hr_manager")
print("  Password: password123")
print("  (Has active subscription with 95 downloads remaining)")
print("")
print("More test candidates:")
print("  - priya_sharma / password123")
print("  - rajesh_kumar / password123")
print("  - anita_verma / password123")
print("-" * 50)