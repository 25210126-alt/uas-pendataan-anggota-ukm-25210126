import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox

# koneksi ke database sqlite
conn = sqlite3.connect("data_ukm.db")
c = conn.cursor()

# bikin tabel kalau belum ada
c.execute("""
    CREATE TABLE IF NOT EXISTS anggota (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nim TEXT,
        nama TEXT,
        jurusan TEXT,
        divisi TEXT,
        angkatan INTEGER
    )
""")
conn.commit()

# setup jendela utama desktop
root = tk.Tk()
root.title("Sistem Pendataan Anggota UKM - Tugas UAS")
root.geometry("980x610")
root.configure(bg="#eef2f7")

selected_id = None

# --- HEADER DENGAN ILUSTRASI LOGO CANVAS ---
header = tk.Frame(root, bg="#16325c", height=85)
header.pack(fill="x")
header.pack_propagate(False)

# gambar logo ilustrasi sederhana pakai Canvas (topi toga & emblem)
logo_canvas = tk.Canvas(header, width=65, height=65, bg="#16325c", highlightthickness=0)
logo_canvas.pack(side="left", padx=(20, 10), pady=10)
logo_canvas.create_oval(5, 5, 60, 60, fill="#2b589c", outline="#6fa3ef", width=2)
logo_canvas.create_polygon(32, 16, 52, 26, 32, 36, 12, 26, fill="#ffd166", outline="white")
logo_canvas.create_rectangle(22, 34, 42, 44, fill="#ffffff", outline="")
logo_canvas.create_line(50, 27, 50, 42, fill="#ffd166", width=2)

title_box = tk.Frame(header, bg="#16325c")
title_box.pack(side="left", pady=14)

tk.Label(
    title_box, text="SISTEM PENDATAAN ANGGOTA UKM",
    font=("Segoe UI", 16, "bold"), bg="#16325c", fg="white"
).pack(anchor="w")

tk.Label(
    title_box, text="Aplikasi Desktop Manajemen Keanggotaan & Database SQLite",
    font=("Segoe UI", 10), bg="#16325c", fg="#b8d0f5"
).pack(anchor="w")

# kartu ringkasan jumlah anggota di pojok kanan header
stat_box = tk.Frame(header, bg="#21467d", padx=15, pady=8)
stat_box.pack(side="right", padx=20, pady=12)

lbl_total = tk.Label(
    stat_box, text="Total Anggota: 0",
    font=("Segoe UI", 11, "bold"), bg="#21467d", fg="#ffd166"
)
lbl_total.pack()

# --- FRAME UTAMA ---
main_frame = tk.Frame(root, bg="#eef2f7")
main_frame.pack(fill="both", expand=True, padx=18, pady=15)

# PANEL KIRI: FORM INPUT + ILUSTRASI AVATAR PROFIL
form_frame = tk.LabelFrame(
    main_frame, text=" 📋 Form Data Anggota ", font=("Segoe UI", 10, "bold"),
    bg="white", fg="#16325c", padx=16, pady=12, bd=1, relief="solid"
)
form_frame.pack(side="left", fill="y", padx=(0, 15))

# ilustrasi avatar anggota di bagian atas form
avatar_canvas = tk.Canvas(form_frame, width=70, height=70, bg="white", highlightthickness=0)
avatar_canvas.pack(pady=(2, 8))
avatar_canvas.create_oval(5, 5, 65, 65, fill="#dce8fa", outline="#2b589c", width=2)
avatar_canvas.create_oval(24, 16, 46, 38, fill="#16325c", outline="") # kepala
avatar_canvas.create_arc(14, 38, 56, 68, start=0, extent=180, fill="#16325c", outline="") # bahu

tk.Label(form_frame, text="NIM:", bg="white", font=("Segoe UI", 9, "bold"), fg="#333").pack(anchor="w")
entry_nim = tk.Entry(form_frame, width=30, font=("Segoe UI", 10), bg="#f8fafc", relief="solid", bd=1)
entry_nim.pack(pady=(2, 8), ipady=3)

tk.Label(form_frame, text="Nama Lengkap:", bg="white", font=("Segoe UI", 9, "bold"), fg="#333").pack(anchor="w")
entry_nama = tk.Entry(form_frame, width=30, font=("Segoe UI", 10), bg="#f8fafc", relief="solid", bd=1)
entry_nama.pack(pady=(2, 8), ipady=3)

