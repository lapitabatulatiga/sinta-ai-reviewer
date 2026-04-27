import sqlite3
import os
import pandas as pd

import mysql.connector
import pandas as pd

# Konfigurasi Database Anda
DB_CONFIG = {
    'host': 'localhost',      # Sesuaikan jika menggunakan server hosting
    'user': 'root',           # Username default XAMPP
    'password': '',           # Kosongkan jika XAMPP default, isi jika ada password
    'database': 'sistem_ta'
}

def get_connection():
    # Menghubungkan ke MySQL menggunakan dictionary DB_CONFIG
    return mysql.connector.connect(**DB_CONFIG)


def init_db():
    conn = get_connection()
    c = conn.cursor()

    # 1. Tabel Master Mahasiswa
    c.execute('''CREATE TABLE IF NOT EXISTS master_mahasiswa (
                    nim VARCHAR(50) PRIMARY KEY,
                    nama VARCHAR(255) NOT NULL)''')

    # 2. Tabel Users 
    c.execute('''CREATE TABLE IF NOT EXISTS users (
                    nim VARCHAR(50) PRIMARY KEY,
                    email VARCHAR(255) NOT NULL,
                    password VARCHAR(255) NOT NULL,
                    role VARCHAR(50) DEFAULT 'mahasiswa',
                    FOREIGN KEY (nim) REFERENCES master_mahasiswa(nim))''')

    # 3. Tabel Pengajuan TA (Perhatikan INT AUTO_INCREMENT)
    # Pada fungsi init_db()
    c.execute('''CREATE TABLE IF NOT EXISTS pengajuan_ta (
                    id_ta INT AUTO_INCREMENT PRIMARY KEY,
                    nim_ketua VARCHAR(50),
                    judul TEXT NOT NULL,
                    jenis_ta VARCHAR(100),
                    link_url TEXT,
                    komentar_dosen TEXT,
                    hasil_ai_proposal TEXT DEFAULT NULL, -- Kolom baru untuk simpan JSON hasil AI
                    status VARCHAR(50) DEFAULT 'Menunggu Validasi', -- Status nanti bisa: Disetujui, Ditunda, Ditolak
                    FOREIGN KEY (nim_ketua) REFERENCES users(nim))''')

    # 4. Tabel Anggota Kelompok
    c.execute('''CREATE TABLE IF NOT EXISTS anggota_kelompok (
                    id_ta INT,
                    nim_anggota VARCHAR(50),
                    FOREIGN KEY (id_ta) REFERENCES pengajuan_ta(id_ta),
                    FOREIGN KEY (nim_anggota) REFERENCES master_mahasiswa(nim))''')

    # 5. Tabel Administrasi
    c.execute('''CREATE TABLE IF NOT EXISTS administrasi (
                    nim VARCHAR(50) PRIMARY KEY,
                    link_keuangan TEXT,
                    link_akademik TEXT,
                    status_keuangan VARCHAR(50) DEFAULT 'Menunggu',
                    status_akademik VARCHAR(50) DEFAULT 'Menunggu',
                    FOREIGN KEY (nim) REFERENCES users(nim))''')

    # 6. Tabel Logbook 
    # 6. Tabel Logbook (Diperbarui dengan Kolom AI)
    c.execute('''CREATE TABLE IF NOT EXISTS logbook (
                    id_log INT AUTO_INCREMENT PRIMARY KEY,
                    id_ta INT,
                    nim_user VARCHAR(50),
                    aktivitas VARCHAR(100),
                    catatan TEXT,
                    link_dokumen TEXT,
                    skor_ai VARCHAR(50) DEFAULT NULL,      -- Kolom baru untuk Skor
                    kesimpulan_ai TEXT DEFAULT NULL,       -- Kolom baru untuk Kesimpulan
                    waktu DATETIME DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (id_ta) REFERENCES pengajuan_ta(id_ta))''')
                    
    # Upgrade skema untuk Versioning
    try:
        c.execute("ALTER TABLE logbook ADD COLUMN versi INT DEFAULT 1")
    except Exception:
        pass
    try:
        c.execute("ALTER TABLE logbook ADD COLUMN rincian_skor_json TEXT DEFAULT NULL")
    except Exception:
        pass
    try:
        c.execute("ALTER TABLE logbook ADD COLUMN perbandingan_ai TEXT DEFAULT NULL")
    except Exception:
        pass
    
    # 8. Tabel Chat/Diskusi (Tambahkan di bawah tabel logbook)
    c.execute('''CREATE TABLE IF NOT EXISTS chat_diskusi (
                    id_pesan INT AUTO_INCREMENT PRIMARY KEY,
                    id_ta INT,
                    pengirim_nim VARCHAR(50),
                    pesan TEXT,
                    waktu DATETIME DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (id_ta) REFERENCES pengajuan_ta(id_ta))''')
    

    # 7. Inject Data Dosen Administrator
    try:
        # PENTING: MySQL menggunakan fungsi IGNORE untuk mencegah error duplikat
        c.execute("INSERT IGNORE INTO master_mahasiswa (nim, nama) VALUES ('dosen', 'Dosen Administrator')")
        c.execute("INSERT IGNORE INTO users (nim, email, password, role) VALUES ('dosen', 'dosen@kampus.ac.id', 'dosen123', 'dosen')")
    except mysql.connector.Error as err:
        print(f"Error inject dosen: {err}")

    conn.commit()
    conn.close()

