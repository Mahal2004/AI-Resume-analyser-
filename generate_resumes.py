import random
import os
from faker import Faker
from docx import Document
from reportlab.pdfgen import canvas

fake = Faker()

# output directory
OUTPUT_DIR = "media/resumes"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# sample data pools
SKILLS = [
    "Python", "Django", "Flask", "React", "JavaScript", "HTML", "CSS",
    "SQL", "NoSQL", "Git", "Docker", "Kubernetes", "AWS", "Machine Learning",
    "AI", "REST APIs", "Agile", "JIRA", "Linux"
]

EDUCATION = [
    "B.Sc. Computer Science",
    "B.E. Information Technology",
    "B.Tech Computer Engineering",
    "M.Sc. Computer Science",
    "M.Tech Software Engineering"
]

WORK_TITLES = [
    "Software Engineer",
    "Backend Developer",
    "Frontend Developer",
    "Full Stack Developer",
    "Data Analyst",
]

COMPANIES = [
    "TechSolutions Inc", "WebWorks LLC", "InnovaSoft", "DataWave", "CodeCraft"
]


def create_docx_resume(filepath):
    doc = Document()
    doc.add_heading("Resume", 0)

    # Personal
    name = fake.name()
    doc.add_heading(name, level=1)
    doc.add_paragraph(f"Email: {fake.email()}")
    doc.add_paragraph(f"Phone: {fake.phone_number()}")

    # Education
    doc.add_heading("Education", level=2)
    doc.add_paragraph(random.choice(EDUCATION))

    # Experience
    doc.add_heading("Experience", level=2)
    job = random.choice(WORK_TITLES)
    company = random.choice(COMPANIES)
    years = f"{random.randint(1,5)} years"
    doc.add_paragraph(f"{job} at {company} ({years})")

    # Skills
    doc.add_heading("Skills", level=2)
    skills = random.sample(SKILLS, k=random.randint(5, 10))
    doc.add_paragraph(", ".join(skills))

    doc.save(filepath)


def create_pdf_resume(filepath):
    c = canvas.Canvas(filepath)
    c.setFont("Helvetica", 14)

    # Header
    name = fake.name()
    c.drawString(40, 800, f"Resume: {name}")
    c.drawString(40, 780, f"Email: {fake.email()}")
    c.drawString(40, 760, f"Phone: {fake.phone_number()}")

    # Education
    c.setFont("Helvetica-Bold", 12)
    c.drawString(40, 730, "Education:")
    c.setFont("Helvetica", 12)
    c.drawString(60, 710, random.choice(EDUCATION))

    # Experience
    c.setFont("Helvetica-Bold", 12)
    c.drawString(40, 680, "Experience:")
    c.setFont("Helvetica", 12)
    job = random.choice(WORK_TITLES)
    company = random.choice(COMPANIES)
    years = f"{random.randint(1,5)} years"
    c.drawString(60, 660, f"{job} at {company} ({years})")

    # Skills
    c.setFont("Helvetica-Bold", 12)
    c.drawString(40, 630, "Skills:")
    c.setFont("Helvetica", 12)
    skills = random.sample(SKILLS, k=random.randint(5, 10))
    c.drawString(60, 610, ", ".join(skills))

    c.save()


def main(count=100):
    print(f"Generating {count} resumes ...")

    for i in range(1, count + 1):
        # alternate formats
        if i % 2 == 0:
            filename = f"resume_{i:03}.docx"
            path = os.path.join(OUTPUT_DIR, filename)
            create_docx_resume(path)
        else:
            filename = f"resume_{i:03}.pdf"
            path = os.path.join(OUTPUT_DIR, filename)
            create_pdf_resume(path)

        print(f"Created → {filename}")

    print("✅ Generation complete!")


if __name__ == "__main__":
    main(100)
