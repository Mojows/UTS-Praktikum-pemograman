# Portofolio & CV — Ardhiant Radityo Atmodjo

Aplikasi web portofolio dan CV yang menampilkan profil, proyek, pengalaman, dan pendidikan. Data proyek serta CV dibaca dari Supabase, sementara admin dapat masuk untuk mengelola data melalui fitur CRUD.

## Fitur

- Halaman publik responsif untuk profil, foto, informasi kontak, keahlian, CV, dan daftar proyek.
- Data proyek, pengalaman, dan pendidikan disimpan di Supabase.
- Admin dapat menambah, melihat, mengubah, dan menghapus proyek, pengalaman, serta pendidikan.
- Login, logout, dan penggantian password admin.
- Tampilan dirender dengan Flask dan Jinja2; styling menggunakan Tailwind CSS melalui CDN.

## Teknologi

- Python dan Flask
- Jinja2
- Tailwind CSS (CDN)
- Supabase (PostgreSQL melalui Supabase Python client)
- `python-dotenv` untuk memuat konfigurasi dari `.env`

## Struktur proyek

```text
.
├── app.py
├── requirements.txt
├── services/
│   └── supabase_service.py
├── static/
│   └── images/
│       └── profile.jpg
└── templates/
    ├── base.html
    ├── index.html
    ├── login.html
    ├── change_password.html
    ├── create.html
    ├── edit.html
    ├── experience_form.html
    └── education_form.html
```

## Persiapan Supabase

Buat proyek Supabase dan siapkan tabel-tabel berikut. Nama kolom mengikuti data yang dibaca dan ditulis aplikasi:

| Tabel | Kolom yang digunakan |
| --- | --- |
| `projects` | `id`, `title`, `description`, `tech_stack`, `demo_url`, `repo_url`, `created_at` |
| `experiences` | `id`, `role`, `organization`, `period`, `description`, `created_at` |
| `education` | `id`, `institution`, `degree_or_major`, `period`, `notes`, `created_at` |
| `admin_users` | `username`, `password`; `updated_at` diperbarui saat password diganti |

Kolom `id` sebaiknya menjadi primary key yang dibuat otomatis. Kolom `created_at` harus tersedia pada tiga tabel konten karena daftar diurutkan berdasarkan kolom tersebut. Buat satu baris admin pada `admin_users` untuk akun yang akan digunakan masuk. Pastikan API key yang dipakai aplikasi memiliki izin yang cukup untuk membaca dan mengelola tabel-tabel tersebut.

## Menjalankan secara lokal

Pastikan Python dan `pip` sudah terpasang, lalu jalankan perintah berikut dari folder proyek di PowerShell:

1. Buat dan aktifkan virtual environment:

   ```powershell
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

   Jika PowerShell menolak aktivasi karena kebijakan eksekusi, aktifkan sesuai kebijakan lokal Anda atau jalankan interpreter virtual environment langsung sebagai `.\.venv\Scripts\python.exe`.

2. Pasang dependensi:

   ```powershell
   python -m pip install -r requirements.txt
   ```

3. Buat file `.env` di folder yang sama dengan `app.py`:

   ```dotenv
   SUPABASE_URL=https://YOUR_PROJECT_ID.supabase.co
   SUPABASE_KEY=YOUR_SUPABASE_API_KEY
   FLASK_SECRET_KEY=ganti-dengan-string-acak-yang-kuat
   ```

   Isi `SUPABASE_URL` dan `SUPABASE_KEY` dari pengaturan proyek Supabase. Gunakan key yang sesuai untuk aplikasi server dan jangan pernah memasukkan kredensial asli ke Git. `FLASK_SECRET_KEY` digunakan untuk menandatangani session Flask; tentukan nilai acak yang kuat dan rahasiakan.

4. Jalankan aplikasi:

   ```powershell
   python app.py
   ```

5. Buka [http://127.0.0.1:5000](http://127.0.0.1:5000). Masuk melalui tautan **Login Admin** menggunakan kredensial yang sudah dibuat pada tabel `admin_users`.

Tailwind CSS dan font halaman dimuat dari CDN, sehingga browser memerlukan koneksi internet untuk mengambil aset tersebut.

## Penggunaan admin

Setelah login, kontrol pengelolaan akan muncul pada halaman utama:

- **Proyek:** judul, deskripsi, tech stack, URL demo, dan URL repository.
- **Pengalaman:** peran/posisi, organisasi, periode, dan deskripsi.
- **Pendidikan:** institusi, jurusan/program/jenjang, periode, dan catatan.

Admin juga dapat mengganti password melalui menu **Ganti Password**. Password baru minimal enam karakter.

## Catatan keamanan

- File `.env` berisi kredensial dan harus tetap lokal; jangan commit atau membagikannya.
- Untuk deployment, jangan gunakan server development Flask (`debug=True`) seperti yang dijalankan oleh `python app.py`. Gunakan server WSGI yang sesuai dan konfigurasi secret yang kuat.
- Implementasi login saat ini membandingkan dan menyimpan password admin sebagai teks biasa di tabel `admin_users`. Ini tidak aman untuk penggunaan produksi. Sebelum deployment, ubah penyimpanan dan verifikasi password menjadi hash yang kuat, dan batasi akses Supabase sesuai kebutuhan.
- Pastikan tabel dan kebijakan akses Supabase tidak membuka operasi tulis atau data admin kepada pengguna publik.