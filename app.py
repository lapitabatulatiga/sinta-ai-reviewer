import streamlit as st
import database as db
import pandas as pd
import ai_reviewer 

# Inisialisasi Database
db.init_db()

def terapkan_gaya_modern():
    st.markdown("""
    <style>
        /* Import Font Modern 'Plus Jakarta Sans' */
        @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

        /* Terapkan font ke seluruh aplikasi */
        html, body, [class*="css"] {
            font-family: 'Plus Jakarta Sans', sans-serif !important;
        }

        /* Warna Latar Belakang Aplikasi (Abu-abu sangat muda) */
        .stApp {
            background-color: #F8FAFC;
        }

        /* Styling Kartu (st.container bergaris) */
        div[data-testid="stVerticalBlockBorderWrapper"] {
            border-radius: 16px !important;
            border: 1px solid #E2E8F0 !important;
            background-color: #FFFFFF !important;
            box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05), 0 2px 4px -1px rgba(0, 0, 0, 0.03) !important;
            padding: 1rem !important;
        }

        /* Tombol Utama (Primary Button - Warna Gelap) */
        button[kind="primary"] {
            background-color: #0F172A !important;
            color: white !important;
            border-radius: 10px !important;
            font-weight: 600 !important;
            padding: 0.6rem 2rem !important;
            border: none !important;
            transition: all 0.3s ease;
        }
        button[kind="primary"]:hover {
            background-color: #1E293B !important;
            transform: translateY(-2px);
        }

        /* Gaya Khusus untuk Teks Skor Besar */
        .skor-raksasa {
            font-size: 4rem;
            font-weight: 800;
            color: #1D4ED8;
            line-height: 1;
            text-align: right;
            margin-bottom: 0px;
        }
        .label-skor {
            font-size: 0.75rem;
            font-weight: 700;
            color: #94A3B8;
            text-align: right;
            text-transform: uppercase;
            letter-spacing: 1px;
        }

        /* Gaya Badge/Pill Warna-warni */
        .badge-biru {
            background-color: #DBEAFE;
            color: #1E40AF;
            padding: 4px 12px;
            border-radius: 20px;
            font-size: 0.75rem;
            font-weight: 700;
            text-transform: uppercase;
            display: inline-block;
            margin-bottom: 10px;
        }
        .badge-hijau {
            background-color: #DCFCE7;
            color: #166534;
            padding: 4px 12px;
            border-radius: 20px;
            font-size: 0.75rem;
            font-weight: 700;
            text-transform: uppercase;
            float: right;
        }
    </style>
    """, unsafe_allow_html=True)

# --- CONFIG & MODERN STYLE ---
st.set_page_config(page_title="SINTA-AI | Sistem Monitoring TA", layout="wide", page_icon="🎓")

