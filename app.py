import os
import shutil
import sqlite3
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

# buat folder penyimpanan berkas unggahan otomatis
os.makedirs("berkas_pendaftar", exist_ok=True)

# koneksi ke database sqlite
conn = sqlite3.connect("database_ukm_rpl.db")
c = conn.cursor()

# bikin tabel lengkap kalau belum ada
c.execute("""
    CREATE TABLE IF NOT EXISTS pendaftar (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nim TEXT,
        nama TEXT,
        prodi TEXT,
        angkatan INTEGER,
        kontak_wa TEXT,
        divisi1 TEXT,
        divisi2 TEXT,
        alasan TEXT,
        status_seleksi TEXT,
        path_foto TEXT,
        path_ktm TEXT,
        path_cv TEXT
    )
""")
conn.commit()

# setup jendela utama
root = tk.Tk()
root.title("Sistem Pendaftaran & Seleksi Anggota UKM - Tugas UAS Rekayasa Perangkat Lunak")
root.geometry("1150x700")
root.configure(bg="#e6f0ed")
root.lift()
root.attributes("-topmost", True)
root.after(500, lambda: root.attributes("-topmost", False))

selected_id = None
file_foto_temp = ""
file_ktm_temp = ""
file_cv_temp = ""
img_preview_ref = None
img_cek_ref = None

# --- HEADER TEMA TEAL MODERN ---
header = tk.Frame(root, bg="#0f4c5c", height=82)
header.pack(fill="x")
header.pack_propagate(False)

logo_canvas = tk.Canvas(header, width=60, height=60, bg="#0f4c5c", highlightthickness=0)
logo_canvas.pack(side="left", padx=(20, 12), pady=10)
logo_canvas.create_oval(4, 4, 56, 56, fill="#1b7a8c", outline="#83c5be", width=2)
logo_canvas.create_polygon(30, 14, 48, 24, 30, 34, 12, 24, fill="#ffb703", outline="white")
logo_canvas.create_rectangle(21, 32, 39, 41, fill="white", outline="")

title_box = tk.Frame(header, bg="#0f4c5c")
title_box.pack(side="left", pady=14)

tk.Label(
    title_box, text="SISTEM REKRUTMEN & SELEKSI ANGGOTA UKM",
    font=("Segoe UI", 16, "bold"), bg="#0f4c5c", fg="white"
).pack(anchor="w")

tk.Label(
    title_box, text="Tugas UAS Rekayasa Perangkat Lunak  |  Database SQLite & Python Desktop",
    font=("Segoe UI", 10), bg="#0f4c5c", fg="#cce3de"
).pack(anchor="w")

badge = tk.Frame(header, bg="#16697a", padx=14, pady=8)
badge.pack(side="right", padx=20, pady=14)
lbl_total_header = tk.Label(badge, text="Total Pendaftar: 0", font=("Segoe UI", 10, "bold"), bg="#16697a", fg="#ffb703")
lbl_total_header.pack()

# --- NAVIGASI TAB UTAMA ---
style = ttk.Style()
style.theme_use("clam")
style.configure("TNotebook", background="#e6f0ed", borderwidth=0)
style.configure("TNotebook.Tab", font=("Segoe UI", 10, "bold"), padding=[16, 8], background="#cde0dc", foreground="#0f4c5c")
style.map("TNotebook.Tab", background=[("selected", "#ffffff")], foreground=[("selected", "#0f4c5c")])

notebook = ttk.Notebook(root)
notebook.pack(fill="both", expand=True, padx=16, pady=(10, 6))

tab_admin = tk.Frame(notebook, bg="#e6f0ed")
tab_cek = tk.Frame(notebook, bg="#e6f0ed")

notebook.add(tab_admin, text="📋 Kelola Data Pendaftar (Admin)")
notebook.add(tab_cek, text="🔍 Halaman Cek Status Seleksi (Pendaftar)")

# ==============================================================================
# TAB 1: KELOLA DATA PENDAFTAR (DENGAN SCROLLBAR FORM KIRI YANG RESPONSIF)
# ==============================================================================
left_container = tk.Frame(tab_admin, bg="white", highlightbackground="#b8d0cb", highlightthickness=1, width=380)
left_container.pack(side="left", fill="y", padx=(0, 14), pady=8)
left_container.pack_propagate(False)

