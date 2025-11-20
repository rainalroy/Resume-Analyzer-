import PyPDF2
import docx
import re
import spacy
import nltk
from nltk.corpus import stopwords
nltk.download('stopwords')

nlp = spacy.load('en_core_web_sm')

def extract_text(filepath):
    if filepath.endswith(".pdf"):
        text = ""
        with open(filepath, 'rb') as f:
            reader = PyPDF2.PdfReader(f)
            for page in reader.pages:
                text += page.extract_text() + "\n"
        return text
    elif filepath.endswith(".docx"):
        doc = docx.Document(filepath)
        return "\n".join([p.text for p in doc.paragraphs])
    else:
        return ""

def analyze_resume(filepath):
    text = extract_text(filepath)

    # Extract contact details
    email = re.findall(r'\S+@\S+', text)
    phone = re.findall(r'\b\d{10}\b', text)
    
    # Extract skills
    skills_list = ["Python", "Java", "C++", "HTML", "CSS", "JavaScript", "SQL",
                   "Machine Learning", "Data Analysis", "Communication", "Leadership"]
    found_skills = [skill for skill in skills_list if skill.lower() in text.lower()]
    
    # Named Entity Recognition (Education, Experience)
    doc = nlp(text)
    education = [ent.text for ent in doc.ents if ent.label_ == "ORG" or "University" in ent.text]
    experience = [sent.text for sent in doc.sents if "experience" in sent.text.lower()]

    # Simple interview question generator
    interview_questions = []
    for skill in found_skills:
        interview_questions.append(f"Can you explain your experience with {skill}?")
    if not interview_questions:
        interview_questions.append("Tell me about your previous work experience.")
        interview_questions.append("What are your strengths and weaknesses?")

    result = {
        "emails": email,
        "phones": phone,
        "skills": found_skills,
        "education": education[:5],
        "experience": experience[:3],
        "interview_questions": interview_questions
    }

    return result