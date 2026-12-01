import os
from dotenv import load_dotenv
from supabase import Client, create_client

# Muat kredensial dari file .env
load_dotenv(override=True)

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

if not SUPABASE_URL or not SUPABASE_KEY:
    raise ValueError("SUPABASE_URL dan SUPABASE_KEY belum diatur di file .env")

supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)
TABLE_NAME = "projects"


# READ: Ambil semua data proyek (urut dari yang terbaru)
def get_all_projects():
    response = (
        supabase.table(TABLE_NAME)
        .select("*")
        .order("created_at", desc=True)
        .execute()
    )
    return response.data or []


# READ (Single): Ambil satu proyek berdasarkan ID (untuk form edit)
def get_project_by_id(project_id: int):
    response = (
        supabase.table(TABLE_NAME)
        .select("*")
        .eq("id", project_id)
        .single()
        .execute()
    )
    return response.data


# CREATE: Tambah proyek baru
def create_project(data: dict):
    response = supabase.table(TABLE_NAME).insert(data).execute()
    return response.data


# UPDATE: Perbarui data proyek berdasarkan ID
def update_project(project_id: int, data: dict):
    response = (
        supabase.table(TABLE_NAME)
        .update(data)
        .eq("id", project_id)
        .execute()
    )
    return response.data


# DELETE: Hapus proyek berdasarkan ID
def delete_project(project_id: int):
    response = (
        supabase.table(TABLE_NAME)
        .delete()
        .eq("id", project_id)
        .execute()
    )
    return response.data


# AUTH: Ambil data admin berdasarkan username
def get_admin_by_username(username: str):
    if not username:
        return None
    response = (
        supabase.table("admin_users")
        .select("*")
        .eq("username", username)
        .limit(1)
        .execute()
    )
    rows = response.data or []
    return rows[0] if rows else None


# AUTH: Update password plain-text admin di Supabase
def update_admin_password(username: str, new_password: str):
    response = (
        supabase.table("admin_users")
        .update({"password": new_password, "updated_at": "now()"})
        .eq("username", username)
        .execute()
    )
    return response.data