canvas_form = tk.Canvas(left_container, bg="white", highlightthickness=0)
scrollbar_form = tk.Scrollbar(left_container, orient="vertical", command=canvas_form.yview, width=16)
form_frame = tk.Frame(canvas_form, bg="white", padx=16, pady=12)

def update_scrollregion(event=None):
    canvas_form.configure(scrollregion=canvas_form.bbox("all"))

form_frame.bind("<Configure>", update_scrollregion)
canvas_form.create_window((0, 0), window=form_frame, anchor="nw", width=348)
canvas_form.configure(yscrollcommand=scrollbar_form.set)

scrollbar_form.pack(side="right", fill="y")
canvas_form.pack(side="left", fill="both", expand=True)

def on_mousewheel(event):
    if event.delta:
        arah = -1 if event.delta > 0 else 1
        canvas_form.yview_scroll(arah * 3, "units")

canvas_form.bind_all("<MouseWheel>", on_mousewheel)
root.after(300, update_scrollregion)

tk.Label(form_frame, text="📝 Formulir Pendaftaran UKM", font=("Segoe UI", 11, "bold"), bg="white", fg="#0f4c5c").pack(anchor="w")
tk.Frame(form_frame, bg="#dce8e5", height=1).pack(fill="x", pady=(6, 10))

foto_box = tk.Frame(form_frame, bg="#f4f9f8", highlightbackground="#b8d0cb", highlightthickness=1, width=100, height=110)
foto_box.pack(pady=(0, 6))
foto_box.pack_propagate(False)
lbl_foto_preview = tk.Label(foto_box, text="Belum Ada\nPas Foto", bg="#f4f9f8", fg="#64748b", font=("Segoe UI", 8))
lbl_foto_preview.pack(expand=True)

