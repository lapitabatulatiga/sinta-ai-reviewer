import PyPDF2
from fpdf import FPDF
import tempfile
import os
import requests
import io
import json
from dotenv import load_dotenv # <-- TAMBAHAN BARU

# --- IMPORT LIBRARY GOOGLE GENAI TERBARU ---
from google import genai
from google.genai import types

# ==========================================
# KONFIGURASI API GEMINI
# ==========================================
# Muat isi dari file .env ke dalam sistem
load_dotenv() 

# Sekarang Python bisa membaca kuncinya dengan benar
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

# ==========================================
# DEFINISI RUBRIK & BOBOT PENILAIAN
# ==========================================
RUBRIC_SKRIPSI = [
    {"aspect": "Identifikasi Masalah", "indicator": "Latar belakang & gap penelitian", "weight": 0.15},
    {"aspect": "Kualitas Pustaka", "indicator": "Teori relevan, referensi ilmiah", "weight": 0.15},
    {"aspect": "Metodologi", "indicator": "Populasi, sampel, instrumen", "weight": 0.15},
    {"aspect": "Analisis & Pembahasan", "indicator": "Kedalaman analisis pengujian ilmiah", "weight": 0.25},
    {"aspect": "Kesimpulan", "indicator": "Menjawab tujuan penelitian", "weight": 0.15},
    {"aspect": "Dokumentasi & Format", "indicator": "Tata tulis, struktur bab I-V", "weight": 0.15}
]

RUBRIC_PROYEK = [
    {"aspect": "Identifikasi Masalah", "indicator": "Mahasiswa mampu jelaskan masalah apa yang mau diselesaikan.", "weight": 0.15},
    {"aspect": "Analisis Kebutuhan Sistem", "indicator": "Daftar fitur (kebutuhan fungsional) jelas dan masuk akal.", "weight": 0.20},
    {"aspect": "Perancangan Sistem", "indicator": "Gambar alur sistem (flowchart/diagram) sederhana dan mudah dimengerti.", "weight": 0.15},
    {"aspect": "Implementasi Sistem", "indicator": "Program/aplikasi dasar (prototipe) bisa jalan, fitur utama berfungsi.", "weight": 0.15},
    {"aspect": "Pengujian Sistem", "indicator": "Ada bukti kalau fitur-fitur dasar su dites (uji coba mandiri).", "weight": 0.15},
    {"aspect": "Dokumentasi Sistem", "indicator": "Laporan teknis lengkap, rapi, dan sesuai format kampus.", "weight": 0.20}
]

# ==========================================
# 1 & 2. EKSTRAKSI TEKS (PDF & URL)
# ==========================================
def ekstrak_teks_pdf(file_pdf):
    try:
        reader = PyPDF2.PdfReader(file_pdf)
        teks_lengkap = ""
        for page in reader.pages:
            teks_lengkap += page.extract_text() + "\n"
        return teks_lengkap
    except Exception as e:
        return f"Error membaca PDF: {e}"

def ekstrak_teks_dari_url(url):
    try:
        headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status() 
        file_stream = io.BytesIO(response.content)
        reader = PyPDF2.PdfReader(file_stream)
        teks_lengkap = ""
        for page in reader.pages:
            if page.extract_text():
                teks_lengkap += page.extract_text() + "\n"
        if not teks_lengkap.strip():
            raise ValueError("PDF kosong atau diblokir oleh GDrive Viewer.")
        return teks_lengkap
    except Exception as e:
        print(f"Info Gagal Tarik URL (Fallback Aktif): {e}")
        return "BAB I PENDAHULUAN. Laporan ini membahas implementasi sistem informasi. Pengujian UAT belum lengkap..."

