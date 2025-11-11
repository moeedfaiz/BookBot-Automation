import os, google.generativeai as genai
from dotenv import load_dotenv
load_dotenv()
genai.configure(api_key=os.environ["GEMINI_API_KEY"])
MODEL = "gemini-2.5-flash"

def generate_outline(title: str, notes_before: str, notes_after: str|None=None):
    prompt = f'''
You are a professional book outliner. Create a clear, hierarchical outline for a book.

Title: "{title}"
Editor notes BEFORE outline: {notes_before or "None"}
Editor notes AFTER first outline: {notes_after or "None"}

Output JSON strictly as:
{{
  "outline": [
    {{"heading": "Chapter 1 title", "points": ["p1","p2","p3"]}}
  ]
}}
'''
    resp = genai.GenerativeModel(MODEL).generate_content(prompt)
    return resp.text

def write_chapter(title: str, chapter_heading: str, prev_summaries: list[str], chapter_notes: str|None):
    context = "\n".join([f"- {s}" for s in prev_summaries]) if prev_summaries else "None"
    notes = chapter_notes or "None"
    prompt = f'''
Write the full chapter for the book "{title}".
Chapter heading: "{chapter_heading}"
Earlier chapters (summaries):
{context}
Editor chapter notes: {notes}

Requirements:
- Structured, cohesive tone.
- 1200-2000 words if possible.
- End with a 3-5 sentence summary starting with "Summary:".
Return PLAIN TEXT.
'''
    resp = genai.GenerativeModel(MODEL).generate_content(prompt)
    return resp.text

def summarize_chapter(chapter_text: str):
    prompt = f"Summarize this chapter in 5-7 bullet points.\n\n{chapter_text}"
    resp = genai.GenerativeModel(MODEL).generate_content(prompt)
    return resp.text
