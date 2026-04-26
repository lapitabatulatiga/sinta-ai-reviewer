import sqlite3
import os
import pandas as pd

DB_PATH = 'data/sistem_ta.db'

def get_connection():
    os.makedirs('data', exist_ok=True)
    return sqlite3.connect(DB_PATH)

def init_db():
    conn = get_connection()
    c = conn.cursor()

    # 1. Tabel Master Mahasiswa
    c.execute('''CREATE TABLE IF NOT EXISTS master_mahasiswa (
                    nim TEXT PRIMARY KEY,
                    nama TEXT NOT NULL)''')

    # 2. Tabel Users 
    c.execute('''CREATE TABLE IF NOT EXISTS users (
                    nim TEXT PRIMARY KEY,
                    email TEXT NOT NULL,
                    password TEXT NOT NULL,
                    role TEXT DEFAULT 'mahasiswa',
                    FOREIGN KEY (nim) REFERENCES master_mahasiswa(nim))''')

    # 3. Tabel Pengajuan TA 
    c.execute('''CREATE TABLE IF NOT EXISTS pengajuan_ta (
                    id_ta INTEGER PRIMARY KEY AUTOINCREMENT,
                    nim_ketua TEXT,
                    judul TEXT NOT NULL,
                    jenis_ta TEXT,
                    link_url TEXT,
                    komentar_dosen TEXT,
                    status TEXT DEFAULT 'Menunggu Validasi',
                    FOREIGN KEY (nim_ketua) REFERENCES users(nim))''')

    # 4. Tabel Anggota Kelompok
    c.execute('''CREATE TABLE IF NOT EXISTS anggota_kelompok (
                    id_ta INTEGER,
                    nim_anggota TEXT,
                    FOREIGN KEY (id_ta) REFERENCES pengajuan_ta(id_ta),
                    FOREIGN KEY (nim_anggota) REFERENCES master_mahasiswa(nim))''')

    # 5. Tabel Administrasi
    c.execute('''CREATE TABLE IF NOT EXISTS administrasi (
                    nim TEXT PRIMARY KEY,
                    link_keuangan TEXT,
                    link_akademik TEXT,
                    status_keuangan TEXT DEFAULT 'Menunggu',
                    status_akademik TEXT DEFAULT 'Menunggu',
                    FOREIGN KEY (nim) REFERENCES users(nim))''')

    # 6. Tabel Logbook 
    c.execute('''CREATE TABLE IF NOT EXISTS logbook (
                    id_log INTEGER PRIMARY KEY AUTOINCREMENT,
                    id_ta INTEGER,
                    nim_user TEXT,
                    aktivitas TEXT,
                    catatan TEXT,
                    link_dokumen TEXT,
                    waktu DATETIME DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (id_ta) REFERENCES pengajuan_ta(id_ta))''')

    # 7. Inject Data Dosen Administrator
    try:
        c.execute("INSERT INTO master_mahasiswa (nim, nama) VALUES ('dosen', 'Dosen Administrator')")
        c.execute("INSERT INTO users (nim, email, password, role) VALUES ('dosen', 'dosen@kampus.ac.id', 'dosen123', 'dosen')")
    except sqlite3.IntegrityError:
        pass

    conn.commit()
    conn.close()

# ==========================================
# FUNGSI AUTENTIKASI & DATA MASTER
# ==========================================
def register_user(nim, email, password):
    conn = get_connection()
    c = conn.cursor()
    try:
        c.execute("INSERT INTO users (nim, email, password) VALUES (?, ?, ?)",
                  (str(nim), email, str(password)))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()

def reset_password(nim, email, new_password):
    conn = get_connection()
    c = conn.cursor()
    try:
        c.execute("SELECT 1 FROM users WHERE nim=? AND email=?", (str(nim), email))
        if c.fetchone():
            c.execute("UPDATE users SET password=? WHERE nim=?", (str(new_password), str(nim)))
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
    c.execute("SELECT 1 FROM master_mahasiswa WHERE nim=?", (str(nim),))
    result = c.fetchone()
    conn.close()
    return result is not None

def login_user(nim, password):
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT role FROM users WHERE nim=? AND password=?", (str(nim), str(password)))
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
            c.execute("INSERT INTO master_mahasiswa (nim, nama) VALUES (?, ?)", (nim, nama))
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
def get_mahasiswa_tersedia(id_ta_saat_ini=None):
    conn = get_connection()
    c = conn.cursor()
    if id_ta_saat_ini:
        query = """
            SELECT nim, nama FROM master_mahasiswa
            WHERE nim NOT IN (SELECT nim_ketua FROM pengajuan_ta WHERE id_ta != ?)
            AND nim NOT IN (SELECT nim_anggota FROM anggota_kelompok WHERE id_ta != ?)
        """
        c.execute(query, (id_ta_saat_ini, id_ta_saat_ini))
    else:
        query = """
            SELECT nim, nama FROM master_mahasiswa
            WHERE nim NOT IN (SELECT nim_ketua FROM pengajuan_ta)
            AND nim NOT IN (SELECT nim_anggota FROM anggota_kelompok)
        """
        c.execute(query)
    rows = c.fetchall()
    conn.close()
    return [f"{row[0]} - {row[1]}" for row in rows]

def add_anggota_kelompok(id_ta, list_nim_anggota):
    conn = get_connection()
    c = conn.cursor()
    for full_string in list_nim_anggota:
        nim = full_string.split(" - ")[0]
        c.execute("INSERT INTO anggota_kelompok (id_ta, nim_anggota) VALUES (?, ?)", (id_ta, nim))
    conn.commit()
    conn.close()

