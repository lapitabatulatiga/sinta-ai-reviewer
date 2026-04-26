import mysql.connector
import database as db

# Konfigurasi Server (Sama dengan database.py, tapi TANPA menyebutkan nama database dulu)
DB_HOST = 'localhost'
DB_USER = 'root'
DB_PASS = ''
DB_NAME = 'sistem_ta'

print("=== SCRIPT HARD RESET DATABASE (MySQL VERSION) ===")

# 1. Hapus dan Buat Ulang Database (Drop & Recreate)
try:
    print(f"⏳ [PROSES] Menghubungi MySQL Server di {DB_HOST}...")
    # Koneksi langsung ke server MySQL (bukan ke tabel spesifik)
    conn_server = mysql.connector.connect(
        host=DB_HOST,
        user=DB_USER,
        password=DB_PASS
    )
    cursor = conn_server.cursor()
    
    # Eksekusi Hard Reset
    cursor.execute(f"DROP DATABASE IF EXISTS {DB_NAME}")
    cursor.execute(f"CREATE DATABASE {DB_NAME}")
    
    conn_server.commit()
    conn_server.close()
    print(f"✅ [OK] Database '{DB_NAME}' lama berhasil dihapus dan diciptakan ulang secara bersih.")

except mysql.connector.Error as err:
    print(f"❌ [GAGAL] Tidak dapat menghubungi MySQL. Pastikan XAMPP/MySQL Anda sudah RUNNING! Error: {err}")
    exit()

# 2. Panggil fungsi init_db untuk membuat ulang tabel
print("⏳ [PROSES] Menjalankan init_db() untuk menanamkan skema tabel baru...")
try:
    db.init_db()
except Exception as e:
    print(f"❌ [ERROR] Terjadi kesalahan saat menjalankan init_db(): {e}")
    exit()

# 3. Verifikasi Keberadaan Tabel
try:
    # Meminjam koneksi dari database.py yang sudah mengarah ke 'sistem_ta'
    conn = db.get_connection()
    c = conn.cursor()
    
    # Perintah khusus MySQL untuk melihat isi tabel
    c.execute("SHOW TABLES")
    tables = [t[0] for t in c.fetchall()]
    conn.close()

    print(f"📊 [HASIL] Tabel yang terdeteksi: {tables}")
    
    if 'users' in tables and 'logbook' in tables:
        print("🎉 [SUCCESS] Seluruh struktur tabel MySQL (termasuk relasi Foreign Key) BERHASIL DIBUAT!")
        print("🚀 Silakan jalankan kembali: streamlit run app.py")
    else:
        print("❌ [FATAL ERROR] Tabel utama tidak lengkap. Periksa kembali struktur init_db() Anda.")
except Exception as e:
    print(f"❌ [ERROR] Gagal memverifikasi isi database: {e}")