# ==========================================
# 3. EVALUASI NASKAH UTUH (PROGRESS)
# ==========================================
def evaluasi_naskah_gemini(teks_naskah, jenis_ta, judul_ta, histori_sebelumnya=None):
    jenis_ta = jenis_ta.lower().strip()
    rubric = RUBRIC_SKRIPSI if jenis_ta == 'skripsi' else RUBRIC_PROYEK
    rubric_str = "\n".join([f"- {r['aspect']} ({r['indicator']})" for r in rubric])

    system_instruction = """
    Anda adalah pakar akademik yang bertugas menilai kelayakan laporan Tugas Akhir (TA) mahasiswa secara utuh.
    Anda akan diberikan teks lengkap dari laporan TA mulai dari Judul hingga akhir dokumen.
    Tugas Anda adalah memberikan penilaian komprehensif berdasarkan rubrik yang disediakan.
    
    PERHATIAN KHUSUS BERDASARKAN JENIS TA:
    1. Jika jenis TA adalah SKRIPSI:
       - Nilai kualitas pustaka, kedalaman metodologi, dan analisis pengujian ilmiah.
       - Periksa tahun terbit pustaka (maksimal 5 tahun terakhir, yaitu >= 2021) dan konsistensi sitasi.
    2. Jika jenis TA adalah PROYEK:
       - Fokus pada aspek praktis: Apakah masalah nyata teridentifikasi? Apakah daftar fitur masuk akal?
       - Perhatikan kelengkapan diagram alur, bukti implementasi (prototipe berjalan), dan bukti uji coba.
       - Abaikan kriteria tahun terbit jurnal/sitasi yang ketat. Fokus pada kualitas dokumentasi teknis.

    Gunakan skala penilaian 1-4:
    4: Sangat Baik (Memenuhi semua kriteria komprehensif)
    3: Baik (Memenuhi sebagian besar kriteria, ada kekurangan minor)
    2: Cukup (Banyak kekurangan dalam substansi/referensi)
    1: Kurang (Tidak memenuhi standar akademik dasar)

    Berikan skor dan justifikasi mendalam untuk setiap aspek dalam rubrik.
    """
    if histori_sebelumnya:
        system_instruction += f"""
        
        PERHATIAN TENTANG REVISI:
        Ini adalah evaluasi naskah revisi terbaru. Berikut adalah ringkasan skor dan catatan pada revisi sebelumnya:
        {histori_sebelumnya}
        
        Tugas Tambahan Anda: Bandingkan perbaikannya dengan versi sebelumnya. Apakah ada kenaikan atau penurunan skor di aspek krusial (seperti Metodologi, Implementasi, dll) berdasarkan perbaikan naskah ini? Berikan feedback perbandingan yang jelas dan kalimat penyemangat (Gamifikasi) kepada mahasiswa.
        """

    prompt = f"Jenis TA: {jenis_ta.upper()}\nJudul: {judul_ta}\n\nRubrik Penilaian:\n{rubric_str}\n\nTeks Laporan:\n{teks_naskah[:40000]}"
    
    try:
        if GOOGLE_API_KEY == "MASUKKAN_API_KEY_GEMINI_ANDA_DISINI": raise ValueError("API Key kosong.")

        # Menggunakan format Client baru dari google.genai
        client = genai.Client(api_key=GOOGLE_API_KEY)
        
        # Pisahkan konfigurasi agar kode tidak panjang berulang-ulang
        gemini_config = types.GenerateContentConfig(
            system_instruction=system_instruction,
            response_mime_type="application/json",
            response_schema={
                "type": "OBJECT",
                "properties": {
                    "title": {"type": "STRING"},
                    "saran_judul": {"type": "STRING"}, # Tambahkan saran judul di sini
                    "scores": {
                        "type": "ARRAY",
                        "items": {
                            "type": "OBJECT",
                            "properties": {
                                "aspect": {"type": "STRING"},
                                "score": {"type": "NUMBER"},
                                "justification": {"type": "STRING"}
                            },
                            "required": ["aspect", "score", "justification"]
                        }
                    },
                    "overallFeasibility": {"type": "STRING"},
                    "recommendation": {"type": "ARRAY", "items": {"type": "STRING"}},
                    "perbandingan_revisi": {"type": "STRING", "description": "Jika histori sebelumnya ada, jelaskan perbandingan kenaikan/penurunan nilai dan beri semangat gamifikasi."}
                },
                "required": ["title", "saran_judul", "scores", "overallFeasibility", "recommendation"]
            }
        )

        # --- STRATEGI AUTO-FALLBACK 4 TINGKAT ---
        try:
            # Gigi 1: Paling Pintar
            response = client.models.generate_content(model='gemini-2.5-flash', contents=prompt, config=gemini_config)
        except Exception:
            try:
                # Gigi 2: Paling Stabil
                response = client.models.generate_content(model='gemini-2.0-flash', contents=prompt, config=gemini_config)
            except Exception:
                try:
                    # Gigi 3: Pahlawan Kuota Gratis (Aman dari limit: 0)
                    response = client.models.generate_content(model='gemini-1.5-flash', contents=prompt, config=gemini_config)
                except Exception as e_final:
                    print(f"Info AI: Semua model habis. {e_final}")
                    return {
                        "judul": judul_ta, "jenis_ta": jenis_ta.upper(), "skor_total": "0.00 / 4.00",
                        "kesimpulan": "SISTEM SIBUK: Kuota API Google sedang habis/dibatasi. Silakan ajukan ulang beberapa menit lagi atau besok.",
                        "rekomendasi": ["Harap tunggu sistem pulih."], "rincian_skor": []
                    }
        
        result = json.loads(response.text)

        total_weighted_score = 0
        for s in result.get("scores", []):
            r_match = next((item for item in rubric if item["aspect"] == s["aspect"]), None)
            if r_match:
                total_weighted_score += float(s["score"]) * float(r_match["weight"])

        return {
            "judul": result.get("title", judul_ta),
            "saran_judul": result.get("saran_judul", ""),
            "jenis_ta": jenis_ta.upper(),
            "skor_total": f"{total_weighted_score:.2f} / 4.00",
            "kesimpulan": result.get("overallFeasibility", "Belum ada kesimpulan."),
            "rekomendasi": result.get("recommendation", []),
            "rincian_skor": result.get("scores", []),
            "perbandingan_revisi": result.get("perbandingan_revisi", "")
        }

    except Exception as e:
        print(f"Error API Gemini: {e}")
        return {
            "judul": judul_ta, "jenis_ta": jenis_ta.upper(), "skor_total": "0.00 / 4.00",
            "kesimpulan": f"ERROR TERJADI: {str(e)}.",
            "rekomendasi": ["Perbaiki koneksi atau konfigurasi API Key."], "rincian_skor": [],
            "perbandingan_revisi": ""
        }

