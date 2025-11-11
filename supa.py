import os, datetime
from supabase import create_client
from dotenv import load_dotenv
load_dotenv()

sb = create_client(os.environ["SUPABASE_URL"], os.environ["SUPABASE_KEY"])

def upsert_book(book):
    book["updated_at"] = datetime.datetime.utcnow().isoformat()+"Z"
    return sb.table("books").upsert(book, on_conflict="id").execute()

def get_book_by_title(title: str):
    res = sb.table("books").select("*").eq("title", title).execute()
    return res.data[0] if res.data else None

def create_book_if_missing(title: str, notes_before: str):
    b = get_book_by_title(title)
    if b: return b
    ins = sb.table("books").insert({"title": title, "notes_on_outline_before": notes_before}).execute()
    return ins.data[0]

def set_book_outline(book_id, outline, notes_after=None, status_outline_notes=None):
    update = {"outline": outline}
    if notes_after is not None: update["notes_on_outline_after"] = notes_after
    if status_outline_notes is not None: update["status_outline_notes"] = status_outline_notes
    return sb.table("books").update(update).eq("id", book_id).execute()

def get_chapters(book_id):
    return sb.table("chapters").select("*").eq("book_id", book_id).order("chapter_index").execute().data

def upsert_chapter(book_id, idx, heading, content=None, summary=None, status=None):
    payload = {"book_id": book_id, "chapter_index": idx, "outline_heading": heading}
    if content is not None: payload["content"]=content
    if summary is not None: payload["summary"]=summary
    if status  is not None: payload["status"]=status
    return sb.table("chapters").upsert(payload, on_conflict="book_id,chapter_index").execute()

def log(book_id, stage, message):
    sb.table("flow_logs").insert({"book_id": book_id, "stage": stage, "message": message}).execute()