tk.Label(form_frame, text="Jurusan:", bg="white", font=("Segoe UI", 9, "bold"), fg="#333").pack(anchor="w")
combo_jurusan = ttk.Combobox(
    form_frame, width=28, font=("Segoe UI", 10), state="readonly",
    values=["Teknik Informatika", "Sistem Informasi", "Manajemen", "Akuntansi", "Ilmu Komunikasi"]
)
combo_jurusan.current(0)
combo_jurusan.pack(pady=(2, 8), ipady=2)

tk.Label(form_frame, text="Divisi UKM:", bg="white", font=("Segoe UI", 9, "bold"), fg="#333").pack(anchor="w")
combo_divisi = ttk.Combobox(
    form_frame, width=28, font=("Segoe UI", 10), state="readonly",
    values=["Humas", "Acara", "Media & Kreatif", "Perlengkapan", "Olahraga"]
)
combo_divisi.current(0)
combo_divisi.pack(pady=(2, 8), ipady=2)

tk.Label(form_frame, text="Tahun Angkatan:", bg="white", font=("Segoe UI", 9, "bold"), fg="#333").pack(anchor="w")
entry_angkatan = tk.Entry(form_frame, width=30, font=("Segoe UI", 10), bg="#f8fafc", relief="solid", bd=1)
entry_angkatan.insert(0, "2024")
entry_angkatan.pack(pady=(2, 12), ipady=3)

# --- FUNGSI-FUNGSI CRUD ---
def bersihkan_form():
    global selected_id
    selected_id = None
    entry_nim.delete(0, tk.END)
    entry_nama.delete(0, tk.END)
    combo_jurusan.current(0)
    combo_divisi.current(0)
    entry_angkatan.delete(0, tk.END)
    entry_angkatan.insert(0, "2024")

def tampilkan_data(kata_kunci=""):
    for item in tabel.get_children():
        tabel.delete(item)
        
    if kata_kunci != "":
        c.execute(
            "SELECT * FROM anggota WHERE nama LIKE ? OR nim LIKE ? OR divisi LIKE ? ORDER BY id DESC",
            (f"%{kata_kunci}%", f"%{kata_kunci}%", f"%{kata_kunci}%")
        )
    else:
        c.execute("SELECT * FROM anggota ORDER BY id DESC")
        
    rows = c.fetchall()
    for row in rows:
        tabel.insert("", tk.END, values=row)
        
    # update angka total anggota di header
    c.execute("SELECT COUNT(*) FROM anggota")
    jumlah = c.fetchone()[0]
    lbl_total.config(text=f"Total Anggota: {jumlah} Orang")

def tambah_data():
    nim = entry_nim.get().strip()
    nama = entry_nama.get().strip()
    jurusan = combo_jurusan.get()
    divisi = combo_divisi.get()
    angkatan = entry_angkatan.get().strip()
    
    if nim == "" or nama == "" or angkatan == "":
        messagebox.showwarning("Peringatan", "NIM, Nama, dan Angkatan wajib diisi!")
        return
        
    c.execute(
        "INSERT INTO anggota (nim, nama, jurusan, divisi, angkatan) VALUES (?, ?, ?, ?, ?)",
        (nim, nama, jurusan, divisi, angkatan)
    )
    conn.commit()
    messagebox.showinfo("Sukses", "Data anggota berhasil ditambahkan!")
    bersihkan_form()
    tampilkan_data()

def pilih_baris(event):
    global selected_id
    fokus = tabel.focus()
    if not fokus:
        return
    data = tabel.item(fokus)["values"]
    if data:
        selected_id = data[0]
        entry_nim.delete(0, tk.END)
        entry_nim.insert(0, str(data[1]))
        entry_nama.delete(0, tk.END)
        entry_nama.insert(0, str(data[2]))
        combo_jurusan.set(str(data[3]))
        combo_divisi.set(str(data[4]))
        entry_angkatan.delete(0, tk.END)
        entry_angkatan.insert(0, str(data[5]))