def tampilkan_preview_foto(path_img):
    global img_preview_ref
    if path_img and os.path.exists(path_img):
        try:
            img = tk.PhotoImage(file=path_img)
            faktor_w = max(1, img.width() // 95)
            faktor_h = max(1, img.height() // 105)
            faktor = max(faktor_w, faktor_h)
            img_preview_ref = img.subsample(faktor, faktor)
            lbl_foto_preview.config(image=img_preview_ref, text="")
        except Exception:
            lbl_foto_preview.config(image="", text="Foto Terlampir\n(Non-PNG)")
    else:
        lbl_foto_preview.config(image="", text="Belum Ada\nPas Foto")

def pilih_foto():
    global file_foto_temp
    path = filedialog.askopenfilename(title="Pilih Pas Foto", filetypes=[("File Gambar", "*.png *.jpg *.jpeg *.gif")])
    if path:
        file_foto_temp = path
        lbl_nama_foto.config(text=os.path.basename(path), fg="#0f4c5c")
        tampilkan_preview_foto(path)

def pilih_ktm():
    global file_ktm_temp
    path = filedialog.askopenfilename(title="Pilih File KTM", filetypes=[("Gambar / PDF", "*.png *.jpg *.jpeg *.pdf")])
    if path:
        file_ktm_temp = path
        lbl_nama_ktm.config(text=os.path.basename(path), fg="#0f4c5c")

def pilih_cv():
    global file_cv_temp
    path = filedialog.askopenfilename(title="Pilih Portofolio / CV", filetypes=[("Dokumen / Gambar", "*.pdf *.doc *.docx *.png *.jpg")])
    if path:
        file_cv_temp = path
        lbl_nama_cv.config(text=os.path.basename(path), fg="#0f4c5c")

tk.Button(form_frame, text="📷 Pilih Pas Foto", bg="#e0f2fe", fg="#0369a1", font=("Segoe UI", 8, "bold"), relief="flat", cursor="hand2", command=pilih_foto).pack(pady=(0, 2))
lbl_nama_foto = tk.Label(form_frame, text="Belum ada file foto", bg="white", fg="#64748b", font=("Segoe UI", 8))
lbl_nama_foto.pack(pady=(0, 8))

def buat_label(teks):
    tk.Label(form_frame, text=teks, bg="white", font=("Segoe UI", 9, "bold"), fg="#1e293b").pack(anchor="w")

buat_label("NIM:")
entry_nim = tk.Entry(form_frame, width=36, font=("Segoe UI", 9), bg="#f8fafc", relief="solid", bd=1)
entry_nim.pack(pady=(2, 7), ipady=3)

buat_label("Nama Lengkap:")
entry_nama = tk.Entry(form_frame, width=36, font=("Segoe UI", 9), bg="#f8fafc", relief="solid", bd=1)
entry_nama.pack(pady=(2, 7), ipady=3)

buat_label("Program Studi (Prodi):")
combo_prodi = ttk.Combobox(
    form_frame, width=34, font=("Segoe UI", 9), state="readonly",
    values=["Teknik Informatika", "Sistem Informasi", "Ilmu Komputer", "Manajemen Informatika", "Teknik Elektro"]
)
combo_prodi.current(0)
combo_prodi.pack(pady=(2, 7), ipady=2)

buat_label("Angkatan:")
entry_angkatan = tk.Entry(form_frame, width=36, font=("Segoe UI", 9), bg="#f8fafc", relief="solid", bd=1)
entry_angkatan.insert(0, "2025")
entry_angkatan.pack(pady=(2, 7), ipady=3)

buat_label("Kontak / No. WhatsApp:")
entry_wa = tk.Entry(form_frame, width=36, font=("Segoe UI", 9), bg="#f8fafc", relief="solid", bd=1)
entry_wa.pack(pady=(2, 7), ipady=3)

opsi_divisi = ["Humas", "Acara", "Media & Kreatif", "Perlengkapan", "Olahraga", "Minat & Bakat"]

buat_label("Pilihan Divisi 1:")
combo_div1 = ttk.Combobox(form_frame, width=34, font=("Segoe UI", 9), state="readonly", values=opsi_divisi)
combo_div1.current(0)
combo_div1.pack(pady=(2, 7), ipady=2)

buat_label("Pilihan Divisi 2:")
combo_div2 = ttk.Combobox(form_frame, width=34, font=("Segoe UI", 9), state="readonly", values=opsi_divisi)
combo_div2.current(1)
combo_div2.pack(pady=(2, 7), ipady=2)

buat_label("Alasan Bergabung:")
txt_alasan = tk.Text(form_frame, width=36, height=3, font=("Segoe UI", 9), bg="#f8fafc", relief="solid", bd=1)
txt_alasan.pack(pady=(2, 8))

buat_label("Unggah Berkas Pendukung:")
berkas_frame = tk.Frame(form_frame, bg="#f4f9f8", padx=8, pady=6, highlightbackground="#cde0dc", highlightthickness=1)
berkas_frame.pack(fill="x", pady=(2, 8))

row_ktm = tk.Frame(berkas_frame, bg="#f4f9f8")
row_ktm.pack(fill="x", pady=2)
tk.Button(row_ktm, text="🪪 Unggah KTM", bg="#0f4c5c", fg="white", font=("Segoe UI", 8), relief="flat", command=pilih_ktm).pack(side="left")
lbl_nama_ktm = tk.Label(row_ktm, text="Belum diunggah", bg="#f4f9f8", fg="#64748b", font=("Segoe UI", 8))
lbl_nama_ktm.pack(side="left", padx=6)

row_cv = tk.Frame(berkas_frame, bg="#f4f9f8")
row_cv.pack(fill="x", pady=2)
tk.Button(row_cv, text="📄 Portofolio/CV", bg="#0f4c5c", fg="white", font=("Segoe UI", 8), relief="flat", command=pilih_cv).pack(side="left")
lbl_nama_cv = tk.Label(row_cv, text="Belum diunggah", bg="#f4f9f8", fg="#64748b", font=("Segoe UI", 8))
lbl_nama_cv.pack(side="left", padx=6)

buat_label("Status Seleksi (Admin):")
combo_status = ttk.Combobox(
    form_frame, width=34, font=("Segoe UI", 9), state="readonly",
    values=["Menunggu Verifikasi", "Jadwal Wawancara", "Diterima", "Ditolak"]
)
combo_status.current(0)
combo_status.pack(pady=(2, 12), ipady=2)

def simpan_file_lokal(sumber, prefix):
    if not sumber or not os.path.exists(sumber):
        return sumber
    nama_baru = f"{prefix}_{os.path.basename(sumber)}"
    tujuan = os.path.join("berkas_pendaftar", nama_baru)
    if os.path.abspath(sumber) != os.path.abspath(tujuan):
        shutil.copy2(sumber, tujuan)
    return tujuan

def bersihkan_form():
    global selected_id, file_foto_temp, file_ktm_temp, file_cv_temp
    selected_id = None
    file_foto_temp = ""
    file_ktm_temp = ""
    file_cv_temp = ""
    entry_nim.delete(0, tk.END)
    entry_nama.delete(0, tk.END)
    combo_prodi.current(0)
    entry_angkatan.delete(0, tk.END)
    entry_angkatan.insert(0, "2025")
    entry_wa.delete(0, tk.END)
    combo_div1.current(0)
    combo_div2.current(1)
    txt_alasan.delete("1.0", tk.END)
    combo_status.current(0)
    lbl_nama_foto.config(text="Belum ada file foto", fg="#64748b")
    lbl_nama_ktm.config(text="Belum diunggah", fg="#64748b")
    lbl_nama_cv.config(text="Belum diunggah", fg="#64748b")
    tampilkan_preview_foto("")

def tampilkan_data(kata_kunci="", filter_status="Semua Status"):
    for item in tabel.get_children():
        tabel.delete(item)
        
    query = """
        SELECT id, nim, nama, prodi, angkatan, kontak_wa, divisi1, divisi2, status_seleksi 
        FROM pendaftar WHERE (nama LIKE ? OR nim LIKE ? OR prodi LIKE ?)
    """
    params = [f"%{kata_kunci}%", f"%{kata_kunci}%", f"%{kata_kunci}%"]
    
    if filter_status != "Semua Status":
        query += " AND status_seleksi = ?"
        params.append(filter_status)
        
    query += " ORDER BY id DESC"
    c.execute(query, params)
    
    for idx, row in enumerate(c.fetchall()):
        tag = "genap" if idx % 2 == 0 else "ganjil"
        tabel.insert("", tk.END, values=row, tags=(tag,))
        
    c.execute("SELECT COUNT(*) FROM pendaftar")
    total = c.fetchone()[0]
    lbl_total_header.config(text=f"Total Pendaftar: {total} Orang")

def tambah_data():
    nim = entry_nim.get().strip()
    nama = entry_nama.get().strip()
    prodi = combo_prodi.get()
    angkatan = entry_angkatan.get().strip()
    wa = entry_wa.get().strip()
    div1 = combo_div1.get()
    div2 = combo_div2.get()
    alasan = txt_alasan.get("1.0", tk.END).strip()
    status = combo_status.get()
    
    if nim == "" or nama == "":
        messagebox.showwarning("Peringatan", "NIM dan Nama Lengkap wajib diisi!")
        return
        
    p_foto = simpan_file_lokal(file_foto_temp, f"{nim}_foto")
    p_ktm = simpan_file_lokal(file_ktm_temp, f"{nim}_ktm")
    p_cv = simpan_file_lokal(file_cv_temp, f"{nim}_cv")
    
    c.execute("""
        INSERT INTO pendaftar (nim, nama, prodi, angkatan, kontak_wa, divisi1, divisi2, alasan, status_seleksi, path_foto, path_ktm, path_cv)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (nim, nama, prodi, angkatan, wa, div1, div2, alasan, status, p_foto, p_ktm, p_cv))
    conn.commit()
    messagebox.showinfo("Sukses", "Data pendaftar dan berkas berhasil disimpan!")
    bersihkan_form()
    tampilkan_data(entry_cari.get().strip(), combo_filter_status.get())

def pilih_baris(event):
    global selected_id, file_foto_temp, file_ktm_temp, file_cv_temp
    fokus = tabel.focus()
    if not fokus:
        return
    data_tabel = tabel.item(fokus)["values"]
    if data_tabel:
        selected_id = data_tabel[0]
        c.execute("SELECT * FROM pendaftar WHERE id=?", (selected_id,))
        row = c.fetchone()
        if row:
            entry_nim.delete(0, tk.END)
            entry_nim.insert(0, str(row[1]))
            entry_nama.delete(0, tk.END)
            entry_nama.insert(0, str(row[2]))
            combo_prodi.set(str(row[3]))
            entry_angkatan.delete(0, tk.END)
            entry_angkatan.insert(0, str(row[4]))
            entry_wa.delete(0, tk.END)
            entry_wa.insert(0, str(row[5]))
            combo_div1.set(str(row[6]))
            combo_div2.set(str(row[7]))
            txt_alasan.delete("1.0", tk.END)
            txt_alasan.insert("1.0", str(row[8]))
            combo_status.set(str(row[9]))
            
            file_foto_temp = row[10] if row[10] else ""
            file_ktm_temp = row[11] if row[11] else ""
            file_cv_temp = row[12] if row[12] else ""
            
            lbl_nama_foto.config(text=os.path.basename(file_foto_temp) if file_foto_temp else "Belum ada file foto")
            lbl_nama_ktm.config(text=os.path.basename(file_ktm_temp) if file_ktm_temp else "Belum diunggah")
            lbl_nama_cv.config(text=os.path.basename(file_cv_temp) if file_cv_temp else "Belum diunggah")
            tampilkan_preview_foto(file_foto_temp)

def edit_data():
    if selected_id is None:
        messagebox.showwarning("Peringatan", "Klik dulu baris pendaftar di tabel yang ingin diubah!")
        return
        
    nim = entry_nim.get().strip()
    nama = entry_nama.get().strip()
    prodi = combo_prodi.get()
    angkatan = entry_angkatan.get().strip()
    wa = entry_wa.get().strip()
    div1 = combo_div1.get()
    div2 = combo_div2.get()
    alasan = txt_alasan.get("1.0", tk.END).strip()
    status = combo_status.get()
    
    p_foto = simpan_file_lokal(file_foto_temp, f"{nim}_foto")
    p_ktm = simpan_file_lokal(file_ktm_temp, f"{nim}_ktm")
    p_cv = simpan_file_lokal(file_cv_temp, f"{nim}_cv")
    
    c.execute("""
        UPDATE pendaftar 
        SET nim=?, nama=?, prodi=?, angkatan=?, kontak_wa=?, divisi1=?, divisi2=?, alasan=?, status_seleksi=?, path_foto=?, path_ktm=?, path_cv=?
        WHERE id=?
    """, (nim, nama, prodi, angkatan, wa, div1, div2, alasan, status, p_foto, p_ktm, p_cv, selected_id))
    conn.commit()
    messagebox.showinfo("Sukses", "Data pendaftar & status seleksi berhasil diperbarui!")
    bersihkan_form()
    tampilkan_data(entry_cari.get().strip(), combo_filter_status.get())

def hapus_data():
    if selected_id is None:
        messagebox.showwarning("Peringatan", "Klik dulu data di tabel yang ingin dihapus!")
        return
    if messagebox.askyesno("Konfirmasi", "Yakin ingin menghapus data pendaftar ini?"):
        c.execute("DELETE FROM pendaftar WHERE id=?", (selected_id,))
        conn.commit()
        messagebox.showinfo("Terhapus", "Data berhasil dihapus!")
        bersihkan_form()
        tampilkan_data(entry_cari.get().strip(), combo_filter_status.get())

btn_grid = tk.Frame(form_frame, bg="white")
btn_grid.pack(fill="x", pady=(4, 20))

tk.Button(btn_grid, text="➕ Tambah Data", bg="#0f4c5c", fg="white", font=("Segoe UI", 9, "bold"), width=15, relief="flat", cursor="hand2", command=tambah_data).grid(row=0, column=0, padx=3, pady=3, ipady=5)
tk.Button(btn_grid, text="✏️ Update Data", bg="#15803d", fg="white", font=("Segoe UI", 9, "bold"), width=15, relief="flat", cursor="hand2", command=edit_data).grid(row=0, column=1, padx=3, pady=3, ipady=5)
tk.Button(btn_grid, text="🗑️ Hapus Data", bg="#b91c1c", fg="white", font=("Segoe UI", 9, "bold"), width=15, relief="flat", cursor="hand2", command=hapus_data).grid(row=1, column=0, padx=3, pady=3, ipady=5)
tk.Button(btn_grid, text="🔄 Reset Form", bg="#475569", fg="white", font=("Segoe UI", 9, "bold"), width=15, relief="flat", cursor="hand2", command=bersihkan_form).grid(row=1, column=1, padx=3, pady=3, ipady=5)

# PANEL KANAN TAB 1: PENCARIAN & TABEL DATA
right_panel = tk.Frame(tab_admin, bg="white", highlightbackground="#b8d0cb", highlightthickness=1, padx=14, pady=12)
right_panel.pack(side="right", fill="both", expand=True, pady=8)

search_bar = tk.Frame(right_panel, bg="white")
search_bar.pack(fill="x", pady=(0, 10))

tk.Label(search_bar, text="🔍 Cari (NIM/Nama/Prodi):", bg="white", fg="#0f4c5c", font=("Segoe UI", 9, "bold")).pack(side="left")
entry_cari = tk.Entry(search_bar, font=("Segoe UI", 9), width=24, bg="#f8fafc", relief="solid", bd=1)
entry_cari.pack(side="left", padx=(6, 14), ipady=3)
entry_cari.bind("<KeyRelease>", lambda e: tampilkan_data(entry_cari.get().strip(), combo_filter_status.get()))

tk.Label(search_bar, text="Filter Status:", bg="white", fg="#0f4c5c", font=("Segoe UI", 9, "bold")).pack(side="left")
combo_filter_status = ttk.Combobox(
    search_bar, width=20, font=("Segoe UI", 9), state="readonly",
    values=["Semua Status", "Menunggu Verifikasi", "Jadwal Wawancara", "Diterima", "Ditolak"]
)
combo_filter_status.current(0)
combo_filter_status.pack(side="left", padx=6, ipady=2)
combo_filter_status.bind("<<ComboboxSelected>>", lambda e: tampilkan_data(entry_cari.get().strip(), combo_filter_status.get()))

style.configure("Treeview.Heading", background="#0f4c5c", foreground="white", font=("Segoe UI", 9, "bold"), relief="flat")
style.configure("Treeview", rowheight=28, font=("Segoe UI", 9), background="white", fieldbackground="white")
style.map("Treeview", background=[("selected", "#cde0dc")], foreground=[("selected", "#0f4c5c")])

kolom = ("ID", "NIM", "Nama", "Prodi", "Angkatan", "Kontak WA", "Divisi 1", "Divisi 2", "Status Seleksi")
tabel = ttk.Treeview(right_panel, columns=kolom, show="headings")
tabel.tag_configure("genap", background="#ffffff")
tabel.tag_configure("ganjil", background="#f2f7f6")

lebar_kolom = [35, 85, 130, 115, 65, 95, 90, 90, 125]
for col, w in zip(kolom, lebar_kolom):
    tabel.heading(col, text=col)
    tabel.column(col, width=w, anchor="center" if col in ["ID", "NIM", "Angkatan"] else "w")

tabel.pack(fill="both", expand=True)
tabel.bind("<<TreeviewSelect>>", pilih_baris)

# ==============================================================================
# TAB 2: HALAMAN CEK STATUS SELEKSI PENDAFTAR
# ==============================================================================
cek_wrapper = tk.Frame(tab_cek, bg="#e6f0ed")
cek_wrapper.pack(fill="both", expand=True, pady=20)

kartu_cek = tk.Frame(cek_wrapper, bg="white", highlightbackground="#b8d0cb", highlightthickness=1, padx=30, pady=25, width=620)
kartu_cek.pack(anchor="center")

tk.Label(kartu_cek, text="🎓 PORTAL CEK STATUS SELEKSI ANGGOTA UKM", font=("Segoe UI", 14, "bold"), bg="white", fg="#0f4c5c").pack()
tk.Label(kartu_cek, text="Masukkan NIM Anda di bawah ini untuk melihat hasil verifikasi berkas & kelulusan", font=("Segoe UI", 9), bg="white", fg="#64748b").pack(pady=(2, 16))

input_cek_frame = tk.Frame(kartu_cek, bg="white")
input_cek_frame.pack(pady=(0, 16))

entry_cek_nim = tk.Entry(input_cek_frame, font=("Segoe UI", 11), width=26, bg="#f8fafc", relief="solid", bd=1, justify="center")
entry_cek_nim.pack(side="left", padx=(0, 8), ipady=4)

hasil_box = tk.Frame(kartu_cek, bg="#f4f9f8", highlightbackground="#cde0dc", highlightthickness=1, padx=20, pady=18, width=540)
hasil_box.pack(fill="x", pady=(6, 0))

lbl_cek_foto = tk.Label(hasil_box, text="", bg="#f4f9f8")
lbl_cek_foto.pack(pady=(0, 8))

lbl_cek_nama = tk.Label(hasil_box, text="Silakan masukkan NIM lalu klik tombol Cek Status.", font=("Segoe UI", 11, "bold"), bg="#f4f9f8", fg="#334155")
lbl_cek_nama.pack()

lbl_cek_detail = tk.Label(hasil_box, text="", font=("Segoe UI", 9), bg="#f4f9f8", fg="#475569", justify="center")
lbl_cek_detail.pack(pady=(4, 10))

lbl_badge_status = tk.Label(hasil_box, text="", font=("Segoe UI", 11, "bold"), bg="#f4f9f8", padx=16, pady=6)
lbl_badge_status.pack()

def proses_cek_status():
    global img_cek_ref
    nim_dicari = entry_cek_nim.get().strip()
    if nim_dicari == "":
        messagebox.showwarning("Peringatan", "Masukkan NIM terlebih dahulu!")
        return
        
    c.execute("SELECT * FROM pendaftar WHERE nim = ?", (nim_dicari,))
    data = c.fetchone()
    
    if not data:
        lbl_cek_foto.config(image="", text="")
        lbl_cek_nama.config(text="❌ Data Tidak Ditemukan", fg="#b91c1c")
        lbl_cek_detail.config(text=f"NIM '{nim_dicari}' belum terdaftar dalam sistem rekrutmen UKM.")
        lbl_badge_status.config(text="", bg="#f4f9f8")
        return
        
    path_foto = data[10]
    if path_foto and os.path.exists(path_foto):
        try:
            img = tk.PhotoImage(file=path_foto)
            faktor = max(1, max(img.width() // 90, img.height() // 100))
            img_cek_ref = img.subsample(faktor, faktor)
            lbl_cek_foto.config(image=img_cek_ref, text="")
        except Exception:
            lbl_cek_foto.config(image="", text="")
    else:
        lbl_cek_foto.config(image="", text="")
        
    lbl_cek_nama.config(text=f"{data[2]} ({data[1]})", fg="#0f4c5c")
    lbl_cek_detail.config(
        text=f"Program Studi: {data[3]}  |  Angkatan: {data[4]}\n"
             f"Pilihan Divisi 1: {data[6]}   •   Pilihan Divisi 2: {data[7]}\n"
             f"Berkas KTM: {'Terlampir' if data[11] else 'Belum ada'}  |  Portofolio/CV: {'Terlampir' if data[12] else 'Belum ada'}"
    )
    
    status = data[9]
    warna_bg = {
        "Menunggu Verifikasi": "#fef3c7",
        "Jadwal Wawancara": "#dbeafe",
        "Diterima": "#dcfce7",
        "Ditolak": "#fee2e2"
    }.get(status, "#e2e8f0")
    
    warna_fg = {
        "Menunggu Verifikasi": "#92400e",
        "Jadwal Wawancara": "#1e40af",
        "Diterima": "#166534",
        "Ditolak": "#991b1b"
    }.get(status, "#1e293b")
    
    lbl_badge_status.config(text=f"STATUS: {status.upper()}", bg=warna_bg, fg=warna_fg)

tk.Button(input_cek_frame, text="🔍 Cek Status", bg="#0f4c5c", fg="white", font=("Segoe UI", 10, "bold"), padx=14, relief="flat", cursor="hand2", command=proses_cek_status).pack(side="left", ipady=3)

# --- STATUS BAR BAWAH ---
status_bar = tk.Frame(root, bg="#0f4c5c", height=25)
status_bar.pack(fill="x", side="bottom")
tk.Label(
    status_bar, text="  ● Tugas UAS Rekayasa Perangkat Lunak  |  Database: database_ukm_rpl.db (SQLite3)  |  Tarik scrollbar di samping form untuk ke bawah",
    font=("Segoe UI", 8), bg="#0f4c5c", fg="#cce3de"
).pack(side="left", pady=3)

tampilkan_data()
root.mainloop()