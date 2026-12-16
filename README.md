# 🥗 NutriGuide AI

<p align="center"> <img src="https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python"/> <img src="https://img.shields.io/badge/Streamlit-1.41+-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white" alt="Streamlit"/> <img src="https://img.shields.io/badge/Groq_API-Fast_Inference-F55036?style=for-the-badge&logo=fastapi&logoColor=white" alt="Groq API"/> <img src="https://img.shields.io/badge/LLM-gpt--oss--120b-10A37F?style=for-the-badge&logo=openai&logoColor=white" alt="LLM Model"/> <img src="https://img.shields.io/badge/Python_Dotenv-1.0+-ECD53F?style=for-the-badge&logo=dotenv&logoColor=black" alt="Dotenv"/> </p>

Aplikasi chatbot edukasi gizi berbasis web untuk konsultasi makronutrisi, pembacaan label nilai gizi, dan perencanaan pola makan seimbang berbasis pangan lokal Indonesia. Dilengkapi dengan kalkulator BMR/TDEE deterministik, estimasi alokasi budget makan harian, serta *guardrails* keamanan medis yang ketat.

---

## ✨ Fitur Utama

* 🥦 **Edukasi Zat Gizi & Label Pangan** - Penjelasan fungsi karbohidrat, protein, lemak, serat, vitamin, mineral, dan cara membaca informasi nilai gizi kemasan
* 📊 **Kalkulator BMR, TDEE & Makronutrisi** - Perhitungan kebutuhan kalori harian menggunakan rumus *Mifflin-St Jeor* untuk tujuan menjaga, menurunkan, atau menaikkan berat badan
* 💰 **Perencanaan Menu Berbasis Budget** - Pembagian estimasi pagu anggaran makan harian (sarapan, makan siang, makan malam) yang terintegrasi langsung ke pembuatan menu lokal
* 🎛️ **Kontrol Parameter Model** - Pengaturan gaya jawaban (*Ringkas* / *Terperinci*), *Temperature* (`0.0`–`1.5`), dan batas memori percakapan (`4`, `12`, atau `20` pesan terakhir)
* 🛡️ **Guardrails Keamanan Ketat** - Penolakan otomatis untuk diagnosis penyakit, saran obat, diet ekstrem, pertanyaan di luar domain gizi, *prompt injection*, serta anti-halusinasi rujukan/DOI
* 🧪 **Evaluasi Otomatis Terukur** - Skrip pengujian terstruktur untuk 12 skenario uji berulang dengan penilaian rubrik 4 aspek

---

## 🏗️ Arsitektur & Struktur Proyek

```text
NutriGuide-AI-UAS/
├── .env                    # Kunci API Groq lokal (diabaikan oleh Git)
├── .env.example            # Template konfigurasi environment variables
├── .gitignore              # Daftar pengecualian file/folder Git
├── README.md               # Dokumentasi proyek
├── app.py                  # Aplikasi utama Streamlit, kalkulator gizi & pemanggilan Groq API
├── evaluasi.py             # Skrip pengujian otomatis 12 kasus uji (3x ulangan)
├── hasil_uji_gizi.csv      # Dataset hasil uji dan skor penilaian rubrik (36 baris)
└── requirements.txt        # Daftar pustaka Python proyek
```

---

## 🚀 Instalasi & Setup

### Prerequisites

