import PyPDF2
import docx
import re
from .models import Skill


def extract_text_from_pdf(file_path):
    """Extract text from PDF file"""
    try:
        text = ""
        with open(file_path, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)
            for page in pdf_reader.pages:
                text += page.extract_text()
        return text
    except Exception as e:
        print(f"Error extracting PDF: {e}")
        return ""


def extract_text_from_docx(file_path):
    """Extract text from DOCX file"""
    try:
        doc = docx.Document(file_path)
        text = ""
        for paragraph in doc.paragraphs:
            text += paragraph.text + "\n"
        return text
    except Exception as e:
        print(f"Error extracting DOCX: {e}")
        return ""


def extract_text_from_resume(file_path):
    """Extract text from resume based on file type"""
    if file_path.endswith('.pdf'):
        return extract_text_from_pdf(file_path)
    elif file_path.endswith('.docx') or file_path.endswith('.doc'):
        return extract_text_from_docx(file_path)
    return ""


def extract_skills_from_text(text):
    """Extract skills from resume text using keyword matching"""
    # Convert text to lowercase for matching
    text_lower = text.lower()
    
    # Get all skills from database
    all_skills = Skill.objects.all()
    found_skills = []
    
    for skill in all_skills:
        # Create pattern for whole word matching
        pattern = r'\b' + re.escape(skill.name.lower()) + r'\b'
        if re.search(pattern, text_lower):
            found_skills.append(skill)
    
    return found_skills


def calculate_skill_match(candidate_skills, required_skills):
    """Calculate skill match percentage"""
    if not required_skills:
        return 0
    
    candidate_skill_ids = set([skill.id for skill in candidate_skills])
    required_skill_ids = set([skill.id for skill in required_skills])
    
    if not required_skill_ids:
        return 0
    
    matched = candidate_skill_ids.intersection(required_skill_ids)
    percentage = (len(matched) / len(required_skill_ids)) * 100
    
    return round(percentage, 2)


def get_predefined_skills():
    """Return a list of predefined skills to populate database"""
    skills = [
        # Programming Languages
        'Python', 'Java', 'JavaScript', 'C++', 'C#', 'PHP', 'Ruby', 'Go', 'Rust', 'Swift',
        'Kotlin', 'TypeScript', 'R', 'MATLAB', 'Scala', 'Perl', 'Shell', 'PowerShell',
        
        # Web Technologies
        'HTML', 'CSS', 'React', 'Angular', 'Vue.js', 'Node.js', 'Django', 'Flask',
        'Express.js', 'Spring Boot', 'ASP.NET', 'Laravel', 'CodeIgniter', 'WordPress',
        'Bootstrap', 'Tailwind CSS', 'jQuery', 'AJAX', 'REST API', 'GraphQL',
        
        # Databases
        'MySQL', 'PostgreSQL', 'MongoDB', 'Oracle', 'SQL Server', 'SQLite', 'Redis',
        'Cassandra', 'DynamoDB', 'Firebase', 'MariaDB', 'Neo4j', 'Elasticsearch',
        
        # Cloud & DevOps
        'AWS', 'Azure', 'Google Cloud', 'Docker', 'Kubernetes', 'Jenkins', 'Git',
        'GitHub', 'GitLab', 'CI/CD', 'Terraform', 'Ansible', 'Linux', 'Unix',
        
        # Data Science & AI
        'Machine Learning', 'Deep Learning', 'TensorFlow', 'PyTorch', 'Scikit-learn',
        'Pandas', 'NumPy', 'Keras', 'NLP', 'Computer Vision', 'Data Analysis',
        'Data Visualization', 'Tableau', 'Power BI', 'Apache Spark', 'Hadoop',
        
        # Mobile Development
        'Android', 'iOS', 'React Native', 'Flutter', 'Xamarin', 'Swift UI',
        
        # Other Skills
        'Agile', 'Scrum', 'JIRA', 'Selenium', 'JUnit', 'Testing', 'Debugging',
        'Problem Solving', 'Communication', 'Team Leadership', 'Project Management',
        'Excel', 'MS Office', 'Photoshop', 'Figma', 'UI/UX Design', 'SEO', 'Digital Marketing'
    ]
    
    return skills