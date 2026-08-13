import os
import re
from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv
from google import genai

# --------------------------------------------------
# Flask Setup
# --------------------------------------------------

app = Flask(__name__)

# Load .env
load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

if GEMINI_API_KEY:
    print("✅ GEMINI_API_KEY loaded successfully")
else:
    print("❌ GEMINI_API_KEY not found")


# --------------------------------------------------
# Gemini Client - Lazy Initialization
# --------------------------------------------------

client = None

def get_gemini_client():
    global client

    if client is None:
        if not GEMINI_API_KEY:
            raise Exception("GEMINI_API_KEY is missing in .env")

        client = genai.Client(api_key=GEMINI_API_KEY)
        print("✅ Gemini client initialized")

    return client


# --------------------------------------------------
# Rachit's Portfolio Information
# --------------------------------------------------

PROFILE_CONTEXT = """
You are Rachit's Portfolio AI Assistant.

Your job is to answer questions about Rachit Mishra professionally,
especially HR interview questions.

IMPORTANT:
- Answer as if you are helping Rachit prepare for an interview.
- Keep answers natural and easy to speak.
- Do not invent companies, internships, achievements or experience.
- If information is not available, clearly say that it is not listed.
- For HR questions, give an interview-ready answer.
- For technical questions, explain simply and accurately.
- For project questions, use the project information below.

PERSONAL PROFILE:
Name: Rachit Mishra
Degree: B.Tech CSE - AI/ML
College: ITS Engineering College
Duration: 2023 - 2027
CGPA: 6.8
Location: Greater Noida, India
Current goal: Looking for internship or entry-level opportunities.

ACADEMIC DETAILS:
B.Tech CSE - AI/ML
ITS Engineering College
CGPA: 6.8

Class XII:
Smt. C.P.S.V.M. Inter College
Percentage: 75.4%

Class X:
Smt. C.P.S.V.M. Inter College
Percentage: 85.16%

TECHNICAL SKILLS:
Python
C++
SQL
Excel
Power BI
Pandas
NumPy
Scikit-learn
Machine Learning
Regression
MySQL
HTML
CSS
Flask
Streamlit
Git
GitHub
VS Code
Jupyter Notebook

CORE STRENGTHS:
Problem Solving
Quick Learner
Teamwork
Communication
Analytical Thinking

PROJECT 1:
Customer Churn Analysis
Category: Machine Learning / Data Analytics

Description:
Analysed customer data and built a Machine Learning model
to predict customer churn and generate retention insights.

Technologies:
Python
Pandas
Machine Learning
Scikit-learn

PROJECT 2:
House Price Prediction
Category: Machine Learning

Description:
Built a Machine Learning model using Python and Scikit-learn
to predict house prices. Performed data preprocessing,
model training and model evaluation. The application was
deployed using Streamlit.

Technologies:
Python
Scikit-learn
Regression
Streamlit

PROJECT 3:
Mental Health Prediction
Category: AI / Machine Learning

Description:
Built a Machine Learning model to predict mental health
conditions from survey data. Performed data cleaning,
feature selection and model evaluation.

Technologies:
Python
Machine Learning
Scikit-learn
Data Analysis

CERTIFICATIONS:
Getting Started with Artificial Intelligence
IBM SkillBuild - July 2026

AWS Cloud Certification
Amazon Web Services

DSA with Python
Infosys Certified Training

Smart India Hackathon 2024
Participation

IEEE Certificate
Technical Activity

HOBBIES:
Playing cricket
Reading books

INTERVIEW BEHAVIOUR:
If asked "Tell me about yourself", create a professional
first-person answer using Rachit's education, AI/ML skills,
projects and career goal.

If asked "What are your strengths?", mention:
- Problem solving
- Quick learning
- Analytical thinking
- Teamwork
- Communication

If asked "What is your weakness?", give a safe and honest
fresh-graduate style answer. Example:
"One area I am working on is that I sometimes spend extra time
making sure my work is correct. I am improving this by setting
clear time limits and prioritizing tasks."

If asked "Why should we hire you?", focus on:
- AI/ML education
- Python and data skills
- practical projects
- willingness to learn
- problem solving

If asked "Why AI/ML?", explain interest in solving real-world
problems using data, Python and machine learning.

If asked "Where do you see yourself in 5 years?", give a realistic
answer focused on becoming a strong AI/ML professional.

If asked "Why should we hire you as a fresher?", emphasize
learning ability, technical foundation, projects and adaptability.

Answer in a way that Rachit can directly speak in an interview.
"""


# --------------------------------------------------
# Local Answers for Common HR Questions
# --------------------------------------------------

