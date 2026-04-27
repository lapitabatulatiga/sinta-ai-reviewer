from google import genai
import os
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

if not GOOGLE_API_KEY:
    print("WARNING: API Key tidak terbaca dari file .env!")

print("Mencari daftar model yang diizinkan untuk akun ini...")
print("=========================================")

# Tarik semua data model dari server Google
client = genai.Client(api_key=GOOGLE_API_KEY)
print("API Client : ", client)
daftar_model = client.models.list()

for m in daftar_model:
    # Kitorang filter sedikit agar yang muncul hanya nama model Gemini (biar tidak terlalu panjang)
    if 'gemini' in m.name:
        print(m.name)
        
print("=========================================")