# ==========================================
# FUNGSI AUTENTIKASI & DATA MASTER
# ==========================================
import mysql.connector # Pastikan ini ada di bagian atas file database.py ale

# ==========================================
# FUNGSI REGISTRASI AKUN
# ==========================================
def register_user(nim, email, password):
    conn = get_connection()
    c = conn.cursor()
    try:
        c.execute("""INSERT INTO users (nim, email, password, role) 
                     VALUES (%s, %s, %s, 'mahasiswa')""", 
                  (str(nim), str(email), str(password)))
        conn.commit()
        return True
        
    except mysql.connector.IntegrityError:
        # Menangkap error 1062 (Duplicate Entry / NIM sudah terdaftar)
        # Sistem tidak akan crash, tapi mengembalikan False ke app.py
        return False
        
    except Exception as e:
        # Menangkap error database lainnya (jika ada)
        print(f"Error saat registrasi user: {e}")
        return False
        
    finally:
        conn.close()

def reset_password(nim, email, new_password):
    conn = get_connection()
    c = conn.cursor()
    try:
        c.execute("SELECT 1 FROM users WHERE nim=%s AND email=%s", (str(nim), email))
        if c.fetchone():
            c.execute("UPDATE users SET password=%s WHERE nim=%s", (str(new_password), str(nim)))
            conn.commit()
            return True
        return False
    except Exception:
        return False
    finally:
        conn.close()

def cek_master_nim(nim):
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT 1 FROM master_mahasiswa WHERE nim=%s", (str(nim),))
    result = c.fetchone()
    conn.close()
    return result is not None

def login_user(nim, password):
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT role FROM users WHERE nim=%s AND password=%s", (str(nim), str(password)))
    result = c.fetchone()
    conn.close()
    return result[0] if result else None

def import_data_mahasiswa(df):
    conn = get_connection()
    c = conn.cursor()
    sukses, gagal = 0, 0
    for index, row in df.iterrows():
        try:
            nim = str(row['NIM']).strip()
            nama = str(row['Nama']).strip()
            c.execute("INSERT INTO master_mahasiswa (nim, nama) VALUES (%s, %s)", (nim, nama))
            sukses += 1
        except sqlite3.IntegrityError:
            gagal += 1
        except KeyError:
            return -1, -1
    conn.commit()
    conn.close()
    return sukses, gagal

def get_all_mahasiswa():
    conn = get_connection()
    query = "SELECT nim AS 'NIM', nama AS 'Nama Mahasiswa' FROM master_mahasiswa"
    df = pd.read_sql_query(query, conn)
    conn.close()
    return df

# ==========================================
# FUNGSI ANGGOTA KELOMPOK
# ==========================================
def get_mahasiswa_tersedia(id_ta_exclude=None):
    conn = get_connection()
    c = conn.cursor()
    
    try:
        # Logika Kunci: Kita mencari NIM yang terikat pada pengajuan yang statusnya BUKAN Ditolak
        if id_ta_exclude is None:
            query_aktif = """
                SELECT nim_ketua FROM pengajuan_ta WHERE status != 'Ditolak'
                UNION
                SELECT a.nim_anggota FROM anggota_kelompok a
                JOIN pengajuan_ta p ON a.id_ta = p.id_ta
                WHERE p.status != 'Ditolak'
            """
            c.execute(f"SELECT nim, nama FROM master_mahasiswa WHERE nim NOT IN ({query_aktif})")
        else:
            # Jika dalam mode EDIT, kita juga mengecualikan id_ta yang sedang diedit
            query_aktif = """
                SELECT nim_ketua FROM pengajuan_ta WHERE status != 'Ditolak' AND id_ta != %s
                UNION
                SELECT a.nim_anggota FROM anggota_kelompok a
                JOIN pengajuan_ta p ON a.id_ta = p.id_ta
                WHERE p.status != 'Ditolak' AND p.id_ta != %s
            """
            c.execute(f"SELECT nim, nama FROM master_mahasiswa WHERE nim NOT IN ({query_aktif})", (int(id_ta_exclude), int(id_ta_exclude)))
            
        hasil = c.fetchall()
        return [f"{row[0]} - {row[1]}" for row in hasil]
        
    except Exception as e:
        print(f"Error get_mahasiswa_tersedia: {e}")
        return []
    finally:
        conn.close()
        