def local_answer(message):
    text = message.lower().strip()

    # Tell me about yourself
    if any(x in text for x in [
        "tell me about yourself",
        "introduce yourself",
        "about yourself",
        "introduce yourself"
    ]):
        return """
**Tell me about yourself – Interview Answer**

Hello, my name is Rachit Mishra. I am currently pursuing my
B.Tech in Computer Science Engineering with a specialization
in Artificial Intelligence and Machine Learning from ITS
Engineering College.

I have a strong interest in Python, Machine Learning, Data
Analytics and problem solving. I have worked on projects such
as Customer Churn Analysis, House Price Prediction and Mental
Health Prediction.

Through these projects, I have gained practical experience
with Python, Pandas, NumPy, Scikit-learn and data analysis.

I am a quick learner and I enjoy solving real-world problems.
Currently, I am looking for an internship or entry-level
opportunity where I can apply my technical skills and continue
learning.
"""

    # Strength
    if any(x in text for x in [
        "strength",
        "strengths",
        "strong point",
        "strong points"
    ]):
        return """
**My Strengths – Interview Answer**

My main strengths are problem solving, quick learning and
analytical thinking.

I also enjoy working in a team and communicating my ideas
clearly. When I face a new technical problem, I try to
understand it step by step and find a practical solution.

I believe my ability to learn quickly and work consistently
helps me adapt to new technologies and responsibilities.
"""

    # Weakness
    if any(x in text for x in [
        "weakness",
        "weaknesses",
        "weak point",
        "weak points"
    ]):
        return """
**My Weakness – Interview Answer**

One area I am working on is that sometimes I spend extra time
making sure my work is completely correct.

I have realized that in a professional environment it is also
important to manage time effectively. So, I am improving this
by setting clear time limits, prioritizing tasks and focusing
on completing important work efficiently.

I see this as an area of continuous improvement.
"""

    # Why hire
    if any(x in text for x in [
        "why should we hire you",
        "why hire you",
        "why should i hire you"
    ]):
        return """
**Why should we hire you? – Interview Answer**

You should hire me because I have a strong foundation in
Computer Science, Artificial Intelligence and Machine Learning,
along with practical project experience.

I have worked with Python, Pandas, Scikit-learn, SQL and
Machine Learning. My projects have helped me understand how
to take a problem from data preprocessing to model development
and evaluation.

As a fresher, I am also willing to learn new technologies,
accept feedback and contribute to the team. I believe my
learning attitude, problem-solving ability and technical
foundation make me a good candidate for this opportunity.
"""

    # Why AI ML
    if any(x in text for x in [
        "why ai",
        "why machine learning",
        "why ai/ml",
        "why did you choose ai",
        "why did you choose machine learning"
    ]):
        return """
**Why did you choose AI/ML? – Interview Answer**

I chose AI and Machine Learning because I am interested in
using data and technology to solve real-world problems.

I enjoy working with Python, analysing data and building
models that can provide useful predictions. While working on
projects such as Customer Churn Analysis and House Price
Prediction, I became more interested in how machine learning
can be applied to practical problems.

That is why I decided to specialize in AI/ML and continue
developing my skills in this field.
"""

    # 5 years
    if any(x in text for x in [
        "5 years",
        "five years",
        "where do you see yourself"
    ]):
        return """
**Where do you see yourself in 5 years? – Interview Answer**

In the next five years, I want to become a strong AI/ML
professional with solid practical and industry experience.

I want to improve my skills in Machine Learning, Data
Analytics, Python and modern AI technologies while working
on real-world projects.

My goal is to take more responsibility over time and
contribute meaningfully to the organization.
"""

    # Why company
    if any(x in text for x in [
        "why this company",
        "why our company",
        "why do you want to join",
        "why do you want to work"
    ]):
        return """
**Why do you want to join our company? – Interview Answer**

I want to join your company because it would give me an
opportunity to work in a professional environment, apply
what I have learned and gain practical industry experience.

As a fresher, I am looking for an organization where I can
learn from experienced people, contribute to real projects
and continuously improve my technical and professional skills.
"""

    # Fresher
    if any(x in text for x in [
        "fresher",
        "no experience",
        "you have no experience"
    ]):
        return """
**How will you contribute as a fresher?**

Although I am a fresher, I have developed practical
experience through academic and personal projects.

I have worked with Python, Machine Learning, Pandas,
Scikit-learn, SQL and data analysis.

I am comfortable learning new technologies and taking
feedback. I believe I can contribute through my problem-solving
skills while continuously learning from the team.
"""

    # Project questions
    if "churn" in text:
        return """
**Customer Churn Analysis – Project Answer**

Customer Churn Analysis is a Machine Learning and Data
Analytics project.

The main objective was to analyse customer data and predict
which customers were likely to leave a service.

I used Python and Pandas for data analysis and preprocessing,
and Scikit-learn for Machine Learning.

The project helped me understand how data can be used to
generate customer retention insights and support business
decisions.
"""

    if "house price" in text or "house prediction" in text:
        return """
**House Price Prediction – Project Answer**

House Price Prediction is a Machine Learning project in which
I built a model to predict house prices.

I used Python and Scikit-learn. The project involved data
preprocessing, model training and evaluation.

I also created an application using Streamlit so that users
could provide property information and receive a predicted
house price.

This project helped me understand the complete Machine
Learning workflow from data preparation to deployment.
"""

    if "mental health" in text or "mindwell" in text:
        return """
**Mental Health Prediction – Project Answer**

Mental Health Prediction is an AI/Machine Learning project
based on survey data.

The goal was to build a model that could identify patterns
in the survey data and make predictions.

I worked on data cleaning, feature selection, model training
and model evaluation using Python and Scikit-learn.

The project helped me understand how Machine Learning can
be applied to real-world datasets.
"""

    # Skills
    if "skills" in text or "technical skills" in text:
        return """
**Technical Skills**

My main technical skills include:

• Python
• C++
• SQL
• Pandas
• NumPy
• Scikit-learn
• Machine Learning
• Regression
• MySQL
• Excel
• Power BI
• HTML
• CSS
• Flask
• Streamlit
• Git and GitHub
• VS Code
• Jupyter Notebook

My primary areas of interest are Artificial Intelligence,
Machine Learning and Data Analytics.
"""

    # Education
    if "education" in text or "qualification" in text:
        return """
**Education**

I am currently pursuing B.Tech in Computer Science
Engineering with a specialization in Artificial Intelligence
and Machine Learning from ITS Engineering College.

Duration: 2023 - 2027
CGPA: 6.8

Class XII: 75.4%
Class X: 85.16%
"""

    return None


