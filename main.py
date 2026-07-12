import re
from typing import Dict, List, Tuple

import streamlit as st
from pypdf import PdfReader

try:
    import google.generativeai as genai
except ImportError:
    genai = None


st.set_page_config(
    page_title="AI Resume Analyzer",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)


st.markdown(
    """
    <style>
        .block-container {
            max-width: 1180px;
            padding-top: 2rem;
            padding-bottom: 3rem;
        }

        .main-title {
            text-align: center;
            font-size: 2.9rem;
            font-weight: 800;
            margin-bottom: 0.35rem;
        }

        .sub-title {
            text-align: center;
            color: #98a2b3;
            font-size: 1.05rem;
            margin-bottom: 2rem;
        }

        .footer-text {
            text-align: center;
            color: #98a2b3;
            font-size: 0.85rem;
            margin-top: 3rem;
        }

        div[data-testid="stMetric"] {
            border: 1px solid rgba(128, 128, 128, 0.25);
            padding: 1rem;
            border-radius: 14px;
        }
    </style>
    """,
    unsafe_allow_html=True
)


REQUIRED_SKILLS = [
    "Python",
    "SQL",
    "Machine Learning",
    "Git",
    "Docker",
    "Power BI",
    "AWS"
]


CAREER_SKILL_MAP = {
    "Python Developer": {
        "Python": 3,
        "SQL": 1,
        "Git": 1
    },
    "Data Analyst": {
        "SQL": 3,
        "Power BI": 3,
        "Python": 1
    },
    "Machine Learning Intern": {
        "Machine Learning": 4,
        "Python": 2,
        "SQL": 1
    },
    "Backend Developer": {
        "Python": 2,
        "SQL": 2,
        "Git": 1,
        "Docker": 1
    },
    "Cloud and DevOps Intern": {
        "AWS": 4,
        "Docker": 3,
        "Git": 1
    }
}


def get_gemini_api_key() -> str:
    try:
        return st.secrets["GEMINI_API_KEY"]
    except (KeyError, FileNotFoundError):
        return ""


def configure_gemini():
    api_key = get_gemini_api_key()

    if not api_key:
        return None

    if api_key == "PASTE_YOUR_GEMINI_API_KEY_HERE":
        return None

    if genai is None:
        return None

    try:
        genai.configure(api_key=api_key)

        return genai.GenerativeModel(
            "gemini-1.5-flash"
        )

    except Exception:
        return None


def extract_text_from_pdf(uploaded_file) -> str:
    try:
        pdf_reader = PdfReader(uploaded_file)
        extracted_pages = []

        for page in pdf_reader.pages:
            page_text = page.extract_text()

            if page_text:
                extracted_pages.append(page_text)

        return "\n".join(extracted_pages)

    except Exception as error:
        st.error(
            f"⚠️ Unable to read this PDF file: {error}"
        )

        return ""


def extract_text_from_txt(uploaded_file) -> str:
    try:
        return uploaded_file.getvalue().decode(
            "utf-8",
            errors="ignore"
        )

    except Exception as error:
        st.error(
            f"⚠️ Unable to read this TXT file: {error}"
        )

        return ""


def extract_resume_text(uploaded_file) -> str:
    file_extension = uploaded_file.name.split(".")[-1].lower()

    if file_extension == "pdf":
        return extract_text_from_pdf(uploaded_file)

    if file_extension == "txt":
        return extract_text_from_txt(uploaded_file)

    return ""


def detect_contact_information(
    resume_text: str
) -> Dict[str, str]:

    email_matches = re.findall(
        r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}",
        resume_text
    )

    phone_matches = re.findall(
        r"(?:\+91[-\s]?)?[6-9]\d{9}",
        resume_text
    )

    linkedin_matches = re.findall(
        r"https?://(?:www\.)?linkedin\.com/in/[A-Za-z0-9._-]+/?",
        resume_text
    )

    github_matches = re.findall(
        r"https?://(?:www\.)?github\.com/[A-Za-z0-9._-]+/?",
        resume_text
    )

    return {
        "email": email_matches[0] if email_matches else "",
        "phone": phone_matches[0] if phone_matches else "",
        "linkedin": linkedin_matches[0] if linkedin_matches else "",
        "github": github_matches[0] if github_matches else ""
    }