def add_anggota_kelompok(id_ta, list_nim_anggota):
    conn = get_connection()
    c = conn.cursor()
    for full_string in list_nim_anggota:
        nim = full_string.split(" - ")[0]
        c.execute("INSERT INTO anggota_kelompok (id_ta, nim_anggota) VALUES (%s, %s)", (id_ta, nim))
    conn.commit()
    conn.close()

def update_anggota_kelompok(id_ta, list_nim_baru):
    conn = get_connection()
    c = conn.cursor()
    try:
        c.execute("DELETE FROM anggota_kelompok WHERE id_ta=%s", (id_ta,))
        for full_string in list_nim_baru:
            nim = full_string.split(" - ")[0]
            c.execute("INSERT INTO anggota_kelompok (id_ta, nim_anggota) VALUES (%s, %s)", (id_ta, nim))
        conn.commit()
        return True
    except Exception:
        return False
    finally:
        conn.close()

def get_anggota_by_ta(id_ta):
    conn = get_connection()
    c = conn.cursor()
    c.execute("""SELECT a.nim_anggota, m.nama
                 FROM anggota_kelompok a
                 JOIN master_mahasiswa m ON a.nim_anggota = m.nim
                 WHERE a.id_ta = %s""", (id_ta,))
    rows = c.fetchall()
    conn.close()
    return [f"{r[0]} ({r[1]})" for r in rows]

def get_anggota_for_edit(id_ta):
    conn = get_connection()
    c = conn.cursor()
    c.execute("""SELECT a.nim_anggota, m.nama
                 FROM anggota_kelompok a
                 JOIN master_mahasiswa m ON a.nim_anggota = m.nim
                 WHERE a.id_ta = %s""", (id_ta,))
    rows = c.fetchall()
    conn.close()
    return [f"{r[0]} - {r[1]}" for r in rows]

# ==========================================
# FUNGSI PENGAJUAN & VALIDASI TA
# ==========================================
def update_pengajuan_ta(id_ta, judul, jenis_ta, link_url):
    conn = get_connection()
    c = conn.cursor()
    try:
        c.execute("""UPDATE pengajuan_ta
                     SET judul=%s, jenis_ta=%s, link_url=%s
                     WHERE id_ta=%s""", (judul, jenis_ta, link_url, id_ta))
        conn.commit()
        return True
    except Exception:
        return False
    finally:
        conn.close()

def delete_pengajuan_ta(id_ta):
    conn = get_connection()
    c = conn.cursor()
    try:
        c.execute("DELETE FROM pengajuan_ta WHERE id_ta=%s", (id_ta,))
        c.execute("DELETE FROM anggota_kelompok WHERE id_ta=%s", (id_ta,))
        c.execute("DELETE FROM logbook WHERE id_ta=%s", (id_ta,))
        conn.commit()
        return True
    except Exception:
        return False
    finally:
        conn.close()

def get_all_pengajuan_ta():
    conn = get_connection()
    # Tambahkan p.hasil_ai_proposal ke dalam SELECT
    query = """
        SELECT p.id_ta, p.nim_ketua, m.nama, p.judul, p.jenis_ta, p.link_url, p.komentar_dosen, p.hasil_ai_proposal, p.status
        FROM pengajuan_ta p
        JOIN master_mahasiswa m ON p.nim_ketua = m.nim
    """
    df = pd.read_sql_query(query, conn)
    conn.close()
    return df

def get_pengajuan_by_mahasiswa(nim):
    conn = get_connection()
    # Tambahkan p.hasil_ai_proposal ke dalam SELECT
    query = """
        SELECT p.id_ta, p.nim_ketua, m.nama AS nama_ketua, p.judul, p.jenis_ta, p.link_url, p.komentar_dosen, p.hasil_ai_proposal, p.status
        FROM pengajuan_ta p
        JOIN master_mahasiswa m ON p.nim_ketua = m.nim
        WHERE p.nim_ketua = %s
        OR p.id_ta IN (SELECT id_ta FROM anggota_kelompok WHERE nim_anggota = %s)
    """
    df = pd.read_sql_query(query, conn, params=(str(nim), str(nim)))
    conn.close()
    return df

