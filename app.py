import os
from flask import Flask, render_template, request, jsonify
from PyPDF2 import PdfReader
import google.generativeai as genai
from dotenv import load_dotenv

# ---------- SETUP ----------
load_dotenv()  # reads .env file and loads GEMINI_API_KEY into environment

genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
model = genai.GenerativeModel("gemini-2.0-flash")  # fast + cheap, good enough for this

app = Flask(__name__)
UPLOAD_FOLDER = "static/uploads"
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER


# ---------- ROUTE 1: Show the upload page ----------
@app.route("/")
def index():
    return render_template("index.html")


# ---------- ROUTE 2: Show the results page (data comes from localStorage, not Flask) ----------
@app.route("/results")
def results():
    return render_template("results.html")


# ---------- ROUTE 3: Handle the PDF upload + processing ----------
@app.route("/upload", methods=["POST"])
def upload():
    # Step 1: Get the uploaded file from the form
    file = request.files.get("pdf_file")

    if file is None or file.filename == "":
        return jsonify({"error": "No file uploaded"}), 400

    # Step 2: Save it temporarily so PyPDF2 can read it
    filepath = os.path.join(app.config["UPLOAD_FOLDER"], file.filename)
    file.save(filepath)

    # Step 3: Extract raw text from the PDF
    raw_text = extract_text_from_pdf(filepath)

    if not raw_text.strip():
        return jsonify({"error": "Could not read text from this PDF. It may be a scanned image."}), 400

    # Step 4: Send text to Gemini, ask for bilingual summary
    summary_data = get_bilingual_summary(raw_text)

    # Step 5: Clean up the uploaded file (don't hoard PDFs on disk)
    os.remove(filepath)

    # Step 6: Send the result back to the browser as JSON
    return jsonify(summary_data)


# ---------- HELPER: Extract text from PDF ----------
def extract_text_from_pdf(filepath):
    reader = PdfReader(filepath)
    text = ""
    for page in reader.pages:
        page_text = page.extract_text()
        if page_text:
            text += page_text + "\n"
    return text


# ---------- HELPER: Ask Gemini for bilingual summary ----------
def get_bilingual_summary(raw_text):
    # Gemini has a context limit, so trim very long lectures
    trimmed_text = raw_text[:15000]

    prompt = f"""
You are helping an MCA student understand a lecture from messy PDF text
(text may have OCR errors, broken formatting, or jumbled lines — do your best
to understand the intended meaning).

Lecture text:
{trimmed_text}

Give me:
1. A clear summary in English (simple language, bullet points, 150-200 words)
2. The same summary translated into Hindi (Devanagari script, same meaning)

Respond ONLY in this exact format, no extra text:

ENGLISH:
<english summary here>

HINDI:
<hindi summary here>
"""

    response = model.generate_content(prompt)
    output = response.text

    # Split Gemini's response into English and Hindi parts
    english_part = ""
    hindi_part = ""

    if "ENGLISH:" in output and "HINDI:" in output:
        english_part = output.split("ENGLISH:")[1].split("HINDI:")[0].strip()
        hindi_part = output.split("HINDI:")[1].strip()
    else:
        # fallback if Gemini doesn't follow format perfectly
        english_part = output
        hindi_part = "Translation formatting failed — showing raw output only."

    return {
        "english": english_part,
        "hindi": hindi_part
    }


# ---------- RUN ----------
if __name__ == "__main__":
    app.run(debug=True)
