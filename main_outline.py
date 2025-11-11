import json
from supa import create_book_if_missing, set_book_outline, log
from sheets import get_sheet_rows
from llm_gemini import generate_outline
from notify import email, teams

def run():
    rows = get_sheet_rows()
    for r in rows:
        title = (r.get("title") or "").strip()
        notes_before = (r.get("notes_on_outline_before") or "").strip()
        status_outline_notes = (r.get("status_outline_notes") or "no").strip()
        if not title or not notes_before:
            continue
        book = create_book_if_missing(title, notes_before)
        if book.get("outline"):
            continue
        raw = generate_outline(title, notes_before, None)
        try:
            outline = json.loads(raw)["outline"]
        except Exception:
            outline = [{"heading":"Chapter 1","points":["Intro"]}]
        set_book_outline(book["id"], outline)
        log(book["id"], "outline", "Outline generated")
        email(f"Outline ready: {title}", "Check Supabase 'books' table.")
        teams(f"Outline ready for review: {title}")
        if status_outline_notes == "yes":
            log(book["id"], "outline", "Waiting for editor notes.")
        elif status_outline_notes == "no_notes_needed":
            log(book["id"], "outline", "Proceed to chapters.")
        else:
            log(book["id"], "outline", "Paused for outline status.")

if __name__ == "__main__":
    run()