def validasi_judul_dosen(id_ta, status_baru, komentar, hasil_ai_json=None):
    conn = get_connection()
    c = conn.cursor()
    try:
        if hasil_ai_json:
            c.execute("""UPDATE pengajuan_ta
                         SET status=%s, komentar_dosen=%s, hasil_ai_proposal=%s
                         WHERE id_ta=%s""", (status_baru, komentar, hasil_ai_json, id_ta))
        else:
            c.execute("""UPDATE pengajuan_ta
                         SET status=%s, komentar_dosen=%s
                         WHERE id_ta=%s""", (status_baru, komentar, id_ta))
        conn.commit()
        return True
    except Exception as e:
        print(f"Error update validasi: {e}")
        return False
    finally:
        conn.close()

# ==========================================
# FUNGSI ADMINISTRASI
# ==========================================
def get_administrasi_mhs(nim):
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT * FROM administrasi WHERE nim=%s", (str(nim),))
    row = c.fetchone()
    conn.close()
    if row:
        return {"link_keu": row[1], "link_akd": row[2], "stat_keu": row[3], "stat_akd": row[4]}
    return {"link_keu": "", "link_akd": "", "stat_keu": "Belum Upload", "stat_akd": "Belum Upload"}

def simpan_administrasi_mhs(nim, link_keuangan, link_akademik):
    conn = get_connection()
    c = conn.cursor()
    try:
        c.execute("SELECT link_keuangan, link_akademik FROM administrasi WHERE nim=%s", (str(nim),))
        exist = c.fetchone()
        if not exist:
            c.execute("""INSERT INTO administrasi (nim, link_keuangan, link_akademik)
                         VALUES (%s, %s, %s)""", (str(nim), link_keuangan, link_akademik))
        else:
            if link_keuangan.strip() != "":
                c.execute("""UPDATE administrasi SET link_keuangan=%s, status_keuangan='Menunggu'
                             WHERE nim=%s""", (link_keuangan, str(nim)))
            if link_akademik.strip() != "":
                c.execute("""UPDATE administrasi SET link_akademik=%s, status_akademik='Menunggu'
                             WHERE nim=%s""", (link_akademik, str(nim)))
        conn.commit()
        return True
    except Exception:
        return False
    finally:
        conn.close()

def get_all_administrasi():
    conn = get_connection()
    query = """
        SELECT a.nim, m.nama, a.link_keuangan, a.link_akademik, a.status_keuangan, a.status_akademik
        FROM administrasi a
        JOIN master_mahasiswa m ON a.nim = m.nim
    """
    df = pd.read_sql_query(query, conn)
    conn.close()
    return df

def validasi_administrasi_dosen(nim, jenis, status_baru):
    conn = get_connection()
    c = conn.cursor()
    kolom_status = f"status_{jenis}"
    try:
        query = f"UPDATE administrasi SET {kolom_status}=%s WHERE nim=%s"
        c.execute(query, (status_baru, str(nim)))
        conn.commit()
        return True
    except Exception:
        return False
    finally:
        conn.close()

# ==========================================
# FUNGSI LOGBOOK (PROGRESS TA)
# ==========================================
# ==========================================
# FUNGSI LOGBOOK (PROGRESS TA & AI EVALUATION)
# ==========================================
def add_logbook_entry(id_ta, nim, aktivitas, catatan="", link="", skor_ai=None, kesimpulan_ai=None, versi=1, rincian_skor_json=None, perbandingan_ai=None):
    conn = get_connection()
    c = conn.cursor()
    try:
        c.execute("""INSERT INTO logbook 
                     (id_ta, nim_user, aktivitas, catatan, link_dokumen, skor_ai, kesimpulan_ai, versi, rincian_skor_json, perbandingan_ai)
                     VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)""", 
                  (int(id_ta), str(nim), aktivitas, catatan, link, skor_ai, kesimpulan_ai, int(versi), rincian_skor_json, perbandingan_ai))
        conn.commit()
        return True
    except mysql.connector.Error as e:
        print(f"Error insert logbook: {e}") 
        return False
    finally:
        conn.close()

def get_logbook_by_ta(id_ta):
    conn = get_connection()
    import pandas as pd
    query = """
        SELECT waktu, nim_user, aktivitas, catatan, link_dokumen, skor_ai, kesimpulan_ai, versi, rincian_skor_json, perbandingan_ai
        FROM logbook WHERE id_ta = %s ORDER BY waktu DESC
    """
    df = pd.read_sql_query(query, conn, params=(int(id_ta),))
    conn.close()
    return df