def analyze_skills(
    resume_text: str,
    required_skills: List[str]
) -> Tuple[List[str], List[str]]:

    resume_text_lower = resume_text.lower()

    found_skills = []
    missing_skills = []

    for skill in required_skills:
        if skill.lower() in resume_text_lower:
            found_skills.append(skill)
        else:
            missing_skills.append(skill)

    return found_skills, missing_skills


def calculate_match_score(
    found_skills: List[str],
    required_skills: List[str]
) -> int:

    if not required_skills:
        return 0

    score = (
        len(found_skills) /
        len(required_skills)
    ) * 100

    return round(score)


def calculate_profile_completeness(
    contact_information: Dict[str, str]
) -> int:

    completed_fields = sum([
        bool(contact_information["email"]),
        bool(contact_information["phone"]),
        bool(contact_information["linkedin"]),
        bool(contact_information["github"])
    ])

    return round(
        (completed_fields / 4) * 100
    )


def get_resume_rating(
    ats_score: int
) -> Tuple[str, str]:

    if ats_score >= 90:
        return (
            "success",
            "🌟 Outstanding Resume! Your profile strongly matches the requirements."
        )

    if ats_score >= 75:
        return (
            "info",
            "🚀 Great Job! Your resume is strong with a few areas to improve."
        )

    if ats_score >= 50:
        return (
            "warning",
            "📈 Good Start! Adding the missing skills can improve your score."
        )

    return (
        "error",
        "⚠️ Your resume needs significant improvement for these requirements."
    )
def generate_rule_based_summary(
    ats_score: int,
    found_skills: List[str],
    missing_skills: List[str]
) -> str:

    found_skills_text = (
        ", ".join(found_skills)
        if found_skills
        else "no required technical skills"
    )

    missing_skills_text = (
        ", ".join(missing_skills)
        if missing_skills
        else "no major required skills"
    )

    if ats_score >= 90:
        return f"""
Your resume demonstrates excellent technical knowledge in {found_skills_text}.

It includes almost all selected industry-relevant skills and shows strong alignment with the target requirements.

The remaining skill gaps are {missing_skills_text}.

Continue building advanced projects, adding measurable achievements, and keeping your professional profiles updated.
"""

    if ats_score >= 75:
        return f"""
Your resume shows strong technical knowledge in {found_skills_text}.

It covers most selected requirements and is suitable for relevant internship and entry-level opportunities.

You can strengthen it further by improving your knowledge of {missing_skills_text} and adding practical project experience.
"""

    if ats_score >= 50:
        return f"""
Your resume has a good foundation with skills such as {found_skills_text}.

However, important skills including {missing_skills_text} are currently missing.

Learning these technologies and demonstrating them through projects can significantly improve your resume match score.
"""

    return f"""
Your resume currently shows limited alignment with the selected technical requirements.

The detected skills are {found_skills_text}.

Focus on learning {missing_skills_text}, building beginner-friendly projects, and adding measurable achievements to your resume.
"""


def generate_ai_summary(
    gemini_model,
    resume_text: str,
    ats_score: int,
    found_skills: List[str],
    missing_skills: List[str]
) -> str:

    if gemini_model is None:
        return generate_rule_based_summary(
            ats_score,
            found_skills,
            missing_skills
        )

    prompt = f"""
You are a professional resume reviewer.

Analyze the following resume and provide a concise professional summary.

Resume Match Score:
{ats_score}%

Detected Skills:
{", ".join(found_skills) if found_skills else "None"}

Missing Skills:
{", ".join(missing_skills) if missing_skills else "None"}

Resume Text:
{resume_text[:12000]}

Instructions:
- Write in clear professional English.
- Keep the response between 120 and 180 words.
- Mention strengths.
- Mention important missing skills.
- Suggest practical improvements.
- Do not make hiring decisions.
- Do not include markdown tables.
"""

    try:
        response = gemini_model.generate_content(prompt)

        if response and getattr(response, "text", ""):
            return response.text.strip()

    except Exception:
        pass

    return generate_rule_based_summary(
        ats_score,
        found_skills,
        missing_skills
    )


