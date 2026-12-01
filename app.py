from functools import wraps
import os
from dotenv import load_dotenv
from flask import (
    Flask,
    flash,
    redirect,
    render_template,
    request,
    session,
    url_for,
)

from services.supabase_service import (
    create_project,
    delete_project,
    get_admin_by_username,
    get_all_projects,
    get_project_by_id,
    update_admin_password,
    update_project,
)

load_dotenv(override=True)

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY", "dev-secret-key-ganti-di-env")


def login_required(view_func):
    @wraps(view_func)
    def wrapped_view(*args, **kwargs):
        if not session.get("is_admin"):
            flash("Silakan login sebagai admin terlebih dahulu.", "error")
            return redirect(url_for("login", next=request.path))
        return view_func(*args, **kwargs)

    return wrapped_view


@app.route("/")
def index():
    try:
        projects = get_all_projects()
    except Exception:
        projects = []
        flash("Gagal memuat data proyek dari database.", "error")
    return render_template("index.html", projects=projects)


@app.route("/login", methods=["GET", "POST"])
def login():
    if session.get("is_admin"):
        return redirect(url_for("index"))

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        try:
            admin = get_admin_by_username(username)
        except Exception as e:
            print("DB ERROR:", repr(e))
            flash("Gagal terhubung ke database admin.", "error")
            return render_template("login.html")

        print("INPUT:", repr(username), repr(password))
        print("ADMIN ROW:", admin)

        stored_password = admin.get("password", "") if admin else ""
        if admin and stored_password and password == stored_password:
            session.clear()
            session["is_admin"] = True
            session["admin_user"] = admin.get("username", username)
            flash("Berhasil login sebagai admin.", "success")
            next_url = request.args.get("next")
            if not next_url or not next_url.startswith("/"):
                next_url = url_for("index")
            return redirect(next_url)

        flash("Username atau password salah.", "error")

    return render_template("login.html")


@app.route("/logout", methods=["POST"])
@login_required
def logout():
    session.clear()
    flash("Anda telah logout.", "success")
    return redirect(url_for("index"))


@app.route("/admin/change-password", methods=["GET", "POST"])
@login_required
def change_password():
    if request.method == "POST":
        current_password = request.form.get("current_password", "")
        new_password = request.form.get("new_password", "")
        confirm_password = request.form.get("confirm_password", "")

        if len(new_password) < 6:
            flash("Password baru minimal 6 karakter.", "error")
            return render_template("change_password.html")

        if new_password != confirm_password:
            flash("Konfirmasi password baru tidak cocok.", "error")
            return render_template("change_password.html")

        username = session.get("admin_user", "")
        try:
            admin = get_admin_by_username(username)
        except Exception:
            flash("Gagal terhubung ke database admin.", "error")
            return render_template("change_password.html")

        stored_password = admin.get("password", "") if admin else ""
        if not admin or not stored_password or current_password != stored_password:
            flash("Password saat ini salah.", "error")
            return render_template("change_password.html")

        try:
            update_admin_password(username, new_password)
            flash("Password admin berhasil diperbarui.", "success")
            return redirect(url_for("index"))
        except Exception:
            flash("Gagal menyimpan password baru ke database.", "error")

    return render_template("change_password.html")


@app.route("/projects/new", methods=["GET", "POST"])
@login_required
def create():
    if request.method == "POST":
        data = {
            "title": request.form.get("title", "").strip(),
            "description": request.form.get("description", "").strip(),
            "tech_stack": request.form.get("tech_stack", "").strip(),
            "demo_url": request.form.get("demo_url", "").strip(),
            "repo_url": request.form.get("repo_url", "").strip(),
        }
        if not data["title"]:
            flash("Judul proyek wajib diisi.", "error")
            return render_template("create.html", form=data)
        try:
            create_project(data)
            flash("Proyek berhasil ditambahkan.", "success")
            return redirect(url_for("index"))
        except Exception:
            flash("Gagal menambahkan proyek.", "error")
            return render_template("create.html", form=data)

    return render_template("create.html", form={})


@app.route("/projects/<int:project_id>/edit", methods=["GET", "POST"])
@login_required
def edit(project_id: int):
    try:
        project = get_project_by_id(project_id)
    except Exception:
        flash("Proyek tidak ditemukan.", "error")
        return redirect(url_for("index"))

    if request.method == "POST":
        data = {
            "title": request.form.get("title", "").strip(),
            "description": request.form.get("description", "").strip(),
            "tech_stack": request.form.get("tech_stack", "").strip(),
            "demo_url": request.form.get("demo_url", "").strip(),
            "repo_url": request.form.get("repo_url", "").strip(),
        }
        if not data["title"]:
            flash("Judul proyek wajib diisi.", "error")
            return render_template("edit.html", project=project, form=data)
        try:
            update_project(project_id, data)
            flash("Proyek berhasil diperbarui.", "success")
            return redirect(url_for("index"))
        except Exception:
            flash("Gagal memperbarui proyek.", "error")
            return render_template("edit.html", project=project, form=data)

    return render_template("edit.html", project=project, form=project)


@app.route("/projects/<int:project_id>/delete", methods=["POST"])
@login_required
def delete(project_id: int):
    try:
        delete_project(project_id)
        flash("Proyek berhasil dihapus.", "success")
    except Exception:
        flash("Gagal menghapus proyek.", "error")
    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(debug=True)