# ==========================================
# FUNGSI DISKUSI & CHAT
# ==========================================
def send_chat(id_ta, pengirim_nim, pesan):
    conn = get_connection()
    c = conn.cursor()
    try:
        c.execute("""INSERT INTO chat_diskusi (id_ta, pengirim_nim, pesan) 
                     VALUES (%s, %s, %s)""", (int(id_ta), str(pengirim_nim), pesan))
        conn.commit()
        return True
    except Exception as e:
        print(f"Error send chat: {e}")
        return False
    finally:
        conn.close()

def get_chat_history(id_ta):
    conn = get_connection()
    import pandas as pd
    # Mengambil chat dan men-join dengan nama pengirim
    query = """
        SELECT c.pengirim_nim, c.pesan, DATE_FORMAT(c.waktu, '%d/%m %H:%i') as waktu_format, m.nama 
        FROM chat_diskusi c
        LEFT JOIN master_mahasiswa m ON c.pengirim_nim = m.nim
        WHERE c.id_ta = %s 
        ORDER BY c.waktu ASC
    """
    df = pd.read_sql_query(query, conn, params=(int(id_ta),))
    conn.close()
    return df

# ==========================================
# FUNGSI CEK LIMIT HARIAN (ANTI-SPAM & HEMAT KUOTA AI)
# ==========================================
# ==========================================
# FUNGSI CEK & CATAT LIMIT HARIAN (AUTO-CREATE TABLE)
# ==========================================
def cek_limit_harian(nim, jenis="judul"):
    """
    Mengecek apakah user sudah memakai jatah AI 2 kali hari ini.
    """
    conn = get_connection()
    c = conn.cursor()
    try:
        # Cek dari tabel khusus log AI
        c.execute("""
            SELECT COUNT(*) FROM log_kuota_ai 
            WHERE nim = %s AND jenis_aktivitas = %s AND DATE(waktu) = CURDATE()
        """, (str(nim), jenis))
        jumlah = c.fetchone()[0]
        return jumlah < 2 # Batas maksimal 2 kali sehari
    except Exception:
        # Jika error (misal aplikasi baru jalan & tabel belum ada), biarkan lolos
        return True 
    finally:
        conn.close()

def catat_limit_harian(nim, jenis="judul"):
    """
    Mencatat setiap kali AI berhasil dipanggil.
    """
    conn = get_connection()
    c = conn.cursor()
    try:
        # Fitur Ajaib: Bikin tabel secara diam-diam kalau di database belum ada
        c.execute("""
            CREATE TABLE IF NOT EXISTS log_kuota_ai (
                id INT AUTO_INCREMENT PRIMARY KEY,
                nim VARCHAR(20),
                jenis_aktivitas VARCHAR(20),
                waktu DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        # Catat aktivitas pemanggilan AI
        c.execute("INSERT INTO log_kuota_ai (nim, jenis_aktivitas) VALUES (%s, %s)", (str(nim), jenis))
        conn.commit()
    except Exception as e:
        print(f"Info Limit: Gagal mencatat: {e}")
    finally:
        conn.close()

def simpan_pengajuan_baru(nim_ketua, judul, jenis_ta, link_url, anggota_terpilih):
    """
    Menyimpan data pengajuan TA baru dari mahasiswa ke database.
    """
    conn = get_connection()
    c = conn.cursor()
    try:
        # 1. Masukkan data utama ke tabel pengajuan_ta
        query_ta = """INSERT INTO pengajuan_ta (nim_ketua, judul, jenis_ta, link_url) 
                      VALUES (%s, %s, %s, %s)"""
        c.execute(query_ta, (str(nim_ketua), judul, jenis_ta, link_url))
        
        # Ambil ID yang baru saja dibuat
        id_baru = c.lastrowid
        
        # 2. Masukkan anggota kelompok jika ada
        if anggota_terpilih:
            for mhs_string in anggota_terpilih:
                # Mengambil NIM saja dari format "NIM - NAMA"
                nim_anggota = mhs_string.split(" - ")[0]
                c.execute("INSERT INTO anggota_kelompok (id_ta, nim_anggota) VALUES (%s, %s)", 
                          (id_baru, nim_anggota))
        
        conn.commit()
        return True
    except Exception as e:
        print(f"Error simpan_pengajuan_baru: {e}")
        return False
    finally:
        conn.close()