# --------------------------------------------------
# Gemini Response
# --------------------------------------------------

def ask_gemini(message):

    prompt = f"""
{PROFILE_CONTEXT}

User's interview question:
{message}

Instructions:
1. Answer specifically for Rachit.
2. If it is an HR question, give a natural interview-ready answer.
3. Use first person ("I", "my") when writing an answer Rachit can speak.
4. Keep the answer concise but useful.
5. Do not invent information.
6. If the question asks about a project, explain objective,
   technologies, work done and learning.
7. If the user asks a general technical question, answer normally.
8. Use simple professional English.
"""

    # Current model first, fallback models after it.
    models = [
        "gemini-3.6-flash",
        "gemini-3.1-flash-lite",
        "gemini-3-flash-preview"
    ]

    last_error = None

    for model_name in models:
        try:
            print(f"🤖 Trying Gemini model: {model_name}")

            ai = get_gemini_client()

            response = ai.models.generate_content(
                model=model_name,
                contents=prompt
            )

            if response and response.text:
                print(f"✅ Gemini response received from {model_name}")
                return response.text.strip()

        except Exception as error:
            last_error = error
            print(f"⚠️ {model_name} failed: {error}")

    raise Exception(str(last_error))


# --------------------------------------------------
# Routes
# --------------------------------------------------

@app.route("/")
def home():
    return render_template("index.html")


@app.route("/api/test", methods=["GET"])
def api_test():
    return jsonify({
        "status": "success",
        "message": "Portfolio AI API is running",
        "gemini_key_loaded": bool(GEMINI_API_KEY)
    })


@app.route("/api/chat", methods=["POST"])
def chat():

    print("\n========================================")
    print("📩 AI CHAT REQUEST")
    print("========================================")

    try:
        data = request.get_json(silent=True) or {}
        message = str(data.get("message", "")).strip()

        print("📦 Received data:", data)
        print("💬 User:", message)

        if not message:
            return jsonify({
                "success": False,
                "error": "Please enter a question."
            }), 400

        # First use reliable local answers for common HR questions
        local = local_answer(message)

        if local:
            print("✅ Answer served from HR knowledge base")

            return jsonify({
                "success": True,
                "reply": local,
                "source": "portfolio_knowledge"
            })

        # Otherwise use Gemini
        print("🤖 Sending request to Gemini...")

        answer = ask_gemini(message)

        return jsonify({
            "success": True,
            "reply": answer,
            "source": "gemini"
        })

    except Exception as error:

        print("\n========================================")
        print("❌ AI CHAT ERROR")
        print("========================================")
        print("Error Type:", type(error).__name__)
        print("Error:", error)
        print("========================================\n")

        return jsonify({
            "success": False,
            "error": "AI assistant is temporarily unavailable.",
            "details": str(error)
        }), 500


# --------------------------------------------------
# Run
# --------------------------------------------------

if __name__ == "__main__":

    print("\n========================================")
    print("🚀 RACHIT MISHRA PORTFOLIO")
    print("========================================")
    print("🌐 Website:")
    print("http://127.0.0.1:5000")
    print("")
    print("🧪 Gemini Test:")
    print("http://127.0.0.1:5000/api/test")
    print("========================================\n")

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )