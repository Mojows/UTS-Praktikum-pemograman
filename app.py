"""Menyediakan route Flask untuk portofolio, CV, dan administrasi."""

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

# Muat konfigurasi .env dengan nilai file mengesampingkan variabel lingkungan.
load_dotenv(override=True)

from services.supabase_service import (
    create_experience,
    create_project,
    delete_experience,
    delete_project,
    get_admin_by_username,
    get_all_experiences,
    get_all_projects,
    get_experience_by_id,
    get_project_by_id,
    update_admin_password,
    update_experience,
    update_project,
)

from services.supabase_service import (
    create_education,
    create_experience,
    create_project,
    delete_education,
    delete_experience,
    delete_project,
    get_admin_by_username,
    get_all_education,
    get_all_experiences,
    get_all_projects,
    get_education_by_id,
    get_experience_by_id,
    get_project_by_id,
    update_admin_password,
    update_education,
    update_experience,
    update_project,
)

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY", "dev-secret-key-ganti-di-env")
app.config["SESSION_PERMANENT"] = False


# Batasi route pengelolaan agar hanya dapat diakses admin yang sudah login.
def login_required(view_func):
    """Melindungi route agar hanya dapat diakses oleh admin yang login."""
    @wraps(view_func)
    def wrapped_view(*args, **kwargs):
        """Periksa sesi admin sebelum meneruskan permintaan ke route."""
        if not session.get("is_admin"):
            flash("Silakan login sebagai admin terlebih dahulu.", "error")
            return redirect(url_for("login", next=request.path))
        return view_func(*args, **kwargs)

    return wrapped_view


@app.route("/")
def index():
    """Tampilkan profil, daftar proyek, pengalaman, dan pendidikan."""
    try:
        projects = get_all_projects()
        experiences = get_all_experiences()
        educations = get_all_education()
    except Exception:
        projects = []
        experiences = []
        educations = []
        flash("Gagal memuat data dari database.", "error")
    return render_template(
        "index.html",
        projects=projects,
        experiences=experiences,
        educations=educations,
    )


@app.route("/login", methods=["GET", "POST"])
def login():
    """Tampilkan formulir login dan validasi kredensial admin."""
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
            session.permanent = False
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
def logout():
    """Akhiri sesi admin dan kembali ke halaman utama."""
    session.clear()
    return redirect(url_for("index"))


@app.route("/admin/change-password", methods=["GET", "POST"])
@login_required
def change_password():
    """Validasi dan simpan password baru untuk akun admin."""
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
    """Tampilkan formulir dan simpan proyek baru."""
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
    """Tampilkan formulir dan perbarui proyek berdasarkan ID."""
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
    """Hapus proyek berdasarkan ID."""
    try:
        delete_project(project_id)
        flash("Proyek berhasil dihapus.", "success")
    except Exception:
        flash("Gagal menghapus proyek.", "error")
    return redirect(url_for("index"))

@app.route("/experiences/new", methods=["GET", "POST"])
@login_required
def create_exp():
    """Tampilkan formulir dan simpan pengalaman baru."""
    if request.method == "POST":
        data = {
            "role": request.form.get("role", "").strip(),
            "organization": request.form.get("organization", "").strip(),
            "period": request.form.get("period", "").strip(),
            "description": request.form.get("description", "").strip(),
        }
        if not data["role"]:
            flash("Peran / posisi wajib diisi.", "error")
            return render_template("experience_form.html", mode="create", form=data)
        try:
            create_experience(data)
            flash("Pengalaman berhasil ditambahkan.", "success")
            return redirect(url_for("index") + "#cv")
        except Exception:
            flash("Gagal menambahkan pengalaman.", "error")
            return render_template("experience_form.html", mode="create", form=data)

    return render_template("experience_form.html", mode="create", form={})