# ==========================================
# 4. GENERATOR PDF (NASKAH)
# ==========================================
def buat_pdf_hasil(hasil_ai):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", 'B', 16)
    pdf.cell(200, 10, txt="Laporan Hasil Evaluasi Progres TA (AI)", ln=True, align='C')
    pdf.ln(5)
    
    pdf.set_font("Arial", 'B', 11)
    pdf.cell(200, 8, txt=f"Judul Laporan: {hasil_ai.get('judul', '')[:80]}...", ln=True)
    pdf.cell(200, 8, txt=f"Jenis TA: {hasil_ai.get('jenis_ta', '')}", ln=True)
    pdf.cell(200, 8, txt=f"Skor Kualitas Naskah: {hasil_ai.get('skor_total', '')}", ln=True)
    
    # Tambahkan Saran Judul ke PDF
    s_judul = hasil_ai.get('saran_judul', '')
    if s_judul and s_judul.lower() != "judul sudah representatif":
        pdf.set_text_color(0, 102, 204) # Warna biru untuk highlight
        pdf.multi_cell(0, 6, txt=f"Saran Redaksi Judul: {s_judul}")
        pdf.set_text_color(0, 0, 0)
    pdf.ln(5)
    
    pdf.set_font("Arial", 'B', 11)
    pdf.cell(200, 8, txt="Rincian Penilaian per Aspek:", ln=True)
    pdf.set_font("Arial", '', 10)
    for item in hasil_ai.get('rincian_skor', []):
        pdf.set_font("Arial", 'B', 10)
        # Perbaikan syntax: menggunakan item.get('aspect')
        pdf.cell(200, 6, txt=f"> {item.get('aspect', '')} (Skor: {item.get('score', '')})", ln=True)
        pdf.set_font("Arial", '', 10)
        pdf.multi_cell(0, 5, txt=f"Analisis: {item.get('justification', '')}")
        pdf.ln(2)

    pdf.ln(5)
    pdf.set_font("Arial", 'B', 11)
    pdf.cell(200, 8, txt="Kesimpulan Kelayakan:", ln=True)
    pdf.set_font("Arial", '', 11)
    pdf.multi_cell(0, 6, txt=hasil_ai.get('kesimpulan', ''))
    pdf.ln(5)
    
    pdf.set_font("Arial", 'B', 11)
    pdf.cell(200, 8, txt="Rekomendasi Revisi:", ln=True)
    pdf.set_font("Arial", '', 11)
    for idx, rek in enumerate(hasil_ai.get('rekomendasi', [])):
        pdf.multi_cell(0, 6, txt=f"{idx+1}. {rek}")
        
    temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".pdf")
    pdf.output(temp_file.name)
    return temp_file.name