def recommend_career_paths(
    found_skills: List[str]
) -> List[str]:

    career_scores = {
        career: 0
        for career in CAREER_SKILL_MAP
    }

    for career, skill_weights in CAREER_SKILL_MAP.items():
        for skill, weight in skill_weights.items():
            if skill in found_skills:
                career_scores[career] += weight

    sorted_careers = sorted(
        career_scores.items(),
        key=lambda item: item[1],
        reverse=True
    )

    return [
        career
        for career, score in sorted_careers
        if score > 0
    ][:4]


def build_recommendations(
    ats_score: int,
    missing_skills: List[str],
    contact_information: Dict[str, str]
) -> List[str]:

    recommendations = []

    for skill in missing_skills:
        recommendations.append(
            f"Learn {skill} and include at least one project demonstrating it."
        )

    if not contact_information["email"]:
        recommendations.append(
            "Add a professional email address."
        )

    if not contact_information["phone"]:
        recommendations.append(
            "Include a valid phone number."
        )

    if not contact_information["linkedin"]:
        recommendations.append(
            "Add your LinkedIn profile URL."
        )

    if not contact_information["github"]:
        recommendations.append(
            "Add your GitHub profile URL."
        )

    if ats_score < 80:
        recommendations.append(
            "Add measurable achievements using numbers wherever possible."
        )

    if ats_score < 70:
        recommendations.append(
            "Include internships, certifications, and real-world projects."
        )

    return recommendations


def get_star_rating(
    ats_score: int
) -> Tuple[str, str]:

    if ats_score >= 90:
        return "⭐⭐⭐⭐⭐", "Outstanding"

    if ats_score >= 75:
        return "⭐⭐⭐⭐☆", "Very Good"

    if ats_score >= 60:
        return "⭐⭐⭐☆☆", "Good"

    if ats_score >= 40:
        return "⭐⭐☆☆☆", "Needs Improvement"

    return "⭐☆☆☆☆", "Beginner Level"


gemini_model = configure_gemini()


with st.sidebar:
    st.title("⚙️ Analysis Settings")

    st.write(
        "Select the skills that should be used for resume matching."
    )

    selected_skills = st.multiselect(
        "🎯 Required Skills",
        options=REQUIRED_SKILLS,
        default=REQUIRED_SKILLS
    )

    st.divider()

    st.subheader("🤖 AI Status")

    if gemini_model:
        st.success("Gemini AI Ready ✅")
    else:
        st.warning("Gemini AI Disabled ⚠️")
        st.caption(
            "The application will use rule-based analysis."
        )

    st.divider()

    st.subheader("📌 How It Works")

    st.write("1. Enter your name")
    st.write("2. Upload a PDF or TXT resume")
    st.write("3. Select the required skills")
    st.write("4. Click Analyze Resume")
    st.write("5. Review your score and recommendations")

    st.divider()

    st.info(
        "This application provides educational, keyword-based resume insights and does not make official hiring decisions."
    )


st.markdown(
    '<div class="main-title">🤖 AI Resume Analyzer</div>',
    unsafe_allow_html=True
)

st.markdown(
    """
    <div class="sub-title">
        Upload your resume and receive instant insights about skills,
        contact details, resume match score, career paths,
        and improvement recommendations.
    </div>
    """,
    unsafe_allow_html=True
)


name = st.text_input(
    "👤 Enter Your Name",
    placeholder="Enter your full name"
)

if name:
    st.success(
        f"👋 Welcome, {name}!"
    )


uploaded_file = st.file_uploader(
    "📤 Upload Your Resume",
    type=["pdf", "txt"],
    help="Upload a text-based PDF or TXT resume."
)


