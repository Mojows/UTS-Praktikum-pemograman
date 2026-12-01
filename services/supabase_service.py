"""Menyediakan operasi baca dan tulis Supabase untuk data portofolio."""

import os
from dotenv import load_dotenv
from supabase import Client, create_client

# Muat kredensial sebelum membuat klien Supabase.
load_dotenv(override=True)

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

if not SUPABASE_URL or not SUPABASE_KEY:
    raise ValueError("SUPABASE_URL dan SUPABASE_KEY belum diatur di file .env")

supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)
TABLE_NAME = "projects"


# Operasi CRUD untuk tabel proyek.
def get_all_projects():
    """Ambil seluruh proyek, diurutkan dari data terbaru."""
    response = (
        supabase.table(TABLE_NAME)
        .select("*")
        .order("created_at", desc=True)
        .execute()
    )
    return response.data or []


def get_project_by_id(project_id: int):
    """Ambil satu proyek berdasarkan ID untuk keperluan edit."""
    response = (
        supabase.table(TABLE_NAME)
        .select("*")
        .eq("id", project_id)
        .single()
        .execute()
    )
    return response.data


def create_project(data: dict):
    """Tambahkan proyek baru menggunakan data yang diberikan."""
    response = supabase.table(TABLE_NAME).insert(data).execute()
    return response.data


def update_project(project_id: int, data: dict):
    """Perbarui data proyek yang memiliki ID tertentu."""
    response = (
        supabase.table(TABLE_NAME)
        .update(data)
        .eq("id", project_id)
        .execute()
    )
    return response.data


def delete_project(project_id: int):
    """Hapus proyek yang memiliki ID tertentu."""
    response = (
        supabase.table(TABLE_NAME)
        .delete()
        .eq("id", project_id)
        .execute()
    )
    return response.data


# Operasi akun admin.
def get_admin_by_username(username: str):
    """Cari dan kembalikan data admin berdasarkan username."""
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


def update_admin_password(username: str, new_password: str):
    """Simpan password baru dan waktu pembaruan untuk akun admin."""
    response = (
        supabase.table("admin_users")
        .update({"password": new_password, "updated_at": "now()"})
        .eq("username", username)
        .execute()
    )
    return response.data

EXPERIENCES_TABLE = "experiences"


# Operasi CRUD untuk tabel pengalaman.
def get_all_experiences():
    """Ambil seluruh pengalaman, diurutkan dari data terbaru."""
    response = (
        supabase.table(EXPERIENCES_TABLE)
        .select("*")
        .order("created_at", desc=True)
        .execute()
    )
    return response.data or []


def get_experience_by_id(exp_id: int):
    """Ambil satu data pengalaman berdasarkan ID."""
    response = (
        supabase.table(EXPERIENCES_TABLE)
        .select("*")
        .eq("id", exp_id)
        .single()
        .execute()
    )
    return response.data


def create_experience(data: dict):
    """Tambahkan data pengalaman baru."""
    response = supabase.table(EXPERIENCES_TABLE).insert(data).execute()
    return response.data


def update_experience(exp_id: int, data: dict):
    """Perbarui data pengalaman yang memiliki ID tertentu."""
    response = (
        supabase.table(EXPERIENCES_TABLE)
        .update(data)
        .eq("id", exp_id)
        .execute()
    )
    return response.data


def delete_experience(exp_id: int):
    """Hapus data pengalaman yang memiliki ID tertentu."""
    response = (
        supabase.table(EXPERIENCES_TABLE)
        .delete()
        .eq("id", exp_id)
        .execute()
    )
    return response.data

EDUCATION_TABLE = "education"


# Operasi CRUD untuk tabel pendidikan.
def get_all_education():
    """Ambil seluruh data pendidikan, diurutkan dari data terbaru."""
    response = (
        supabase.table(EDUCATION_TABLE)
        .select("*")
        .order("created_at", desc=True)
        .execute()
    )
    return response.data or []


def get_education_by_id(edu_id: int):
    """Ambil satu data pendidikan berdasarkan ID."""
    response = (
        supabase.table(EDUCATION_TABLE)
        .select("*")
        .eq("id", edu_id)
        .single()
        .execute()
    )
    return response.data


def create_education(data: dict):
    """Tambahkan data pendidikan baru."""
    response = supabase.table(EDUCATION_TABLE).insert(data).execute()
    return response.data


def update_education(edu_id: int, data: dict):
    """Perbarui data pendidikan yang memiliki ID tertentu."""
    response = (
        supabase.table(EDUCATION_TABLE)
        .update(data)
        .eq("id", edu_id)
        .execute()
    )
    return response.data


def delete_education(edu_id: int):
    """Hapus data pendidikan yang memiliki ID tertentu."""
    response = (
        supabase.table(EDUCATION_TABLE)
        .delete()
        .eq("id", edu_id)
        .execute()
    )
    return response.data