import os
from docx import Document
from supa import get_book_by_title, get_chapters, log
from notify import email, teams

def compile_book(title: str, to_txt: bool=False):
    book = get_book_by_title(title)
    if not book: print("No such book."); return
    status = book.get("final_review_notes_status","no")
    notes_after = book.get("notes_on_outline_after","")
    if status not in ("no_notes_needed",) and not notes_after:
        log(book["id"], "compile", f"Paused: final_review_notes_status={status} and no final notes."); print("Compilation paused."); return
    chapters = get_chapters(book["id"]); chapters.sort(key=lambda c: c["chapter_index"])
    doc = Document(); doc.add_heading(book["title"], level=0)
    for ch in chapters:
        if not ch.get("content"): continue
        doc.add_heading(f'Chapter {ch["chapter_index"]}: {ch["outline_heading"]}', level=1)
        for para in ch["content"].split("\n"):
            if para.strip(): doc.add_paragraph(para.strip())
    os.makedirs("outputs", exist_ok=True)
    docx_path = f'outputs/{title.replace(" ","_")}.docx'; doc.save(docx_path)
    if to_txt:
        with open(f'outputs/{title.replace(" ","_")}.txt',"w",encoding="utf-8") as f:
            for ch in chapters:
                if not ch.get("content"): continue
                f.write(f'\\n\\nChapter {ch["chapter_index"]}: {ch["outline_heading"]}\\n'); f.write(ch["content"])
    log(book["id"], "compile", f"Exported {docx_path}")
    email(f"Final draft compiled: {title}", f"Saved to {docx_path}"); teams(f"Final draft compiled for {title}: {docx_path}")
    print(f"Wrote {docx_path}")

if __name__ == "__main__":
    import sys
    title = sys.argv[1] if len(sys.argv)>1 else input("Book title: ")
    compile_book(title, to_txt=True)