def edit_data():
    if selected_id is None:
        messagebox.showwarning("Peringatan", "Klik dulu data di tabel yang ingin diubah!")
        return
        
    nim = entry_nim.get().strip()
    nama = entry_nama.get().strip()
    jurusan = combo_jurusan.get()
    divisi = combo_divisi.get()
    angkatan = entry_angkatan.get().strip()
    
    c.execute("""
        UPDATE anggota 
        SET nim=?, nama=?, jurusan=?, divisi=?, angkatan=? 
        WHERE id=?
    """, (nim, nama, jurusan, divisi, angkatan, selected_id))
    conn.commit()
    messagebox.showinfo("Sukses", "Data berhasil diperbarui!")
    bersihkan_form()
    tampilkan_data()

def hapus_data():
    if selected_id is None:
        messagebox.showwarning("Peringatan", "Klik dulu data di tabel yang ingin dihapus!")
        return
        
    konfirmasi = messagebox.askyesno("Konfirmasi", "Yakin ingin menghapus data anggota ini?")
    if konfirmasi:
        c.execute("DELETE FROM anggota WHERE id=?", (selected_id,))
        conn.commit()
        messagebox.showinfo("Terhapus", "Data berhasil dihapus!")
        bersihkan_form()
        tampilkan_data()

# TOMBOL AKSI DENGAN IKON VISUAL
btn_tambah = tk.Button(form_frame, text="➕  Tambah Data", bg="#16325c", fg="white", font=("Segoe UI", 9, "bold"), width=26, relief="flat", cursor="hand2", command=tambah_data)
btn_tambah.pack(pady=3, ipady=4)

btn_edit = tk.Button(form_frame, text="✏️  Update / Edit Data", bg="#2e7d32", fg="white", font=("Segoe UI", 9, "bold"), width=26, relief="flat", cursor="hand2", command=edit_data)
btn_edit.pack(pady=3, ipady=4)

btn_hapus = tk.Button(form_frame, text="🗑️  Hapus Data", bg="#c62828", fg="white", font=("Segoe UI", 9, "bold"), width=26, relief="flat", cursor="hand2", command=hapus_data)
btn_hapus.pack(pady=3, ipady=4)

btn_reset = tk.Button(form_frame, text="🔄  Reset Form", bg="#64748b", fg="white", font=("Segoe UI", 9), width=26, relief="flat", cursor="hand2", command=bersihkan_form)
btn_reset.pack(pady=3, ipady=3)

# PANEL KANAN: KARTU PENCARIAN & TABEL DATA
right_frame = tk.Frame(main_frame, bg="white", bd=1, relief="solid", padx=15, pady=15)
right_frame.pack(side="right", fill="both", expand=True)

search_frame = tk.Frame(right_frame, bg="white")
search_frame.pack(fill="x", pady=(0, 12))

tk.Label(search_frame, text="🔍 Cari Anggota (NIM / Nama / Divisi):", bg="white", fg="#16325c", font=("Segoe UI", 10, "bold")).pack(side="left")
entry_cari = tk.Entry(search_frame, font=("Segoe UI", 10), width=32, bg="#f8fafc", relief="solid", bd=1)
entry_cari.pack(side="left", padx=10, ipady=3)
entry_cari.bind("<KeyRelease>", lambda event: tampilkan_data(entry_cari.get().strip()))

# STYLING TABEL
style = ttk.Style()
style.theme_use("clam")
style.configure("Treeview.Heading", background="#16325c", foreground="white", font=("Segoe UI", 9, "bold"), relief="flat")
style.configure("Treeview", rowheight=28, font=("Segoe UI", 9), background="white", fieldbackground="white")
style.map("Treeview", background=[("selected", "#dce8fa")], foreground=[("selected", "#16325c")])

kolom = ("ID", "NIM", "Nama", "Jurusan", "Divisi", "Angkatan")
tabel = ttk.Treeview(right_frame, columns=kolom, show="headings")

lebar_kolom = [40, 100, 160, 140, 115, 75]
for col, w in zip(kolom, lebar_kolom):
    tabel.heading(col, text=col)
    tabel.column(col, width=w, anchor="center" if col in ["ID", "NIM", "Angkatan"] else "w")

tabel.pack(fill="both", expand=True)
tabel.bind("<<TreeviewSelect>>", pilih_baris)

# muat data awal
tampilkan_data()

root.mainloop()