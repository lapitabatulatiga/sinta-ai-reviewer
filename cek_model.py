from google import genai

# Masukkan API Key asli ale di sini
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
client = genai.Client(api_key=API_KEY)

print("Mencari daftar model yang diizinkan untuk akun ini...")
print("=========================================")

# Tarik semua data model dari server Google
daftar_model = client.models.list()

for m in daftar_model:
    # Kitorang filter sedikit agar yang muncul hanya nama model Gemini (biar tidak terlalu panjang)
    if 'gemini' in m.name:
        print(m.name)
        
print("=========================================")