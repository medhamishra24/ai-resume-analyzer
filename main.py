from fastapi import FastAPI, UploadFile, File, Form
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import pdfplumber
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas

import os
from dotenv import load_dotenv
import google.generativeai as genai

latest_analysis = " "

# Load .env
load_dotenv()

# Configure Gemini
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

model = genai.GenerativeModel("gemini-2.5-flash")

# FastAPI App
app = FastAPI()

# Static Folder
app.mount("/static", StaticFiles(directory="static"), name="static")


# Home Page
@app.get("/", response_class=FileResponse)
def serve_homepage():
    return FileResponse("static/index.html")


# Resume Upload API
@app.post("/upload-resume")
async def upload_resume(
    file: UploadFile = File(...),
    job_description: str = Form("")
):

    try:
        
        global latest_analysis

        # Extract Resume Text
        with pdfplumber.open(file.file) as pdf:

            text = ""

            for page in pdf.pages:

                extracted = page.extract_text()

                if extracted:
                    text += extracted + "\n"

        prompt = f"""
You are a professional ATS Resume Analyzer.

Compare the following Resume with the Job Description.

======================
JOB DESCRIPTION
======================

{job_description}

======================
RESUME
======================

{text}

Analyze the resume and return the result in exactly this format:

# ATS Score
Score: XX/100

# Skills Matched
- Skill 1
- Skill 2
- Skill 3

# Missing Skills
- Skill 1
- Skill 2

# Strengths
- Point 1
- Point 2

# Weaknesses
- Point 1
- Point 2

# Suggestions
- Point 1
- Point 2

# Interview Questions
- Question 1
- Question 2
- Question 3
"""

# Generate Response
        response = model.generate_content(prompt)

        latest_analysis = response.text

        return {
            "filename": file.filename,
            "analysis": response.text
        }

    except Exception as e:

        return {
            "error": str(e)
        }





@app.get("/download-report")
async def download_report():
    pdf_file = "Resume_Report.pdf"

    c = canvas.Canvas(pdf_file, pagesize=letter)

    # Header text (no background bar)
    c.setFillColorRGB(0, 0, 0)  # black
    c.setFont("Helvetica-Bold", 20)
    c.drawString(50, 763, "AI Resume Analyzer Report")

    # Extract ATS Score number
    import re
    score_match = re.search(r"Score:\s*(\d+)", latest_analysis)
    score = score_match.group(1) if score_match else "N/A"

    # Draw circle for ATS Score
    c.setStrokeColorRGB(0.15, 0.15, 0.15)
    c.setLineWidth(4)
    c.circle(500, 720, 40, stroke=1, fill=0)

    c.setFont("Helvetica-Bold", 18)
    c.setFillColorRGB(0, 0, 0)
    c.drawCentredString(500, 715, f"{score}%")

    c.setFont("Helvetica", 12)

    y = 700
    current_section = ""

    for line in latest_analysis.split("\n"):
        if y < 50:
           c.showPage()
           c.setFont("Helvetica", 12)
           y = 750

        stripped = line.strip()

        if stripped.startswith("#"):
            # Heading style
            heading_text = stripped.replace("#", "").strip()
            c.setFont("Helvetica-Bold", 14)
            c.setFillColorRGB(0.1, 0.1, 0.1)
            y -= 6  # extra space before heading
            c.drawString(50, y, heading_text)
            c.setFont("Helvetica", 12)

            # Track current section
            current_section = heading_text.lower()

        elif stripped.startswith("-"):
            # Bullet point - color based on section
            if "missing" in current_section or "weakness" in current_section:
                c.setFillColorRGB(0.7, 0.1, 0.1)  # red
            elif "matched" in current_section or "strength" in current_section:
                c.setFillColorRGB(0.1, 0.5, 0.1)  # green
            else:
                c.setFillColorRGB(0, 0, 0)  # black

            c.drawString(50, y, stripped[:100])
            c.setFillColorRGB(0, 0, 0)  # reset to black
        else:
            c.drawString(50, y, line[:100])

        y -= 18

    c.save()

    return FileResponse(
        pdf_file,
        media_type="application/pdf",
        filename="Resume_Report.pdf"
    )