if uploaded_file:
    resume_text = extract_resume_text(
        uploaded_file
    )

    if not resume_text.strip():
        st.error(
            "⚠️ No readable text was detected. Please upload a text-based PDF or TXT resume."
        )
        st.stop()

    st.success(
        "🎉 Resume Uploaded Successfully!"
    )

    file_col1, file_col2 = st.columns(2)

    with file_col1:
        st.metric(
            label="📄 File Name",
            value=uploaded_file.name
        )

    with file_col2:
        file_size_kb = round(
            uploaded_file.size / 1024,
            2
        )

        st.metric(
            label="📦 File Size",
            value=f"{file_size_kb} KB"
        )

    with st.expander(
        "📖 View Extracted Resume Content"
    ):
        st.text_area(
            "Resume Text",
            resume_text,
            height=300,
            disabled=True
        )

    analyze_button = st.button(
        "🚀 Analyze Resume",
        type="primary",
        use_container_width=True
    )

    if analyze_button:
        if not selected_skills:
            st.warning(
                "⚠️ Please select at least one required skill from the sidebar."
            )
            st.stop()

        with st.spinner(
            "🔍 Analyzing your resume..."
        ):
            contact_information = detect_contact_information(
                resume_text
            )

            found_skills, missing_skills = analyze_skills(
                resume_text,
                selected_skills
            )

            ats_score = calculate_match_score(
                found_skills,
                selected_skills
            )

            profile_completeness = calculate_profile_completeness(
                contact_information
            )

            rating_type, rating_message = get_resume_rating(
                ats_score
            )

            resume_summary = generate_ai_summary(
                gemini_model,
                resume_text,
                ats_score,
                found_skills,
                missing_skills
            )

            recommended_careers = recommend_career_paths(
                found_skills
            )

            recommendations = build_recommendations(
                ats_score,
                missing_skills,
                contact_information
            )

            star_rating, rating_label = get_star_rating(
                ats_score
            )

        total_skills = len(
            selected_skills
        )

        found_count = len(
            found_skills
        )

        missing_count = len(
            missing_skills
        )

        st.success(
            "✅ Resume Analysis Completed!"
        )

        st.divider()

        st.subheader(
            "📊 Resume Analysis Dashboard"
        )

        metric_col1, metric_col2, metric_col3, metric_col4 = st.columns(
            4
        )

        with metric_col1:
            st.metric(
                label="🎯 Resume Match",
                value=f"{ats_score}%"
            )

        with metric_col2:
            st.metric(
                label="✅ Skills Detected",
                value=f"{found_count}/{total_skills}"
            )

        with metric_col3:
            st.metric(
                label="❌ Missing Skills",
                value=missing_count
            )

        with metric_col4:
            st.metric(
                label="👤 Profile Complete",
                value=f"{profile_completeness}%"
            )

        st.write(
            "### 🎯 Resume Match Progress"
        )

        st.progress(
            ats_score / 100
        )

        st.write(
            "### 👤 Profile Completeness"
        )

        st.progress(
            profile_completeness / 100
        )

        if rating_type == "success":
            st.success(
                rating_message
            )

        elif rating_type == "info":
            st.info(
                rating_message
            )

        elif rating_type == "warning":
            st.warning(
                rating_message
            )

        else:
            st.error(
                rating_message
            )
        st.divider()

        st.subheader(
            "📞 Contact Information"
        )

        contact_col1, contact_col2 = st.columns(
            2
        )

        with contact_col1:
            st.write(
                "📧 **Email**"
            )

            if contact_information["email"]:
                st.success(
                    contact_information["email"]
                )
            else:
                st.error(
                    "Not Detected"
                )

            st.write(
                "📱 **Phone Number**"
            )

            if contact_information["phone"]:
                st.success(
                    contact_information["phone"]
                )
            else:
                st.error(
                    "Not Detected"
                )

        with contact_col2:
            st.write(
                "💼 **LinkedIn**"
            )

            if contact_information["linkedin"]:
                st.success(
                    contact_information["linkedin"]
                )
            else:
                st.error(
                    "Not Detected"
                )

            st.write(
                "💻 **GitHub**"
            )

            if contact_information["github"]:
                st.success(
                    contact_information["github"]
                )
            else:
                st.error(
                    "Not Detected"
                )

        st.divider()

        skills_col1, skills_col2 = st.columns(
            2
        )

        with skills_col1:
            st.subheader(
                "✅ Skills Detected"
            )

            if found_skills:
                for skill in found_skills:
                    st.success(
                        f"✅ {skill}"
                    )
            else:
                st.warning(
                    "No required skills were detected."
                )

        with skills_col2:
            st.subheader(
                "❌ Skills to Improve"
            )

            if missing_skills:
                for skill in missing_skills:
                    st.error(
                        f"❌ {skill}"
                    )
            else:
                st.success(
                    "🎉 No required skills are missing!"
                )

        st.divider()

        st.subheader(
            "💡 Smart Recommendations"
        )

        if recommendations:
            for recommendation in recommendations:
                st.write(
                    f"👉 {recommendation}"
                )
        else:
            st.success(
                "🎉 Excellent! Your resume already meets the selected requirements."
            )

        st.divider()

        st.subheader(
            "📋 Resume Summary"
        )

        if gemini_model:
            st.caption(
                "🤖 Generated using Gemini AI"
            )
        else:
            st.caption(
                "🧠 Generated using rule-based analysis"
            )

        st.info(
            resume_summary
        )

        st.divider()

        st.subheader(
            "💼 Recommended Career Paths"
        )

        if recommended_careers:
            career_columns = st.columns(
                min(
                    len(recommended_careers),
                    4
                )
            )

            for index, career in enumerate(
                recommended_careers
            ):
                with career_columns[
                    index % len(career_columns)
                ]:
                    st.success(
                        f"🚀 {career}"
                    )
        else:
            st.warning(
                "Start by learning Python, SQL, Git, and building beginner-friendly projects."
            )

        st.divider()

        st.subheader(
            "⭐ Resume Rating"
        )

        rating_col1, rating_col2 = st.columns(
            2
        )

        with rating_col1:
            st.metric(
                label="Overall Rating",
                value=rating_label
            )

        with rating_col2:
            st.markdown(
                f"## {star_rating}"
            )

        st.divider()

        st.subheader(
            "📈 Resume Statistics"
        )

        total_words = len(
            resume_text.split()
        )

        total_characters = len(
            resume_text
        )

        total_lines = len(
            [
                line
                for line in resume_text.splitlines()
                if line.strip()
            ]
        )

        statistics_col1, statistics_col2, statistics_col3 = st.columns(
            3
        )

        with statistics_col1:
            st.metric(
                label="📝 Total Words",
                value=total_words
            )

        with statistics_col2:
            st.metric(
                label="🔤 Total Characters",
                value=total_characters
            )

        with statistics_col3:
            st.metric(
                label="📄 Content Lines",
                value=total_lines
            )
        st.divider()

        st.subheader(
            "🎯 Final Resume Insights"
        )

        if total_words < 150:
            st.warning(
                "📄 Your resume may be too short. Add more project details, achievements, certifications, and relevant experience."
            )

        elif total_words > 900:
            st.warning(
                "📚 Your resume may be too long. Keep the content concise and focus on relevant information."
            )

        else:
            st.success(
                "✅ Your resume length appears suitable for a professional resume."
            )


        if profile_completeness == 100:
            st.success(
                "🎉 Your contact profile is complete."
            )

        elif profile_completeness >= 75:
            st.info(
                "👤 Your contact profile is almost complete. Add the remaining professional link."
            )

        else:
            st.warning(
                "👤 Add all important contact details to improve profile completeness."
            )


        if ats_score >= 75:
            st.success(
                "🚀 Your resume has strong alignment with the selected skill requirements."
            )

        elif ats_score >= 50:
            st.warning(
                "📈 Your resume has moderate alignment. Add the missing skills through practical projects."
            )

        else:
            st.error(
                "⚠️ Your resume has low alignment. Focus on technical skills, projects, and measurable achievements."
            )


        if not found_skills:
            st.error(
                "❌ No selected technical skills were detected in the resume."
            )

        elif len(found_skills) == len(selected_skills):
            st.success(
                "🏆 All selected technical skills were detected."
            )

        else:
            st.info(
                f"✅ {len(found_skills)} out of {len(selected_skills)} selected skills were detected."
            )


        st.divider()

        st.subheader(
            "🧩 Section Improvement Checklist"
        )

        checklist_col1, checklist_col2 = st.columns(
            2
        )

        with checklist_col1:
            if contact_information["email"]:
                st.success(
                    "✅ Professional email detected"
                )
            else:
                st.error(
                    "❌ Professional email missing"
                )

            if contact_information["phone"]:
                st.success(
                    "✅ Phone number detected"
                )
            else:
                st.error(
                    "❌ Phone number missing"
                )

            if contact_information["linkedin"]:
                st.success(
                    "✅ LinkedIn profile detected"
                )
            else:
                st.error(
                    "❌ LinkedIn profile missing"
                )

        with checklist_col2:
            if contact_information["github"]:
                st.success(
                    "✅ GitHub profile detected"
                )
            else:
                st.error(
                    "❌ GitHub profile missing"
                )

            if total_words >= 150:
                st.success(
                    "✅ Resume contains sufficient content"
                )
            else:
                st.warning(
                    "⚠️ Resume content may be too short"
                )

            if ats_score >= 70:
                st.success(
                    "✅ Technical skill alignment is strong"
                )
            else:
                st.warning(
                    "⚠️ Technical skill alignment needs improvement"
                )


        st.divider()

        st.subheader(
            "📥 Download Analysis Report"
        )

        recommendations_text = (
            "\n".join(
                f"- {item}"
                for item in recommendations
            )
            if recommendations
            else "No major recommendations."
        )

        career_paths_text = (
            ", ".join(recommended_careers)
            if recommended_careers
            else "No career recommendations available"
        )

        found_skills_report = (
            ", ".join(found_skills)
            if found_skills
            else "None"
        )

        missing_skills_report = (
            ", ".join(missing_skills)
            if missing_skills
            else "None"
        )

        report_content = f"""
AI RESUME ANALYZER REPORT
=========================

Candidate Name:
{name if name else "Not Provided"}

File Name:
{uploaded_file.name}

Resume Match Score:
{ats_score}%

Profile Completeness:
{profile_completeness}%

Overall Rating:
{rating_label}

Star Rating:
{star_rating}

Skills Detected:
{found_skills_report}

Missing Skills:
{missing_skills_report}

Contact Information
-------------------

Email:
{contact_information["email"] if contact_information["email"] else "Not Detected"}

Phone:
{contact_information["phone"] if contact_information["phone"] else "Not Detected"}

LinkedIn:
{contact_information["linkedin"] if contact_information["linkedin"] else "Not Detected"}

GitHub:
{contact_information["github"] if contact_information["github"] else "Not Detected"}

Resume Statistics
-----------------

Total Words:
{total_words}

Total Characters:
{total_characters}

Content Lines:
{total_lines}

Recommended Career Paths
------------------------

{career_paths_text}

Smart Recommendations
---------------------

{recommendations_text}

Resume Summary
--------------

{resume_summary}

Disclaimer
----------

This report is generated using educational keyword-based analysis
and optional Gemini AI assistance.

It is not an official ATS score, hiring decision,
or professional recruitment assessment.
"""


        download_file_name = (
            f"{name.strip().replace(' ', '_').lower()}_resume_report.txt"
            if name.strip()
            else "resume_analysis_report.txt"
        )


        st.download_button(
            label="📥 Download Resume Analysis Report",
            data=report_content,
            file_name=download_file_name,
            mime="text/plain",
            use_container_width=True
        )


        st.divider()

        st.caption(
            "ℹ️ This application uses keyword-based analysis with optional Gemini AI assistance. "
            "The generated score, summary, rating, and career recommendations "
            "are not official ATS or recruitment decisions."
        )
else:
 st.info(
        "📄 Please upload a text-based PDF or TXT resume to begin the analysis."
    )


st.markdown(
    """
    <div class="footer-text">
        🚀 Built by Humran Shaik using Python and Streamlit
    </div>
    """,
    unsafe_allow_html=True
)