# Custom CSS adaptif & Tampilan UI Chat ala WhatsApp
st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&display=swap');
    
    html, body, [class*="css"] { font-family: 'Inter', sans-serif; }

    div[data-testid="stVerticalBlock"] > div:has(div.stForm) {
        background-color: var(--secondary-background-color);
        padding: 25px;
        border-radius: 15px;
        border: 1px solid rgba(128, 128, 128, 0.2);
    }
    .stTextInput input, .stTextArea textarea {
        background-color: var(--background-color);
        color: var(--text-color);
    }
    .stTabs [data-baseweb="tab-list"] { gap: 8px; }
    .stTabs [data-baseweb="tab"] {
        height: 45px; white-space: pre-wrap;
        background-color: var(--secondary-background-color);
        border-radius: 8px 8px 0px 0px; gap: 1px;
        padding-top: 10px; padding-bottom: 10px;
    }
    .status-badge {
        padding: 4px 12px; border-radius: 15px;
        border: 1px solid var(--text-color); opacity: 0.8; font-size: 0.85rem;
    }
    .stButton > button[kind="primary"] { width: 100%; }

    /* =========================================
       WHATSAPP CHAT UI STYLE
       ========================================= */
    /* =========================================
       WHATSAPP CHAT UI STYLE (UPDATE PRIVAT)
       ========================================= */
    .wa-header {
        background-color: #008069; /* Warna hijau khas WA Web */
        color: white;
        padding: 12px 20px;
        border-radius: 10px 10px 0 0;
        display: flex;
        align-items: center;
        font-weight: 600;
        font-size: 15px;
    }
    .wa-header-icon {
        background-color: #dfe5e7;
        color: #008069;
        width: 35px; height: 35px;
        border-radius: 50%;
        display: flex; justify-content: center; align-items: center;
        margin-right: 15px;
        font-size: 18px;
    }
    .wa-body {
        display: flex; flex-direction: column; gap: 10px;
        max-height: 400px; overflow-y: auto;
        padding: 20px;
        background-color: #efeae2; 
        background-image: url('https://user-images.githubusercontent.com/15075759/28719144-86dc0f70-73b1-11e7-911d-60d70fcded21.png');
        border: 1px solid rgba(0,0,0,0.1);
        border-top: none;
        border-radius: 0 0 10px 10px;
        margin-bottom: 15px;
    }
    .wa-bubble {
        max-width: 85%; padding: 8px 12px;
        border-radius: 8px; font-size: 14.5px;
        position: relative; color: #111b21;
        box-shadow: 0 1px 0.5px rgba(11,20,26,.13);
    }
    
    @media screen and (max-width: 768px) {
        .wa-bubble {
            max-width: 95%;
        }
    }
    .wa-bubble.mine {
        background-color: #dcf8c6; 
        align-self: flex-end;
        border-top-right-radius: 0;
    }
    .wa-bubble.other {
        background-color: #ffffff; 
        align-self: flex-start;
        border-top-left-radius: 0;
    }
    .wa-sender {
        font-weight: 600; font-size: 11px; margin-bottom: 3px;
    }
    .mine .wa-sender { color: #025144; }
    .other .wa-sender { color: #d15682; }
    .wa-time {
        font-size: 10.5px; color: #667781;
        text-align: right; margin-top: 4px;
        float: right; margin-left: 15px;
    }
    </style>
    """, unsafe_allow_html=True)

# Manajemen Sesi
if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False
    st.session_state.nim = ''

def halaman_auth():
    _, col_mid, _ = st.columns([1, 2, 1])
    with col_mid:
        #st.image("https://cdn-icons-png.flaticon.com/512/3429/3429433.png", width=70)
        st.title("Sistem Pembimbingan TA")
        st.caption("Silakan masuk atau daftar untuk mengelola progres Tugas Akhir Anda.")
        
        # --- TAMBAHAN INFORMASI PRODI & PEMBIMBING ---
        st.info("🎓 **Prodi:** Sistem Informasi &nbsp;|&nbsp; 👨‍🏫 **Pembimbing:** M. Ikbal Siami, M.Cs")
        st.markdown("<br>", unsafe_allow_html=True)
        
        tab_login, tab_register, tab_reset = st.tabs(["🔑 Login", "📝 Registrasi Akun", "🔄 Lupa Password"])
        
        with tab_login:
            st.markdown("<br>", unsafe_allow_html=True)
            login_nim = st.text_input("NIM / Username", key="login_nim", placeholder="Masukkan NIM")
            login_pass = st.text_input("Password", type="password", key="login_pass", placeholder="••••••••")
            
            if st.button("Masuk ke Dashboard", type="primary", use_container_width=True):
                role = db.login_user(login_nim, login_pass)
                if role: 
                    st.session_state.logged_in = True
                    st.session_state.nim = str(login_nim)
                    st.session_state.role = role
                    st.rerun()
                else:
                    st.error("Gagal Login: Username atau Password salah!")

        with tab_register:
            with st.form("form_reg", border=True):
                st.subheader("Registrasi Mahasiswa")
                reg_nim = st.text_input("NIM", placeholder="Contoh: 2021001")
                reg_email = st.text_input("Email (Wajib)", placeholder="nama@stikom-ambon.ac.id")
                reg_pass = st.text_input("Password", type="password", placeholder="Buat password kuat")
                submitted = st.form_submit_button("Buat Akun Sekarang", use_container_width=True)
                
                if submitted:
                    if not reg_email: st.error("Gagal: Kolom Email wajib diisi.")
                    elif not db.cek_master_nim(reg_nim): st.error(f"Gagal: NIM {reg_nim} tidak terdaftar.")
                    else:
                        if db.register_user(reg_nim, reg_email, reg_pass): st.success("Akun berhasil dibuat! Silakan login.")
                        else: st.error("NIM ini sudah memiliki akun.")

        with tab_reset:
            with st.form("form_reset_pass", border=True):
                st.subheader("Reset Password")
                reset_nim = st.text_input("NIM", key="reset_nim")
                reset_email = st.text_input("Email Terdaftar", key="reset_email")
                new_pass = st.text_input("Password Baru", type="password", key="new_pass")
                if st.form_submit_button("Update Password", type="primary", use_container_width=True):
                    if db.reset_password(reset_nim, reset_email, new_pass): st.success("✅ Password berhasil diperbarui!")
                    else: st.error("❌ Kombinasi NIM dan Email tidak ditemukan.")

def halaman_dashboard():
    with st.sidebar:
        st.markdown(f"### 🎓 SINTA-AI")
        st.markdown("---")
        st.write(f"Logged in as:")
        st.markdown(f"**{st.session_state.nim}**")
        st.markdown(f"Role: `{st.session_state.role.upper()}`")
        st.markdown("<br>"*10, unsafe_allow_html=True)
        if st.button("Logout", type="primary", use_container_width=True):
            st.session_state.logged_in = False
            st.session_state.role = ''
            st.session_state.nim = ''
            st.rerun()

    st.title("Dashboard Monitoring")
    st.markdown(f"Selamat Datang, **{st.session_state.nim}**")
    
    if st.session_state.role == 'dosen': dashboard_dosen()
    else: dashboard_mahasiswa()

# --- FUNGSI RENDER UI CHAT (DIPERBARUI) ---
# --- FUNGSI RENDER UI CHAT (DIPERBARUI - FIX MARKDOWN BUG) ---
def render_whatsapp_chat(id_ta, session_nim, nama_lawan_bicara):
    df_chat = db.get_chat_history(id_ta)
    
    # Perhatikan: String HTML ditarik mentok ke kiri agar tidak menjadi Code Block
    html_chat = f"""
<div class="wa-header">
    <div class="wa-header-icon">👤</div>
    <div>
        <div>{nama_lawan_bicara}</div>
        <div style="font-size: 11px; font-weight: normal; color: #d1d7db;">🔒 Enkripsi Privat (Hanya Anda & {nama_lawan_bicara})</div>
    </div>
</div>
<div class="wa-body">
"""
    
    if df_chat.empty:
        html_chat += '<div style="text-align:center; margin-top:20px;"><span class="status-badge" style="background:#fff;">Belum ada pesan. Mulai diskusi sekarang.</span></div>'
    else:
        for _, msg in df_chat.iterrows():
            is_mine = msg['pengirim_nim'] == session_nim
            bubble_class = "mine" if is_mine else "other"
            
            if msg['pengirim_nim'] == 'dosen':
                nama_tampil = "Dosen Pembimbing"
            else:
                nama_tampil = msg['nama'] if pd.notna(msg['nama']) else msg['pengirim_nim']

            # Perhatikan: String HTML ditarik mentok ke kiri
            html_chat += f"""
<div class="wa-bubble {bubble_class}">
    <div class="wa-sender">{nama_tampil}</div>
    <div style="display: inline-block;">{msg['pesan']}</div>
    <div class="wa-time">{msg['waktu_format']}</div>
    <div style="clear: both;"></div>
</div>
"""
            
    html_chat += '</div>'
    
    # Render HTML ke dalam Streamlit
    st.markdown(html_chat, unsafe_allow_html=True)

def dashboard_dosen():
    if 'uploader_key' not in st.session_state: st.session_state.uploader_key = 0

    # Menambahkan Tab Utama di urutan pertama
    tab_utama, tab_review, tab_admin, tab_master = st.tabs([
        "📊 Utama (Overview)", 
        "📝 Review & Pantau", 
        "📂 Validasi Administrasi", 
        "⚙️ Kelola Data Master"
    ])
    
    # Ambil data pengajuan untuk diolah di Tab Utama
    df_pengajuan = db.get_all_pengajuan_ta()

    # ==========================================
    # 1. TAB UTAMA: REKAPITULASI DETAIL
    # ==========================================
    with tab_utama:
        st.subheader("📍 Rekapitulasi Keadaan Mahasiswa Bimbingan")
        
        if not df_pengajuan.empty:
            # --- BAGIAN A: KPI METRICS ---
            total_mhs = len(df_pengajuan)
            setuju = len(df_pengajuan[df_pengajuan['status'] == 'Disetujui'])
            tunggu = len(df_pengajuan[df_pengajuan['status'] == 'Menunggu Validasi'])
            tolak = len(df_pengajuan[df_pengajuan['status'] == 'Ditolak'])
            
            m1, m2, m3, m4 = st.columns(4)
            m1.metric("Total Bimbingan", total_mhs)
            m2.metric("Judul Disetujui", setuju, help="Mahasiswa dalam masa pengerjaan")
            m3.metric("Menunggu Review", tunggu, f"{tunggu} Pending", delta_color="inverse")
            m4.metric("Judul Ditolak", tolak)
            
            st.markdown("---")
            
            # --- BAGIAN B: VISUALISASI DISTRIBUSI ---
            col_left, col_right = st.columns(2)
            
            with col_left:
                st.write("**Distribusi Status Judul**")
                st.bar_chart(df_pengajuan['status'].value_counts())
                
            with col_right:
                st.write("**Perbandingan Jenis TA**")
                # Menampilkan pie chart sederhana via bar_chart (atau bisa plotly jika ada)
                st.bar_chart(df_pengajuan['jenis_ta'].value_counts())

            st.markdown("---")
            
            # --- BAGIAN C: ANALISIS KUALITAS GLOBAL ---
            st.write("**Analisis Kualitas & Kaktifan (Data Terbaru)**")
            
            # Mengolah rata-rata skor AI dari logbook
            # Beta asumsikan kita ambil data logbook terbaru untuk setiap TA
            avg_scores = []
            for _, row in df_pengajuan[df_pengajuan['status'] == 'Disetujui'].iterrows():
                df_log = db.get_logbook_by_ta(int(row['id_ta']))
                if not df_log.empty and df_log.iloc[0]['skor_ai']:
                    try:
                        score = float(str(df_log.iloc[0]['skor_ai']).split(" ")[0])
                        avg_scores.append(score)
                    except: pass
            
            if avg_scores:
                rerata = sum(avg_scores) / len(avg_scores)
                st.info(f"💡 **Rata-rata Skor Kualitas Naskah Seluruh Mahasiswa:** {rerata:.2f} / 4.00")
            else:
                st.caption("Data skor AI belum tersedia untuk dihitung rata-ratanya.")
                
            # --- BAGIAN D: TABEL REKAP CEPAT ---
            with st.expander("Lihat Detail Tabel Mahasiswa"):
                st.write("**Tabel Pantau Cepat Administrasi & Progres**")
                df_rekap = df_pengajuan.copy()
                st.dataframe(
                    df_rekap[['nama', 'jenis_ta', 'status', 'link_url']],
                    use_container_width=True,
                    hide_index=True,
                    column_config={
                        "link_url": st.column_config.TextColumn("Link/File Dokumen")
                    }
                )
        else:
            st.info("Belum ada data pengajuan mahasiswa yang masuk.")

    with tab_master:
        with st.container(border=True):
            st.subheader("Import Data Mahasiswa")
            if 'import_msg' in st.session_state:
                st.success(st.session_state.import_msg)
                del st.session_state.import_msg 
            file_excel = st.file_uploader("Pilih file Excel (.xlsx / .xls)", type=['xlsx', 'xls'], key=f"uploader_{st.session_state.uploader_key}")
            if file_excel is not None:
                df_preview = pd.read_excel(file_excel, dtype={'NIM': str})
                if st.button("Simpan ke Database", type="primary"):
                    sukses, gagal = db.import_data_mahasiswa(df_preview)
                    st.session_state.import_msg = f"Berhasil: {sukses}. Gagal: {gagal}"
                    st.session_state.uploader_key += 1
                    st.rerun()
        st.subheader("📋 Daftar Mahasiswa")
        df_mahasiswa = db.get_all_mahasiswa()
        if not df_mahasiswa.empty:
            search_query = st.text_input("🔍 Cari Mahasiswa...", placeholder="Masukkan nama atau NIM")
            if search_query: df_mahasiswa = df_mahasiswa[df_mahasiswa['Nama Mahasiswa'].str.contains(search_query, case=False, na=False) | df_mahasiswa['NIM'].str.contains(search_query, na=False)]
            st.dataframe(df_mahasiswa, use_container_width=True, hide_index=True)

    with tab_review:
        st.subheader("Pengajuan Judul Baru")
        df_pengajuan = db.get_all_pengajuan_ta()
        if not df_pengajuan.empty:
            # Di dalam dashboard_dosen() -> tab_review

            df_pending = df_pengajuan[df_pengajuan['status'].isin(['Menunggu Validasi', 'Ditunda'])]

            if not df_pending.empty:
                pilihan = st.selectbox("Pilih Proposal Mahasiswa:", [f"{r['id_ta']} - {r['nama']} ({r['status']})" for _, r in df_pending.iterrows()])
                id_sel = int(pilihan.split(" - ")[0])
                data = df_pending[df_pending['id_ta'] == id_sel].iloc[0]
                
                with st.container(border=True):
                    st.write(f"### {data['judul']}")
                    st.caption(f"Oleh: {data['nama']} | Jenis: {data['jenis_ta']}")
                    import os
                    link_doc = data['link_url']
                    if pd.notna(link_doc) and str(link_doc).startswith('http'):
                        st.markdown(f"[🔗 Buka Dokumen Proposal (GDrive)]({link_doc})")
                    elif pd.notna(link_doc) and os.path.exists(str(link_doc)):
                        with open(link_doc, "rb") as pdf_file:
                            st.download_button(
                                label="📥 Download Dokumen Proposal",
                                data=pdf_file,
                                file_name=os.path.basename(link_doc),
                                mime="application/pdf"
                            )
                    else:
                        st.error("❌ File Dokumen tidak ditemukan di server.")
                    
                    # --- TOMBOL CEK AI (ON DEMAND) ---
                    col_ai, _ = st.columns([1, 2])
                    if col_ai.button("🤖 Jalankan Review AI", use_container_width=True):
                        with st.spinner("AI sedang menganalisis naskah..."):
                            if pd.notna(link_doc) and str(link_doc).startswith('http'):
                                teks_pdf = ai_reviewer.ekstrak_teks_dari_url(link_doc)
                            elif pd.notna(link_doc) and os.path.exists(str(link_doc)):
                                teks_pdf = ai_reviewer.ekstrak_teks_pdf(link_doc)
                            else:
                                teks_pdf = "File tidak ditemukan atau tidak valid."
                                
                            hasil_ai = ai_reviewer.evaluasi_proposal_gemini(teks_pdf, data['jenis_ta'], data['judul'])
                            # Simpan hasil sementara di session_state
                            st.session_state[f"temp_ai_{id_sel}"] = hasil_ai

                    # Tampilkan Hasil AI jika ada (dari DB atau dari Session)
                    # Kode baru yang lebih aman:
                    # --- AMBIL DATA AI ---
                    ai_session = st.session_state.get(f"temp_ai_{id_sel}")
                    ai_db = data.get('hasil_ai_proposal')
                    
                    # Prioritaskan session, jika tidak ada baru ambil dari DB. Pastikan bukan NaN (float).
                    current_ai_result = ai_session if ai_session else (ai_db if pd.notna(ai_db) else None)
                    
                    res = {} 
                    
                    if current_ai_result:
                        import json
                        if isinstance(current_ai_result, str):
                            try:
                                res = json.loads(current_ai_result)
                                # Lapis keamanan double serialization
                                if isinstance(res, str):
                                    res = json.loads(res)
                            except Exception as e:
                                st.error(f"Gagal memuat hasil AI: {e}")
                                res = {}
                        elif isinstance(current_ai_result, dict):
                            res = current_ai_result
                            
                        # Pastikan res benar-benar sebuah dictionary yang tidak kosong sebelum memanggil .get()
                        if isinstance(res, dict) and res: 
                            with st.expander("Hasil Analisis AI", expanded=True):
                                st.info(f"**Kesimpulan AI:** {res.get('kesimpulan', '')}")
                                
                                saran_judul = res.get('saran_judul', '')
                                if saran_judul and saran_judul.lower() != "judul sudah representatif":
                                    st.success(f"💡 **Rekomendasi Redaksi Judul Alternatif:** {saran_judul}")
                                    
                                st.write("**Rekomendasi Perbaikan:**")
                                for rek in res.get('rekomendasi', []):
                                    st.write(f"- {rek}")

                    st.divider()
                    # Handle nilai nan dari pandas jika komentar dosen kosong
                    komentar_lama = data.get('komentar_dosen')
                    komentar_lama = komentar_lama if pd.notna(komentar_lama) else ""
                    komentar = st.text_area("Saran Perbaikan Dosen:", value=komentar_lama)
                    
                    # --- TOMBOL AKSI DOSEN ---
                    btn_tunda, btn_terima, btn_tolak = st.columns(3)
                    
                    # Simpan kembali HANYA jika res adalah dictionary yang valid
                    json_to_save = json.dumps(res) if (isinstance(res, dict) and res) else None

                    if btn_tunda.button("⏳ Tunda (Minta Revisi)", use_container_width=True):
                        db.validasi_judul_dosen(id_sel, "Ditunda", komentar, json_to_save)
                        st.toast('Status diubah menjadi Ditunda. Menunggu revisi mahasiswa.', icon='⏳')
                        import time; time.sleep(1.2)
                        st.rerun()
                        
                    if btn_terima.button("✅ Terima Proposal", use_container_width=True, type="primary"):
                        db.validasi_judul_dosen(id_sel, "Disetujui", komentar, json_to_save)
                        st.toast('Proposal berhasil disetujui!', icon='🎉')
                        import time; time.sleep(1.2)
                        st.rerun()
                        
                    if btn_tolak.button("❌ Tolak Proposal", use_container_width=True):
                        db.validasi_judul_dosen(id_sel, "Ditolak", komentar, json_to_save)
                        st.toast('Proposal ditolak!', icon='❌')
                        import time; time.sleep(1.2)
                        st.rerun()

            else:
                st.info("Tidak ada pengajuan baru yang menunggu validasi.")
        
        # ==========================================
        # 3. PANTAU LOGBOOK & PERKEMBANGAN AI
        # ==========================================
        st.markdown("---")
        st.subheader("📊 Pantau Progres & Analisis AI Mahasiswa")
        
        df_approved = df_pengajuan[df_pengajuan['status'] == 'Disetujui'] if not df_pengajuan.empty else pd.DataFrame()
        
        if not df_approved.empty:
            for _, row in df_approved.iterrows():
                # Expander dengan Judul Nama Mahasiswa
                with st.expander(f"📚 {row['nama']} - {row['judul'][:50]}..."):
                    # Ambil Data Logbook
                    id_ta_mhs = int(row['id_ta'])
                    df_log_mhs = db.get_logbook_by_ta(id_ta_mhs)
                    
                    if not df_log_mhs.empty:
                        # --- BAGIAN A: RINGKASAN TERBARU (HIGHLIGHT) ---
                        # Ambil baris pertama (terbaru) yang memiliki skor AI
                        df_ai_valid = df_log_mhs[df_log_mhs['skor_ai'].notna()]
                        
                        if not df_ai_valid.empty:
                            latest_ai = df_ai_valid.iloc[0]
                            
                            c_ai1, c_ai2 = st.columns([1, 3])
                            with c_ai1:
                                skor_raw = str(latest_ai['skor_ai']).split(" ")[0]
                                st.metric("Skor AI Terakhir", value=skor_raw, delta="Skala 4.0")
                                
                                # --- TAMBAHAN: LINK DOKUMEN LANGSUNG ---
                                if pd.notna(latest_ai['link_dokumen']) and latest_ai['link_dokumen'] != "":
                                    st.markdown(f"**[📂 Buka Draft Terakhir]({latest_ai['link_dokumen']})**")
                                # --------------------------------------
                            
                            with c_ai2:
                                teks_kes = str(latest_ai['kesimpulan_ai']).upper()
                                bg_c, txt_c = ("#d4edda", "#155724") if "LAYAK" in teks_kes else ("#fff3cd", "#856404")
                                if "REVISI MAYOR" in teks_kes or "TIDAK" in teks_kes: bg_c, txt_c = ("#f8d7da", "#721c24")
                                
                                st.markdown(f"""
                                    <div style="background-color:{bg_c}; color:{txt_c}; padding:10px; border-radius:10px; border:1px solid {txt_c};">
                                        <strong>KESIMPULAN AI TERBARU:</strong><br>{latest_ai['kesimpulan_ai']}
                                    </div>
                                """, unsafe_allow_html=True)
                            
                            # --- BAGIAN B: GRAFIK PERKEMBANGAN (TREN SKOR) ---
                            st.markdown("<br><b>📈 Tren Kualitas Naskah (Skor AI)</b>", unsafe_allow_html=True)
                            df_chart = df_ai_valid.copy().iloc[::-1]
                            df_chart['skor_numeric'] = df_chart['skor_ai'].str.split(" ").str[0].astype(float)
                            
                            import plotly.express as px
                            fig = px.line(
                                df_chart, x='waktu', y='skor_numeric', markers=True,
                                labels={'skor_numeric': 'Skor Total', 'waktu': 'Waktu Update'}
                            )
                            fig.update_layout(yaxis_range=[0, 4.1], margin=dict(l=0, r=0, t=30, b=0))
                            fig.add_hline(
                                y=3.0, line_dash="dash", line_color="green",
                                annotation_text="Batas Layak Sidang (3.0)", annotation_position="bottom right"
                            )
                            st.plotly_chart(fig, use_container_width=True)
                        
                        st.divider()
                        
                        # --- BAGIAN C: DETAIL DISKUSI & LOGBOOK ---
                        sub_log, sub_chat = st.tabs(["📜 Logbook & Riwayat AI", "💬 Ruang Diskusi"])
                        
                        with sub_log:
                            st.dataframe(
                                df_log_mhs, 
                                use_container_width=True, 
                                hide_index=True,
                                column_config={
                                    "waktu": "Waktu",
                                    "nim_user": "NIM",
                                    "skor_ai": "Skor AI",
                                    "kesimpulan_ai": st.column_config.TextColumn("Analisis AI", width="large"),
                                    # Pastikan konfigurasi link_dokumen ada di sini
                                    "link_dokumen": st.column_config.LinkColumn("📂 Link Draft", help="Klik untuk membuka dokumen di Google Drive")
                                }
                            )
                        
                        with sub_chat:
                            render_whatsapp_chat(id_ta_mhs, st.session_state.nim, row['nama'])
                            pesan_balasan = st.chat_input("Ketik balasan dosen...", key=f"chat_input_dosen_{row['id_ta']}")
                            if pesan_balasan:
                                db.send_chat(id_ta_mhs, st.session_state.nim, pesan_balasan)
                                st.rerun()
                    else:
                        st.info("Mahasiswa belum mengirimkan progres atau laporan.")
        else:
            st.info("Belum ada mahasiswa bimbingan yang disetujui.")

    with tab_admin:
        st.subheader("Validasi Administrasi")
        df_admin = db.get_all_administrasi()
        if not df_admin.empty:
            st.dataframe(df_admin, use_container_width=True, hide_index=True)
            with st.container(border=True):
                opsi_mhs = [f"{row['nim']} - {row['nama']}" for _, row in df_admin.iterrows()]
                mhs_terpilih = st.selectbox("Pilih Mahasiswa:", opsi_mhs)
                if mhs_terpilih:
                    nim_target = mhs_terpilih.split(" - ")[0]
                    ca1, ca2 = st.columns(2)
                    if ca1.button("✅ Valid (Keu)", use_container_width=True): 
                        db.validasi_administrasi_dosen(nim_target, 'keuangan', 'Valid')
                        st.toast('Administrasi Keuangan Valid!', icon='✅')
                        import time; time.sleep(1.2)
                        st.rerun()
                    if ca2.button("✅ Valid (Akad)", use_container_width=True): 
                        db.validasi_administrasi_dosen(nim_target, 'akademik', 'Valid')
                        st.toast('Administrasi Akademik Valid!', icon='✅')
                        import time; time.sleep(1.2)
                        st.rerun()
        else: st.info("Belum ada dokumen.")

def dashboard_mahasiswa():
    # PERUBAHAN: Menambahkan Tab ke-3 untuk Diskusi
    tab_judul, tab_admin, tab_chat = st.tabs(["📝 Pengajuan & Progress", "📂 Syarat Administrasi", "💬 Diskusi & Kendala"])
    
    df_saya = db.get_pengajuan_by_mahasiswa(st.session_state.nim)
    ta_disetujui = df_saya[df_saya['status'] == 'Disetujui']
    sudah_disetujui = not ta_disetujui.empty
    with tab_judul:
        # --- KONDISI: CEK APAKAH MAHASISWA BISA MENGAJUKAN JUDUL ---
        # Bisa mengajukan jika df_saya kosong (belum pernah mengajukan) 
        # ATAU semua pengajuannya berstatus 'Ditolak'
        bisa_mengajukan = df_saya[df_saya['status'] != 'Ditolak'].empty

        if not sudah_disetujui:
            if 'edit_data' not in st.session_state: st.session_state.edit_data = None
            is_update = st.session_state.edit_data is not None

            # Jika mahasiswa masih punya pengajuan aktif (Menunggu/Ditunda) dan tidak sedang mode Edit
            if not bisa_mengajukan and not is_update:
                st.info("⏳ **Formulir Dinonaktifkan:** Anda memiliki pengajuan judul yang sedang diproses oleh Dosen. Formulir baru hanya akan terbuka jika Anda belum memiliki pengajuan atau pengajuan sebelumnya berstatus Ditolak.")
            else:
                # --- 1. RENDER HASIL AI PROPOSAL (GATEKEEPER) ---
                if 'hasil_proposal_ai' in st.session_state:
                    h_ai = st.session_state.hasil_proposal_ai
                    
                    st.markdown("<br>", unsafe_allow_html=True)
                    st.subheader("🤖 Hasil Validasi Proposal (AI Gatekeeper)")
                    
                    with st.container(border=True):
                        if h_ai.get('is_layak'):
                            st.success("✅ Hebat! Judul Anda memenuhi standar akademik dan telah berhasil diajukan ke Dosen Pembimbing.")
                        else:
                            st.error("❌ Peringatan: Judul/Proposal Anda tertahan oleh AI karena belum memenuhi standar akademik minimum.")
                        
                        st.markdown(f"**Kesimpulan AI:** {h_ai.get('kesimpulan', 'Tidak ada kesimpulan.')}")
                        
                        s_judul = h_ai.get('saran_judul', '')
                        if s_judul and s_judul.lower() != "judul sudah representatif":
                            st.success(f"💡 **Saran Redaksi Judul Alternatif:** {s_judul}")
                        
                        st.markdown("---")
                        st.markdown("##### 📋 Rincian Pengecekan per Kriteria")
                        
                        for item in h_ai.get('rincian', []):
                            with st.container(border=True):
                                col_icon, col_text = st.columns([1, 3])
                                with col_icon:
                                    st.markdown(f"**{item.get('kriteria', 'Kriteria')}**")
                                    status = str(item.get('status', '')).upper()
                                    if "TERPENUHI" in status and "TIDAK" not in status:
                                        st.markdown("### ✅ Lolos")
                                    else:
                                        st.markdown("### ❌ Gagal")
                                with col_text:
                                    st.markdown("**Catatan AI:**")
                                    st.info(item.get('catatan', 'Tidak ada catatan.'))
                        
                        st.markdown("---")
                        st.markdown("##### 💡 Rekomendasi Perbaikan:")
                        for idx, rek in enumerate(h_ai.get('rekomendasi', [])):
                            st.warning(f"{idx+1}. {rek}")
                        
                        st.markdown("<br>", unsafe_allow_html=True)
                        col_btn1, col_btn2 = st.columns(2)
                        with col_btn1:
                            if st.button("Tutup Panel Hasil & Form", use_container_width=True):
                                del st.session_state.hasil_proposal_ai
                                st.rerun()
                        with col_btn2:
                            try:
                                path_pdf = ai_reviewer.buat_pdf_proposal(h_ai)
                                with open(path_pdf, "rb") as pdf_file:
                                    st.download_button(
                                        label="📥 Download Bukti Validasi",
                                        data=pdf_file,
                                        file_name=f"Validasi_AI_{st.session_state.nim}.pdf",
                                        mime="application/pdf",
                                        use_container_width=True,
                                        type="primary"
                                    )
                            except Exception as e:
                                st.error(f"Gagal memuat dokumen PDF ({e}).")

                # --- 2. FORM PENGAJUAN JUDUL ---
                with st.container(border=True):
                    st.subheader("Form Pengajuan Judul" if not is_update else "Form Edit Pengajuan Judul")
                    st.info("💡 Proposal Anda akan divalidasi otomatis oleh AI sebelum masuk ke antrean dosen.")
                    
                    with st.form("form_pengajuan_baru"):
                        # Nilai default jika dalam mode Edit
                        default_jenis = 0
                        default_judul = ""
                        default_link = ""
                        default_anggota = []
                        
                        if is_update and st.session_state.edit_data is not None:
                            default_jenis = 0 if st.session_state.edit_data['jenis_ta'] == "Skripsi" else 1
                            default_judul = st.session_state.edit_data['judul']
                            default_link = st.session_state.edit_data['link_url']
                            cur_id = st.session_state.edit_data['id_ta']
                            default_anggota = db.get_anggota_for_edit(cur_id)

                        jenis_input = st.selectbox("Jenis TA", options=["Skripsi", "Proyek"], index=default_jenis)
                        judul_input = st.text_area("Rencana Judul", value=default_judul)
                        
                        import os
                        import time
                        # Tampilkan info file saat ini jika sedang mode edit
                        if is_update and default_link:
                            if default_link.startswith('http'):
                                st.info(f"🔗 Link GDrive saat ini: {default_link}")
                            else:
                                st.info(f"📄 File PDF saat ini: {os.path.basename(default_link)}")
                                
                        file_input = st.file_uploader("Upload Dokumen Proposal (PDF)", type=["pdf"])
                        link_input_manual = st.text_input("Atau masukkan Link GDrive (Jika ukuran file terlalu besar > 200MB)", value=default_link if (is_update and default_link.startswith('http')) else "")
                        
                        # Parameter fungsi disesuaikan dengan mode update/baru
                        list_mhs = db.get_mahasiswa_tersedia(cur_id if is_update else None)
                        anggota_terpilih = st.multiselect("Pilih Anggota Kelompok", options=list_mhs, default=default_anggota, max_selections=3)
                        
                        submit_btn = st.form_submit_button("Ajukan Proposal" if not is_update else "Simpan Perubahan", type="primary")
                        
                        if submit_btn:
                            file_path_to_save = default_link if is_update else ""
                            
                            # Prioritaskan file upload
                            if file_input is not None:
                                os.makedirs("uploads", exist_ok=True)
                                timestamp = int(time.time())
                                safe_filename = file_input.name.replace(" ", "_")
                                file_path_to_save = os.path.join("uploads", f"{st.session_state.nim}_{timestamp}_{safe_filename}")
                                # Simpan file
                                with open(file_path_to_save, "wb") as f:
                                    f.write(file_input.getbuffer())
                            # Jika tidak ada file upload, cek link manual
                            elif link_input_manual.strip() != "":
                                file_path_to_save = link_input_manual.strip()

                            if judul_input and file_path_to_save:
                                if is_update:
                                    db.update_pengajuan_ta(cur_id, judul_input, jenis_input, file_path_to_save)
                                    db.update_anggota_kelompok(cur_id, anggota_terpilih)
                                    st.session_state.edit_data = None
                                    st.success("Proposal berhasil diperbarui.")
                                else:
                                    db.simpan_pengajuan_baru(st.session_state.nim, judul_input, jenis_input, file_path_to_save, anggota_terpilih)
                                    st.success("Proposal berhasil dikirim. Menunggu tinjauan dosen pembimbing.")
                                st.rerun()
                            else:
                                st.warning("Harap isi rencana judul dan unggah dokumen PDF atau berikan link GDrive!")
                
                # Tombol Batal Edit jika sedang dalam mode update
                if is_update:
                    if st.button("❌ Batal Edit"):
                        st.session_state.edit_data = None
                        st.rerun()

            # --- 3. STATUS PENGAJUAN & FEEDBACK (DOSEN + AI) ---
            st.markdown("<br>", unsafe_allow_html=True)
            st.subheader("📊 Status Pengajuan & Feedback")
            if not df_saya.empty:
                for _, row in df_saya.iterrows():
                    with st.container(border=True):
                        c1, c2, c3 = st.columns([4, 2, 2])
                        c1.markdown(f"**{row['judul']}**")
                        c1.caption(f"Jenis: {row['jenis_ta']}")
                        
                        stat = row['status']
                        c2.markdown(f"<span class='status-badge'>Status: {stat}</span>", unsafe_allow_html=True)
                        
                        # Ubah aturan penguncian agar bisa edit saat Ditunda
                        is_locked = stat not in ['Menunggu Validasi', 'Ditunda']
                        
                        if row['nim_ketua'] == st.session_state.nim:
                            ca1, ca2 = c3.columns(2)
                            if ca1.button("✏️", key=f"e_{row['id_ta']}", disabled=is_locked, help="Edit Pengajuan Ini"): 
                                st.session_state.edit_data = row
                                st.rerun()
                            if ca2.button("🗑️", key=f"d_{row['id_ta']}", disabled=is_locked, help="Hapus Pengajuan Ini"): 
                                db.delete_pengajuan_ta(row['id_ta'])
                                st.rerun()
                        
                        if pd.notna(row['komentar_dosen']) and str(row['komentar_dosen']).strip() != "":
                            st.info(f"👨‍🏫 **Catatan Dosen:** {row['komentar_dosen']}")
                        
                        if pd.notna(row['hasil_ai_proposal']) and str(row['hasil_ai_proposal']).strip() != "":
                            import json
                            try:
                                h_ai_db = json.loads(row['hasil_ai_proposal'])
                                
                                with st.expander("🤖 Lihat Detail Hasil Evaluasi AI"):
                                    kesimpulan_ai = h_ai_db.get('kesimpulan', 'Tidak ada kesimpulan.')
                                    st.markdown(f"**Kesimpulan Analisis:** {kesimpulan_ai}")
                                    
                                    saran_ai = h_ai_db.get('saran_judul', '')
                                    if saran_ai and saran_ai.lower() != "judul sudah representatif":
                                        st.success(f"💡 **Saran Redaksi Judul (AI):** {saran_ai}")
                                    
                                    st.markdown("---")
                                    st.markdown("##### 📋 Rincian Analisis Kriteria")
                                    for item in h_ai_db.get('rincian', []):
                                        kriteria = item.get('kriteria', 'Kriteria')
                                        status_k = str(item.get('status', '')).upper()
                                        catatan_k = item.get('catatan', 'Tidak ada catatan.')
                                        
                                        if "TERPENUHI" in status_k and "BELUM" not in status_k and "TIDAK" not in status_k:
                                            icon = "✅"
                                        else:
                                            icon = "⚠️"
                                            
                                        st.markdown(f"**{icon} {kriteria}** `[{status_k}]`")
                                        st.caption(f"_{catatan_k}_")
                                        st.markdown("<br>", unsafe_allow_html=True)

                                    st.markdown("---")
                                    st.markdown("##### 🛠️ Rekomendasi Perbaikan")
                                    for idx, rek in enumerate(h_ai_db.get('rekomendasi', [])):
                                        st.info(f"{idx+1}. {rek}")
                                        
                            except Exception as e:
                                st.error("Gagal memuat detail format evaluasi AI.")

        else:
            # --- 4. TAMPILAN JIKA SUDAH DISETUJUI ---
            # (Kode bagian 4 & 5 tetap persis seperti sebelumnya)
            st.success("✅ Judul Anda telah disetujui. Formulir pengajuan dinonaktifkan.")
            data_ta = ta_disetujui.iloc[0]
            id_ta_aktif = int(data_ta['id_ta'])

        # with st.container(border=True):
            st.subheader("🚀 Update Progres & Evaluasi AI")
            st.info("📋Sistem akan otomatis mengevaluasi draf laporan Anda setiap kali progres dikirim.\n Maksimal pengajuan 2x per hari")
            
            with st.form("form_progress"):
                catatan = st.text_area("Catatan Perkembangan", placeholder="Misal: Menyelesaikan revisi Bab 2...")
                
                import os
                import time
                import json
                
                # Cek versi dan histori
                df_log = db.get_logbook_by_ta(id_ta_aktif)
                versi_sekarang = len(df_log) + 1
                histori_sebelumnya = None
                
                if not df_log.empty:
                    st.info(f"📈 Ini adalah Draft V{versi_sekarang}. Terus tingkatkan kualitas dokumen Anda!")
                    if 'rincian_skor_json' in df_log.columns and pd.notna(df_log.iloc[0]['rincian_skor_json']):
                        histori_sebelumnya = df_log.iloc[0]['rincian_skor_json']
                else:
                    st.info(f"📝 Ini adalah Draft V1 (Pertama).")
                
                file_input_prog = st.file_uploader("Upload Laporan Lengkap (PDF)", type=["pdf"])
                link_lap_manual = st.text_input("Atau masukkan Link GDrive (Opsional)", value=data_ta['link_url'] if str(data_ta['link_url']).startswith('http') else "")
                
                bisa_progres = db.cek_limit_harian(st.session_state.nim, "progress")
                if not bisa_progres:
                    st.warning("⏳ Limit harian tercapai!")
                
                if st.form_submit_button("Kirim Progres & Analisis AI", type="primary", disabled=not bisa_progres):
                    file_path_to_save = data_ta['link_url']
                    
                    if file_input_prog is not None:
                        os.makedirs("uploads", exist_ok=True)
                        timestamp = int(time.time())
                        safe_filename = file_input_prog.name.replace(" ", "_")
                        file_path_to_save = os.path.join("uploads", f"{st.session_state.nim}_prog_{timestamp}_{safe_filename}")
                        with open(file_path_to_save, "wb") as f:
                            f.write(file_input_prog.getbuffer())
                    elif link_lap_manual.strip() != "":
                        file_path_to_save = link_lap_manual.strip()
                        
                    if bisa_progres and catatan and file_path_to_save:
                        with st.spinner("AI sedang menganalisis naskah Anda..."):
                            if str(file_path_to_save).startswith('http'):
                                teks_pdf = ai_reviewer.ekstrak_teks_dari_url(file_path_to_save) 
                            else:
                                teks_pdf = ai_reviewer.ekstrak_teks_pdf(file_path_to_save)
                                
                            hasil_review = ai_reviewer.evaluasi_naskah_gemini(teks_pdf, data_ta['jenis_ta'], data_ta['judul'], histori_sebelumnya)
                            
                            db.catat_limit_harian(st.session_state.nim, "progress")
                            db.update_pengajuan_ta(id_ta_aktif, data_ta['judul'], data_ta['jenis_ta'], file_path_to_save)
                            
                            rincian_json = json.dumps(hasil_review.get('rincian_skor', []))
                            perbandingan = hasil_review.get('perbandingan_revisi', '')
                            
                            db.add_logbook_entry(
                                id_ta=id_ta_aktif, nim=st.session_state.nim, 
                                aktivitas=f"Update Progress V{versi_sekarang}", catatan=catatan, link=file_path_to_save, 
                                skor_ai=hasil_review['skor_total'], kesimpulan_ai=hasil_review['kesimpulan'],
                                versi=versi_sekarang, rincian_skor_json=rincian_json, perbandingan_ai=perbandingan
                            )
                            st.session_state.last_ai_review = hasil_review
                            st.rerun()

            # --- GAMIFIKASI: TREN KUALITAS ---
            df_log_gamify = db.get_logbook_by_ta(id_ta_aktif)
            if not df_log_gamify.empty and 'versi' in df_log_gamify.columns:
                df_valid = df_log_gamify[df_log_gamify['skor_ai'].notna()].copy()
                if not df_valid.empty:
                    df_valid['skor_numeric'] = df_valid['skor_ai'].str.split(" ").str[0].astype(float)
                    df_chart = df_valid.sort_values(by='waktu')
                    
                    st.markdown("<br><b>📈 Tren Kualitas Naskah Anda</b>", unsafe_allow_html=True)
                    df_chart['Draft'] = df_chart['versi'].apply(lambda x: f"V{x}")
                    
                    import plotly.express as px
                    fig_mhs = px.line(
                        df_chart, x='Draft', y='skor_numeric', markers=True,
                        labels={'skor_numeric': 'Skor Total', 'Draft': 'Versi Revisi'}
                    )
                    fig_mhs.update_layout(yaxis_range=[0, 4.1], margin=dict(l=0, r=0, t=30, b=0))
                    fig_mhs.add_hline(
                        y=3.0, line_dash="dash", line_color="green",
                        annotation_text="Batas Layak Sidang (3.0)", annotation_position="bottom right"
                    )
                    st.plotly_chart(fig_mhs, use_container_width=True)

            # --- 5. RENDER HASIL EVALUASI PROGRES (MANUSKRIP) ---
            if 'last_ai_review' in st.session_state:
                hasil_review = st.session_state.last_ai_review
                
                st.markdown("<br>", unsafe_allow_html=True)
                st.subheader("🤖 Hasil Evaluasi Kelayakan Progres")
                
                with st.container(border=True):
                    # Bagian 1: Header (Meta & Skor Utama)
                    col_skor, col_meta = st.columns([1, 2])
                    with col_skor:
                        skor_angka = str(hasil_review.get('skor_total', '0')).split(" ")[0]
                        st.metric(label="Skor Total", value=skor_angka, delta="Skala 4.00")
                    
                    with col_meta:
                        st.markdown(f"**Judul:** {hasil_review.get('judul', '')}")
                        kesimpulan_teks = hasil_review.get('kesimpulan', '').upper()
                        st.markdown(f"**KESIMPULAN:** {kesimpulan_teks}")
                    
                    # Saran Judul
                    s_judul_prog = hasil_review.get('saran_judul', '')
                    if s_judul_prog and s_judul_prog.lower() != "judul sudah representatif":
                        st.success(f"💡 **Saran Redaksi Judul (AI):** {s_judul_prog}")

                    perbandingan = hasil_review.get('perbandingan_revisi', '')
                    if perbandingan:
                        st.markdown("---")
                        st.success(f"🚀 **Gamifikasi / Perbandingan Versi:** {perbandingan}")

                    st.markdown("---")
                    st.markdown("##### 📋 Rincian Penilaian per Aspek")
                    
                    # Bagian 2: Render Rincian Aspek
                    if 'rincian_skor' in hasil_review and len(hasil_review['rincian_skor']) > 0:
                        for item in hasil_review['rincian_skor']:
                            with st.container(border=True):
                                col_head, col_body = st.columns([1, 3])
                                with col_head:
                                    st.markdown(f"**{item.get('aspect', '')}**")
                                    skor = item.get('score', 0)
                                    emoji = "🟢" if skor >= 3.5 else "🟡" if skor >= 2.5 else "🔴"
                                    st.markdown(f"### {emoji} {skor}/4")
                                with col_body:
                                    st.info(item.get('justification', '')) 
                    else:
                        st.info("Rincian aspek belum tersedia.")

                    st.markdown("---")
                    
                    # Bagian 3: Rekomendasi
                    st.markdown("##### 💡 Rekomendasi Revisi:")
                    for idx, rek in enumerate(hasil_review.get('rekomendasi', [])):
                        st.info(f"{idx+1}. {rek}")
                        
                    st.markdown("---")
                    
                    # --- BAGIAN TOMBOL AKSI: TUTUP & EXPORT PDF ---
                    col_down1, col_down2 = st.columns(2)
                    
                    with col_down1:
                        try:
                            # Memanggil generator PDF progres
                            path_pdf_progres = ai_reviewer.buat_pdf_hasil(hasil_review)
                            with open(path_pdf_progres, "rb") as f_progres:
                                st.download_button(
                                    label="📥 Simpan Hasil Revisi (PDF)",
                                    data=f_progres,
                                    file_name=f"Evaluasi_Progres_{st.session_state.nim}.pdf",
                                    mime="application/pdf",
                                    use_container_width=True,
                                    type="primary"
                                )
                        except Exception as e:
                            st.error(f"Gagal menyiapkan dokumen PDF: {e}")
                    
                    with col_down2:
                        if st.button("Tutup Panel Evaluasi", use_container_width=True):
                            del st.session_state.last_ai_review
                            st.rerun()

            st.markdown("<br>", unsafe_allow_html=True)
            st.subheader("📜 Logbook & Riwayat Evaluasi")
            df_log = db.get_logbook_by_ta(id_ta_aktif)
            if not df_log.empty: 
                st.dataframe(df_log, use_container_width=True, hide_index=True)
                
    with tab_admin:
        st.subheader("Administrasi")
        data_admin = db.get_administrasi_mhs(st.session_state.nim)
        cs1, cs2 = st.columns(2)
        cs1.metric("Bebas Keuangan", data_admin['stat_keu'])
        cs2.metric("Bebas Akademik", data_admin['stat_akd'])
        with st.form("form_admin", border=True):
            lk = st.text_input("Link SK Bebas Keuangan", value=data_admin['link_keu'])
            la = st.text_input("Link SK Bebas Akademik", value=data_admin['link_akd'])
            if st.form_submit_button("Simpan Dokumen", type="primary"):
                db.simpan_administrasi_mhs(st.session_state.nim, lk, la); st.rerun()

    # ==========================================
    # TAB 3: DISKUSI & KENDALA (MAHASISWA)
    # ==========================================
    with tab_chat:
        st.subheader("💬 Ruang Diskusi dengan Dosen")
        if sudah_disetujui:
            st.caption("Gunakan ruang ini untuk melaporkan kendala teknis atau berdiskusi cepat dengan pembimbing.")
            
            id_ta_aktif = int(ta_disetujui.iloc[0]['id_ta'])
            
            # Mahasiswa melihat tulisan "Dosen Pembimbing"
            render_whatsapp_chat(id_ta_aktif, st.session_state.nim, "Dosen Pembimbing")
            
            pesan_mhs = st.chat_input("Ketik pesan diskusi...", key="chat_input_mhs")
            if pesan_mhs:
                db.send_chat(id_ta_aktif, st.session_state.nim, pesan_mhs)
                st.rerun()
        else:
            st.warning("Fitur diskusi akan terbuka otomatis setelah judul Tugas Akhir Anda disetujui oleh Dosen Pembimbing.")

# Routing
if not st.session_state.logged_in: halaman_auth()
else: halaman_dashboard()