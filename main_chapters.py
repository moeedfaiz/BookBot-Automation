from supa import sb, log, get_book_by_title, get_chapters, upsert_chapter
from notify import email, teams
from llm_gemini import write_chapter, summarize_chapter

def run(title: str):
    book = get_book_by_title(title)
    if not book or not book.get("outline"):
        print("Book not found or outline missing."); return
    status = book.get("chapter_notes_status","no")
    if status == "yes":
        log(book["id"], "chapters", "Waiting for chapter notes."); email(f"Waiting notes: {title}","chapter_notes_status = yes"); return
    outline = book["outline"]
    existing = {c["chapter_index"]: c for c in get_chapters(book["id"])}
    prev_summaries = []
    for idx, item in enumerate(outline, start=1):
        if existing.get(idx) and existing[idx].get("content"):
            if existing[idx].get("summary"): prev_summaries.append(existing[idx]["summary"]); continue
        heading = item["heading"]
        chapter_notes = (existing.get(idx) or {}).get("chapter_notes")
        text = write_chapter(book["title"], heading, prev_summaries, chapter_notes)
        summ = summarize_chapter(text)
        upsert_chapter(book["id"], idx, heading, content=text, summary=summ, status="ready")
        log(book["id"], f"chapter_{idx}", "Generated")
        prev_summaries.append(summ)
    email(f"Chapters pass complete: {title}","Generated where allowed."); teams(f"Chapters generated (pass): {title}")

if __name__ == "__main__":
    import sys
    title = sys.argv[1] if len(sys.argv)>1 else input("Book title: ")
    run(title)
