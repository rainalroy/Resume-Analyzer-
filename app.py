from flask import Flask, render_template, request, redirect, session
from werkzeug.security import generate_password_hash, check_password_hash
import re
import docx2txt
import PyPDF2

app = Flask(__name__)
app.secret_key = "your_secret_key"

# -------------------------
# Temporary User DB
# -------------------------
users = {}

# -------------------------
# Extract Text
# -------------------------

def extract_text(file):
    if file.filename.endswith('.pdf'):
        reader = PyPDF2.PdfReader(file)
        text = ""
        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text
        return text

    elif file.filename.endswith('.docx'):
        return docx2txt.process(file)

    return ""


# -------------------------
# Extract Data
# -------------------------

def extract_name(text):
    lines = text.split("\n")
    for line in lines:
        if len(line.split()) >= 2 and line[0].isalpha():
            return line.strip()
    return "Not Found"


def extract_email(text):
    match = re.search(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", text)
    return match.group(0) if match else "Not Found"


# Master skill list
MASTER_SKILLS = [
    "Python", "Java", "C", "C++", "HTML", "CSS", "JavaScript",
    "React", "Node.js", "SQL", "MySQL", "MongoDB",
    "Machine Learning", "Deep Learning", "Data Science",
    "Communication", "Leadership", "Problem Solving",
    "Teamwork", "Time Management", "Flask", "Django",
    "Cloud", "AWS", "Azure", "Git", "DevOps", "Linux"
]


def extract_skills(text):
    found = [s for s in MASTER_SKILLS if s.lower() in text.lower()]
    return found


def missing_skills(found):
    return [s for s in MASTER_SKILLS if s not in found]


def highlight_keywords(text, skills):
    matched = {}
    for k in skills:
        regex = re.compile(k, re.IGNORECASE)
        matched[k] = len(regex.findall(text))
    return matched


def generate_summary(text):
    text = " ".join(text.split()[:120])
    return text + "..." if len(text) > 120 else text


def generate_score(found_skills):
    total = len(MASTER_SKILLS)
    obtained = len(found_skills)
    score = int((obtained / total) * 100)
    return score


def generate_career_stability(found_skills):
    tech = [s for s in found_skills if s not in ["Communication", "Teamwork", "Leadership"]]
    soft = [s for s in found_skills if s in ["Communication", "Teamwork", "Leadership"]]

    if len(tech) >= 6 and len(soft) >= 2:
        return "High Stability for 80 Years"
    elif len(tech) >= 3:
        return "Moderate Stability — Upgrade skills to stay future-proof"
    else:
        return "Low Stability — Add more technical skills"


def generate_questions(keywords):
    qlist = []
    for k in keywords:
        qlist.append(f"What is {k}?")
        qlist.append(f"Explain a real project where you used {k}.")
    return qlist


def derivative_questions(keywords):
    dlist = []
    for k in keywords:
        dlist.append(f"What advanced concepts are related to {k}?")
        dlist.append(f"How does {k} differ from alternatives?")
    return dlist


# -------------------------
# Routes
# -------------------------

@app.route("/")
def index():
    return render_template("index.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        if email in users:
            return "User already exists!"

        users[email] = generate_password_hash(password)
        return redirect("/login")

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        if email not in users:
            return "User not found!"

        if not check_password_hash(users[email], password):
            return "Incorrect password!"

        session["user"] = email
        return redirect("/upload")

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.pop("user", None)
    return redirect("/")


@app.route("/upload")
def upload():
    if "user" not in session:
        return redirect("/login")
    return render_template("ResumeUpload.html")


@app.route("/analyze", methods=["POST"])
def analyze():
    if "user" not in session:
        return redirect("/login")

    file = request.files["resume"]
    text = extract_text(file)

    name = extract_name(text)
    email = extract_email(text)
    found_sk = extract_skills(text)
    missing = missing_skills(found_sk)
    summary = generate_summary(text)
    score = generate_score(found_sk)
    stability = generate_career_stability(found_sk)
    highlighted = highlight_keywords(text, found_sk)
    gen_qs = generate_questions(found_sk)
    der_qs = derivative_questions(found_sk)

    return render_template(
        "AnalyzeResult.html",
        name=name,
        email=email,
        skills=found_sk,
        missing=missing,
        summary=summary,
        score=score,
        stability=stability,
        highlighted=highlighted,
        gen_qs=gen_qs,
        der_qs=der_qs
    )


if __name__ == "__main__":
    app.run(debug=True)