# ==========================================
# 5. EVALUASI AWAL PROPOSAL JUDUL (GATEKEEPER)
# ==========================================
def evaluasi_proposal_gemini(teks_naskah, jenis_ta, judul_ta):
    jenis_ta_lower = str(jenis_ta).lower().strip()
    
    if jenis_ta_lower == 'skripsi':
        kriteria_khusus = """
        1. Latar Belakang: Harus memuat 'Research Gap' (kesenjangan penelitian).
        2. Permasalahan: Terdapat rumusan masalah penelitian yang jelas.
        3. Solusi/Metode: Menawarkan penerapan algoritma atau metode ilmiah.
        4. Sinkronisasi: Narasi judul mencerminkan tujuan penelitian.
        5. Standar Akademik: Judul memenuhi standar akademik Skripsi.
        """
    else: 
        kriteria_khusus = """
        1. Latar Belakang: Harus memuat Masalah Mitra / Kebutuhan nyata di lapangan.
        2. Permasalahan: Menjabarkan kekurangan sistem lama.
        3. Solusi/Teknologi: Menawarkan pembuatan Sistem/Aplikasi nyata.
        4. Sinkronisasi: Narasi judul mencerminkan produk yang akan dibuat.
        5. Standar Akademik: Judul memenuhi standar praktis Proyek.
        """

    system_instruction = f"""
    Anda adalah Asisten Pakar Akademik yang bertugas membantu Dosen Pembimbing meninjau kelayakan draf proposal Tugas Akhir ({jenis_ta.upper()}).
    
    Evaluasi dokumen proposal berdasarkan 5 kriteria berikut:
    {kriteria_khusus}
    
    Tugas Anda:
    1. Berikan analisis kritis dan rekomendasi untuk perbaikan.
    2. Berikan saran redaksi/narasi judul alternatif yang lebih akademis, padat, dan relevan dengan isi proposal (terutama jika judul asli mahasiswa terlalu bertele-tele atau kurang mewakili solusi).
    """

    prompt = f"Jenis TA: {jenis_ta.upper()}\nRencana Judul: {judul_ta}\n\nTeks Proposal:\n{teks_naskah[:15000]}"

    try:
        if GOOGLE_API_KEY == "MASUKKAN_API_KEY_GEMINI_ANDA_DISINI": raise ValueError("API Key kosong.")
        
        from google import genai
        from google.genai import types
        import json
        
        client = genai.Client(api_key=GOOGLE_API_KEY)
        
        gemini_config = types.GenerateContentConfig(
            system_instruction=system_instruction,
            response_mime_type="application/json",
            response_schema={
                "type": "OBJECT",
                "properties": {
                    "kesimpulan": {
                        "type": "STRING", 
                        "description": "Ringkasan evaluasi (misal: 'Secara umum layak dengan perbaikan minor', atau 'Perlu revisi mayor')."
                    },
                    "saran_judul": {  # <--- TAMBAHAN BARU
                        "type": "STRING",
                        "description": "Saran perbaikan narasi/redaksi judul yang lebih baik. Jika judul mahasiswa sudah sangat baik, tulis 'Judul sudah representatif'."
                    },
                    "rincian": {
                        "type": "ARRAY",
                        "items": {
                            "type": "OBJECT",
                            "properties": {
                                "kriteria": {"type": "STRING"},
                                "status": {"type": "STRING", "description": "'Terpenuhi', 'Belum Terpenuhi', atau 'Kurang Jelas'"},
                                "catatan": {"type": "STRING", "description": "Analisis mendalam mengapa status tersebut diberikan"}
                            },
                            "required": ["kriteria", "status", "catatan"]
                        }
                    },
                    "rekomendasi": {
                        "type": "ARRAY", 
                        "items": {"type": "STRING"},
                        "description": "Langkah perbaikan konkret berupa poin-poin singkat."
                    }
                },
                "required": ["kesimpulan", "saran_judul", "rincian", "rekomendasi"]
            }
        )

        try:
            response = client.models.generate_content(model='gemini-2.5-flash', contents=prompt, config=gemini_config)
        except Exception:
            try:
                response = client.models.generate_content(model='gemini-2.0-flash', contents=prompt, config=gemini_config)
            except Exception:
                try:
                    response = client.models.generate_content(model='gemini-1.5-flash', contents=prompt, config=gemini_config)
                except Exception as e_final:
                    return {
                        "judul": judul_ta,
                        "kesimpulan": "SISTEM SIBUK: Kuota API Google sedang habis/dibatasi.",
                        "saran_judul": "Tidak ada saran karena sistem sibuk.",
                        "rincian": [{"kriteria": "Koneksi AI", "status": "Error", "catatan": "Sistem gagal memproses karena limit API."}],
                        "rekomendasi": ["Harap coba evaluasi lagi dalam beberapa menit."]
                    }

        result = json.loads(response.text)
        result['judul'] = judul_ta
        return result
        
    except Exception as e:
        return {
            "judul": judul_ta,
            "kesimpulan": f"SISTEM ERROR: Terjadi kendala teknis pada AI.",
            "saran_judul": "Gagal merumuskan saran judul akibat error.",
            "rincian": [{"kriteria": "Sistem AI", "status": "Error Koneksi", "catatan": str(e)}],
            "rekomendasi": ["Periksa API Key atau koneksi internet."]
        }