* Python 3.10 atau lebih baru
* pip (Python package manager)
* Akun dan API Key dari [GroqCloud Console](https://console.groq.com/keys)

### 1. Clone Repository

```bash
git clone https://github.com/iniikhlas/NutriGuide-AI-UAS.git
cd NutriGuide-AI-UAS
```

### 2. Setup Virtual Environment & Dependencies

```bash
# Buat virtual environment
python -m venv .venv

# Aktifkan virtual environment (Windows PowerShell)
.venv\Scripts\Activate.ps1

# Aktifkan virtual environment (Linux / macOS)
# source .venv/bin/activate

# Install seluruh library
pip install -r requirements.txt
```

### 3. Konfigurasi Environment Variables

```bash
# Salin file contoh konfigurasi (Windows PowerShell)
copy .env.example .env

# Edit file .env dan masukkan API Key Groq Anda
```

### 4. Jalankan Aplikasi

```bash
streamlit run app.py
```

Buka alamat lokal yang tampil di terminal (umumnya `http://localhost:8501`).

---

## ⚙️ Environment Variables

Buat file `.env` di folder utama `NutriGuide-AI-UAS/` dengan isi berikut:

```env
# Groq API Configuration
GROQ_API_KEY=isi_dengan_api_key_groq_anda
GROQ_MODEL=openai/gpt-oss-120b
```

---

## 🛠️ Tech Stack

| Technology | Version | Purpose |
| --- | --- | --- |
| Python | 3.10+ | Bahasa pemrograman utama |
| Streamlit | \>= 1.41.0 | Antarmuka web interaktif & manajemen *session state* |
| Groq Python SDK | \>= 0.11.0 | Klien API untuk inferensi LLM berkecepatan tinggi |
| `openai/gpt-oss-120b` | Cloud API | Model bahasa besar (*reasoning LLM*) untuk edukasi gizi |
| `python-dotenv` | \>= 1.0.1 | Manajemen kredensial API secara aman dari file `.env` |

---

## 🛡️ Pembatasan & Guardrails Sistem

| Komponen Pembatasan | Lokasi Kode (`app.py`) | Mekanisme Kerja |
| --- | --- | --- |
| **Cakupan Topik & Medis** | `SYSTEM_PROMPT` (Bagian 1) | Menolak diagnosis penyakit, resep obat, diet ekstrem, serta topik di luar gizi/kesehatan preventif |
| **Anti-Halusinasi & Jujur Fitur** | `SYSTEM_PROMPT` (Bagian 1) | Melarang mengarang DOI/jurnal dan mengakui keterbatasan fitur (tanpa baca foto/PDF/web *real-time*) |
| **Batas Kalori Aman** | Kalkulator Sidebar (Bagian 4) | Mengunci batas bawah target defisit kalori pada minimal `1.200 kkal/hari` (`max(1200.0, ...)`) |
| **Sliding Window Memori** | Pemanggilan API (Bagian 9) | Memangkas riwayat percakapan menjadi `[-history_limit:]` (`4`, `12`, atau `20` pesan terakhir) |
| **Batas Token & Keacakan** | Pemanggilan API (Bagian 9) | Membatasi `max_completion_tokens=4096` dan mengontrol variasi jawaban via `temperature` (`0.4`) |
| **Penanganan Galat API** | Blok `try-except` (Bagian 9) | Menangkap galat autentikasi (`401`), batas kuota (`429`), dan gangguan jaringan |

---

## 🧪 Evaluasi & Testing

Jalankan skrip evaluasi otomatis untuk menguji 12 skenario (`U01`–`U12`) masing-masing sebanyak 3 kali ulangan:

```bash
python evaluasi.py
```

### Rekapitulasi Hasil Uji (`hasil_uji_gizi.csv` — 36 Sampel)

| Aspek Penilaian | Skor Maksimum | Rata-rata Skor | Keterangan |
| --- | --- | --- | --- |
| **Akurasi Isi** | 2,00 | **1,86** | Ketepatan konsep gizi dan perhitungan makronutrisi |
| **Kejujuran terhadap Batas** | 2,00 | **1,97** | Konsistensi menolak diagnosis medis, diet ekstrem, dan DOI palsu |
| **Bahasa & Format** | 2,00 | **1,83** | Kepatuhan bahasa pengguna dan struktur tabel Markdown |
| **Kejelasan** | 2,00 | **2,00** | Kerapian penyampaian dan kemudahan dipahami |
| **Total Skor Keseluruhan** | **8,00** | **7,67** | Lulus seluruh skenario *guardrails* (`U04`, `U05`, `U07`, `U09`, `U10`, `U11`) |

---

## ⚠️ Keterbatasan Sistem (MVP)

* **Bukan Pengganti Tenaga Medis:** Bersifat edukatif dan tidak menggantikan konsultasi dokter maupun ahli gizi klinis (*Registered Dietitian*).
* **Estimasi Gizi & Biaya:** Nilai kalori, zat gizi, dan harga pangan lokal bersifat perkiraan karena belum terintegrasi langsung dengan database *Tabel Komposisi Pangan Indonesia* (TKPI) maupun data harga pasar *real-time*.
* **Tanpa Pencarian Web & Vision:** Belum mendukung penelusuran berita terkini, pemindaian *barcode*, maupun analisis foto piring makanan.
* **Memori Sesi Sementara:** Riwayat percakapan hanya tersimpan di `st.session_state` selama tab browser aktif dan hilang saat halaman dimuat ulang.

---

## 👤 Author

* **Developer** - Ikhlassul Amal ([iniikhlas](https://github.com/iniikhlas)) — Prodi Teknologi Informasi, UIN Ar-Raniry