@app.route("/experiences/<int:exp_id>/edit", methods=["GET", "POST"])
@login_required
def edit_exp(exp_id: int):
    """Tampilkan formulir dan perbarui pengalaman berdasarkan ID."""
    try:
        exp = get_experience_by_id(exp_id)
    except Exception:
        flash("Data pengalaman tidak ditemukan.", "error")
        return redirect(url_for("index") + "#cv")

    if request.method == "POST":
        data = {
            "role": request.form.get("role", "").strip(),
            "organization": request.form.get("organization", "").strip(),
            "period": request.form.get("period", "").strip(),
            "description": request.form.get("description", "").strip(),
        }
        if not data["role"]:
            flash("Peran / posisi wajib diisi.", "error")
            return render_template("experience_form.html", mode="edit", exp=exp, form=data)
        try:
            update_experience(exp_id, data)
            flash("Pengalaman berhasil diperbarui.", "success")
            return redirect(url_for("index") + "#cv")
        except Exception:
            flash("Gagal memperbarui pengalaman.", "error")
            return render_template("experience_form.html", mode="edit", exp=exp, form=data)

    return render_template("experience_form.html", mode="edit", exp=exp, form=exp)


@app.route("/experiences/<int:exp_id>/delete", methods=["POST"])
@login_required
def delete_exp(exp_id: int):
    """Hapus pengalaman berdasarkan ID."""
    try:
        delete_experience(exp_id)
        flash("Pengalaman berhasil dihapus.", "success")
    except Exception:
        flash("Gagal menghapus pengalaman.", "error")
    return redirect(url_for("index") + "#cv")

@app.route("/education/new", methods=["GET", "POST"])
@login_required
def create_edu():
    """Tampilkan formulir dan simpan data pendidikan baru."""
    if request.method == "POST":
        data = {
            "institution": request.form.get("institution", "").strip(),
            "degree_or_major": request.form.get("degree_or_major", "").strip(),
            "period": request.form.get("period", "").strip(),
            "notes": request.form.get("notes", "").strip(),
        }
        if not data["institution"]:
            flash("Nama institusi / sekolah / kampus wajib diisi.", "error")
            return render_template("education_form.html", mode="create", form=data)
        try:
            create_education(data)
            flash("Data pendidikan berhasil ditambahkan.", "success")
            return redirect(url_for("index") + "#cv")
        except Exception:
            flash("Gagal menambahkan data pendidikan.", "error")
            return render_template("education_form.html", mode="create", form=data)

    return render_template("education_form.html", mode="create", form={})


@app.route("/education/<int:edu_id>/edit", methods=["GET", "POST"])
@login_required
def edit_edu(edu_id: int):
    """Tampilkan formulir dan perbarui pendidikan berdasarkan ID."""
    try:
        edu = get_education_by_id(edu_id)
    except Exception:
        flash("Data pendidikan tidak ditemukan.", "error")
        return redirect(url_for("index") + "#cv")

    if request.method == "POST":
        data = {
            "institution": request.form.get("institution", "").strip(),
            "degree_or_major": request.form.get("degree_or_major", "").strip(),
            "period": request.form.get("period", "").strip(),
            "notes": request.form.get("notes", "").strip(),
        }
        if not data["institution"]:
            flash("Nama institusi / sekolah / kampus wajib diisi.", "error")
            return render_template("education_form.html", mode="edit", edu=edu, form=data)
        try:
            update_education(edu_id, data)
            flash("Data pendidikan berhasil diperbarui.", "success")
            return redirect(url_for("index") + "#cv")
        except Exception:
            flash("Gagal memperbarui data pendidikan.", "error")
            return render_template("education_form.html", mode="edit", edu=edu, form=data)

    return render_template("education_form.html", mode="edit", edu=edu, form=edu)


@app.route("/education/<int:edu_id>/delete", methods=["POST"])
@login_required
def delete_edu(edu_id: int):
    """Hapus data pendidikan berdasarkan ID."""
    try:
        delete_education(edu_id)
        flash("Data pendidikan berhasil dihapus.", "success")
    except Exception:
        flash("Gagal menghapus data pendidikan.", "error")
    return redirect(url_for("index") + "#cv")

if __name__ == "__main__":
    # Jalankan server pengembangan saat berkas ini dieksekusi langsung.
    app.run(debug=True)