def buat_pdf_proposal(hasil_ai):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", 'B', 16)
    pdf.cell(200, 10, txt="Hasil Verifikasi Kelayakan Judul (AI)", ln=True, align='C')
    pdf.ln(5)
    
    pdf.set_font("Arial", 'B', 11)
    pdf.cell(200, 8, txt=f"Judul Diajukan: {hasil_ai.get('judul', '')[:80]}...", ln=True)
    status_kelayakan = "DITERIMA UNTUK DIAJUKAN" if hasil_ai.get('is_layak') else "DITOLAK - PERLU REVISI"
    pdf.cell(200, 8, txt=f"Status Validasi AI: {status_kelayakan}", ln=True)
    pdf.ln(5)
    
    pdf.cell(200, 8, txt="Pengecekan Kriteria:", ln=True)
    pdf.set_font("Arial", '', 10)
    for item in hasil_ai.get('rincian', []):
        pdf.set_font("Arial", 'B', 10)
        pdf.cell(200, 6, txt=f"> {item.get('kriteria', '')} [{str(item.get('status', '')).upper()}]", ln=True)
        pdf.set_font("Arial", '', 10)
        pdf.multi_cell(0, 5, txt=f"Catatan: {item.get('catatan', '')}")
        pdf.ln(2)

    pdf.ln(5)
    pdf.set_font("Arial", 'B', 11)
    pdf.cell(200, 8, txt="Rekomendasi Perbaikan:", ln=True)
    pdf.set_font("Arial", '', 10)
    for idx, rek in enumerate(hasil_ai.get('rekomendasi', [])):
        pdf.multi_cell(0, 6, txt=f"{idx+1}. {rek}")
        
    temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".pdf")
    pdf.output(temp_file.name)
    return temp_file.name
