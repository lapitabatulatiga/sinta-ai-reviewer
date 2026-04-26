def klasifikasi_awal_ta(judul):
    """
    Fungsi rule-based filtering berdasarkan kata kerja di awal judul.
    """
    judul_lower = judul.lower().strip()
    
    keyword_skripsi = ['analisis', 'evaluasi', 'perbandingan', 'optimasi', 'pengaruh']
    keyword_proyek = ['rancang bangun', 'pengembangan', 'implementasi', 'pembuatan']
    
    if any(judul_lower.startswith(kw) for kw in keyword_skripsi):
        return "Skripsi"
    elif any(judul_lower.startswith(kw) for kw in keyword_proyek):
        return "Proyek"
    else:
        return "Unclassified (Membutuhkan Analisis LLM Lanjutan)"

def analisis_llm_dokumen(judul, teks_dokumen):
    """
    Placeholder untuk integrasi dengan API AI (Gemini/OpenAI) 
    untuk memvalidasi konsistensi antar bab.
    """
    # TODO: Integrasikan prompt engineering di sini
    return {
        "status": "Selesai dianalisis",
        "skor": 85,
        "catatan": "Konsistensi latar belakang dan metode sangat baik."
    }