def update_anggota_kelompok(id_ta, list_nim_baru):
    conn = get_connection()
    c = conn.cursor()
    try:
        c.execute("DELETE FROM anggota_kelompok WHERE id_ta=?", (id_ta,))
        for full_string in list_nim_baru:
            nim = full_string.split(" - ")[0]
            c.execute("INSERT INTO anggota_kelompok (id_ta, nim_anggota) VALUES (?, ?)", (id_ta, nim))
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
                 WHERE a.id_ta = ?""", (id_ta,))
    rows = c.fetchall()
    conn.close()
    return [f"{r[0]} ({r[1]})" for r in rows]

def get_anggota_for_edit(id_ta):
    conn = get_connection()
    c = conn.cursor()
    c.execute("""SELECT a.nim_anggota, m.nama
                 FROM anggota_kelompok a
                 JOIN master_mahasiswa m ON a.nim_anggota = m.nim
                 WHERE a.id_ta = ?""", (id_ta,))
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
                     SET judul=?, jenis_ta=?, link_url=?
                     WHERE id_ta=?""", (judul, jenis_ta, link_url, id_ta))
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
        c.execute("DELETE FROM pengajuan_ta WHERE id_ta=?", (id_ta,))
        c.execute("DELETE FROM anggota_kelompok WHERE id_ta=?", (id_ta,))
        c.execute("DELETE FROM logbook WHERE id_ta=?", (id_ta,))
        conn.commit()
        return True
    except Exception:
        return False
    finally:
        conn.close()

def get_all_pengajuan_ta():
    conn = get_connection()
    query = """
        SELECT p.id_ta, p.nim_ketua, m.nama, p.judul, p.jenis_ta, p.link_url, p.komentar_dosen, p.status
        FROM pengajuan_ta p
        JOIN master_mahasiswa m ON p.nim_ketua = m.nim
    """
    df = pd.read_sql_query(query, conn)
    conn.close()
    return df

def get_pengajuan_by_mahasiswa(nim):
    conn = get_connection()
    query = """
        SELECT p.id_ta, p.nim_ketua, m.nama AS nama_ketua, p.judul, p.jenis_ta, p.link_url, p.komentar_dosen, p.status
        FROM pengajuan_ta p
        JOIN master_mahasiswa m ON p.nim_ketua = m.nim
        WHERE p.nim_ketua = ?
        OR p.id_ta IN (SELECT id_ta FROM anggota_kelompok WHERE nim_anggota = ?)
    """
    df = pd.read_sql_query(query, conn, params=(str(nim), str(nim)))
    conn.close()
    return df

def validasi_judul_dosen(id_ta, status_baru, komentar):
    conn = get_connection()
    c = conn.cursor()
    try:
        c.execute("""UPDATE pengajuan_ta
                     SET status=?, komentar_dosen=?
                     WHERE id_ta=?""", (status_baru, komentar, id_ta))
        conn.commit()
        return True
    except Exception:
        return False
    finally:
        conn.close()

# ==========================================
# FUNGSI ADMINISTRASI
# ==========================================
def get_administrasi_mhs(nim):
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT * FROM administrasi WHERE nim=?", (str(nim),))
    row = c.fetchone()
    conn.close()
    if row:
        return {"link_keu": row[1], "link_akd": row[2], "stat_keu": row[3], "stat_akd": row[4]}
    return {"link_keu": "", "link_akd": "", "stat_keu": "Belum Upload", "stat_akd": "Belum Upload"}

def simpan_administrasi_mhs(nim, link_keuangan, link_akademik):
    conn = get_connection()
    c = conn.cursor()
    try:
        c.execute("SELECT link_keuangan, link_akademik FROM administrasi WHERE nim=?", (str(nim),))
        exist = c.fetchone()
        if not exist:
            c.execute("""INSERT INTO administrasi (nim, link_keuangan, link_akademik)
                         VALUES (?, ?, ?)""", (str(nim), link_keuangan, link_akademik))
        else:
            if link_keuangan.strip() != "":
                c.execute("""UPDATE administrasi SET link_keuangan=?, status_keuangan='Menunggu'
                             WHERE nim=?""", (link_keuangan, str(nim)))
            if link_akademik.strip() != "":
                c.execute("""UPDATE administrasi SET link_akademik=?, status_akademik='Menunggu'
                             WHERE nim=?""", (link_akademik, str(nim)))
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
        query = f"UPDATE administrasi SET {kolom_status}=? WHERE nim=?"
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
def add_logbook_entry(id_ta, nim, aktivitas, catatan="", link=""):
    conn = get_connection()
    c = conn.cursor()
    try:
        # PERBAIKAN: Cast id_ta ke int() bawaan Python
        c.execute("""INSERT INTO logbook (id_ta, nim_user, aktivitas, catatan, link_dokumen)
                     VALUES (?, ?, ?, ?, ?)""", (int(id_ta), str(nim), aktivitas, catatan, link))
        conn.commit()
        return True
    except Exception as e:
        print(f"Error insert logbook: {e}") # Agar error tidak tersembunyi
        return False
    finally:
        conn.close()

def get_logbook_by_ta(id_ta):
    conn = get_connection()
    import pandas as pd
    query = """
        SELECT waktu, nim_user, aktivitas, catatan, link_dokumen
        FROM logbook WHERE id_ta = ? ORDER BY waktu DESC
    """
    # PERBAIKAN: Cast id_ta ke int() bawaan Python pada parameter query
    df = pd.read_sql_query(query, conn, params=(int(id_ta),))
    conn.close()
    return df