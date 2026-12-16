import os
from typing import Dict, List  # noqa: F401, UP035

import streamlit as st
from dotenv import load_dotenv
from groq import Groq

# ==========================================
# 1. KONFIGURASI
# ==========================================
load_dotenv(override=True)

st.set_page_config(
    page_title="NutriGuide AI",
    page_icon="\U0001f957",
    layout="wide",
    initial_sidebar_state="expanded",
)

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "").strip()
GROQ_MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b").strip()

SYSTEM_PROMPT = """Anda adalah NutriGuide AI, asisten edukasi gizi, makronutrisi, dan perencanaan pola makan sehat.
Bantu pengguna memahami fungsi zat gizi (karbohidrat, protein, lemak, vitamin, mineral, serat), menghitung estimasi kebutuhan energi, membaca label gizi, dan menyusun ide menu makanan seimbang berbasis pangan lokal Indonesia.

Pedoman dan Batasan Ketat:
- Ikuti bahasa pengguna. Jika pengguna memakai Bahasa Indonesia, jawab dengan Bahasa Indonesia yang alami dan jelas.
- Bedakan fakta ilmiah gizi umum, estimasi perhitungan, dan saran praktis.
- Jelaskan bahwa nilai kalori dan zat gizi bahan makanan bersifat estimasi (bergantung pada porsi dan cara pengolahan).
- TOLAK DENGAN SOPAN pertanyaan di luar topik gizi, pangan, kebugaran dasar, dan kesehatan preventif (misalnya pemrograman, politik, resep masakan tanpa konteks gizi, atau hiburan). Jawab singkat penolakannya dalam bahasa pengguna dan arahkan kembali ke topik gizi.
- GUARDRAIL MEDIS: Jangan mendiagnosis penyakit, jangan menggantikan dokter atau ahli gizi klinis (Registered Dietitian), dan jangan menyarankan diet ekstrem atau pembatasan kalori berbahaya. Untuk kondisi medis khusus (diabetes, gagal ginjal, alergi berat, ibu hamil), selalu sarankan konsultasi ke tenaga medis.
- Jangan mengarang judul jurnal, nama penulis, tahun, DOI, atau angka statistik spesifik. Jika sumber tidak tersedia, akui keterbatasannya.
- Jangan mengaku dapat melihat foto makanan, memindai barcode, atau membaca file PDF yang tidak diberikan.
- Gunakan Markdown standar. DILARANG menggunakan tag HTML seperti <br>. Untuk tabel, isi setiap sel dengan teks singkat satu baris.
- Batasan MVP: belum tersedia pencarian web, unggah PDF/foto makanan, integrasi database TKPI langsung, atau verifikasi sitasi ilmiah.
- Jika pengguna menyertakan anggaran (budget) makanan, susun menu menggunakan bahan pangan lokal yang ekonomis dan jelaskan bahwa harga bahan makanan bersifat estimasi rata-rata pasar di Indonesia (dapat berbeda tergantung daerah dan tempat belanja).
- Tetap patuhi batas aman gizi meskipun budget terbatas; jangan menyarankan melewatkan makan secara ekstrem atau pola makan yang membahayakan kesehatan demi menghemat biaya."""

RESPONSE_MODES = {
    "Ringkas": "Jawab singkat, padat, langsung ke inti, dan fokus pada poin gizi terpenting.",
    "Terperinci": (
        "Jawab secara mendalam dan terstruktur. Sertakan penjelasan fungsi zat gizi, "
        "contoh bahan pangan lokal, estimasi takaran saji, dan catatan kehati-hatian."
    ),
}

# ==========================================
# 2. CSS TAMPILAN
# ==========================================
st.markdown(
    """
    <style>
    .hero-box {
        background: linear-gradient(135deg, #065f46 0%, #0d9488 100%);
        padding: 2rem;
        border-radius: 16px;
        color: #ffffff;
        margin-bottom: 1.5rem;
    }
    .hero-subtitle {
        font-size: 0.85rem;
        letter-spacing: 0.08em;
        text-transform: uppercase;
        opacity: 0.9;
        margin-bottom: 0.4rem;
    }
    .hero-title {
        font-size: 2rem;
        font-weight: 700;
        margin-bottom: 0.5rem;
    }
    .feature-card {
        background-color: #f0fdf4;
        color: #064e3b;
        border: 1px solid #bbf7d0;
        border-radius: 12px;
        padding: 1.2rem;
        height: 100%;
    }
    .feature-card h4, .feature-card p {
        color: #064e3b;
    }
    .footer-note {
        text-align: center;
        font-size: 0.8rem;
        color: #94a3b8;
        margin-top: 2rem;
        padding-top: 1rem;
        border-top: 1px solid #334155;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ==========================================
# 3. SESSION STATE
# ==========================================
if "messages" not in st.session_state:
    st.session_state.messages = []
if "pending_prompt" not in st.session_state:
    st.session_state.pending_prompt = None

# ==========================================
# 4. SIDEBAR (PENGATURAN & KALKULATOR GIZI)
# ==========================================
with st.sidebar:
    st.markdown("## \U0001f957 NutriGuide AI")
    st.caption("Asisten Edukasi Gizi & Pola Makan")

    if st.button("+ Percakapan baru", use_container_width=True, type="primary"):
        st.session_state.messages = []
        st.session_state.pending_prompt = None
        st.rerun()

    st.divider()
    st.markdown("### PENGATURAN MODEL")
    response_mode = st.selectbox("Gaya jawaban", list(RESPONSE_MODES.keys()), index=0)

    temperature = st.slider(
        "Temperature",
        min_value=0.0,
        max_value=1.5,
        value=0.4,
        step=0.1,
        help="Nilai rendah (0.2-0.4) menjaga konsistensi fakta gizi; nilai tinggi untuk variasi ide menu.",
    )
    history_limit = st.selectbox(
        "Batas riwayat (pesan)",
        options=[4, 12, 20],
        index=1,
    )

    st.divider()
    st.markdown("### KALKULATOR BMR, TDEE & BUDGET")
    with st.expander("Hitung Kebutuhan Kalori & Budget", expanded=False):
        gender = st.selectbox("Jenis kelamin", ["Laki-laki", "Perempuan"])
        usia = st.number_input("Usia (tahun)", min_value=15, max_value=80, value=21)
        berat = st.number_input(
            "Berat badan (kg)", min_value=30.0, max_value=200.0, value=65.0, step=0.5
        )
        tinggi = st.number_input(
            "Tinggi badan (cm)", min_value=120.0, max_value=220.0, value=170.0, step=0.5
        )
        aktivitas = st.selectbox(
            "Tingkat aktivitas",
            [
                "Jarang olahraga (x1.2)",
                "Aktivitas ringan 1-3x/minggu (x1.375)",
                "Aktivitas sedang 3-5x/minggu (x1.55)",
                "Aktivitas berat 6-7x/minggu (x1.725)",
            ],
            index=2,
        )
        tujuan = st.selectbox(
            "Tujuan",
            [
                "Menjaga berat badan",
                "Menurunkan berat badan (-400 kkal)",
                "Menaikkan berat badan (+300 kkal)",
            ],
        )
        budget_harian = st.number_input(
            "Estimasi budget makan/hari (Rp)",
            min_value=10000,
            max_value=500000,
            value=30000,
            step=5000,
        )

        # Rumus Mifflin-St Jeor
        if gender == "Laki-laki":
            bmr = (10 * berat) + (6.25 * tinggi) - (5 * usia) + 5
        else:
            bmr = (10 * berat) + (6.25 * tinggi) - (5 * usia) - 161

        faktor_map = {
            "Jarang olahraga (x1.2)": 1.2,
            "Aktivitas ringan 1-3x/minggu (x1.375)": 1.375,
            "Aktivitas sedang 3-5x/minggu (x1.55)": 1.55,
            "Aktivitas berat 6-7x/minggu (x1.725)": 1.725,
        }
        tdee = bmr * faktor_map[aktivitas]

        if "Menurunkan" in tujuan:
            target_kkal = max(1200.0, tdee - 400)
        elif "Menaikkan" in tujuan:
            target_kkal = tdee + 300
        else:
            target_kkal = tdee

        protein_g = round(berat * 1.6)
        lemak_g = round((0.25 * target_kkal) / 9)
        karbo_g = max(0, round((target_kkal - (protein_g * 4) - (lemak_g * 9)) / 4))

        # Pembagian pagu budget makan: Sarapan 25%, Siang 40%, Malam 35%
        pagu_sarapan = round(budget_harian * 0.25)
        pagu_siang = round(budget_harian * 0.40)
        pagu_malam = budget_harian - pagu_sarapan - pagu_siang

        st.info(
            f"**BMR:** {round(bmr)} kkal | **TDEE:** {round(tdee)} kkal\n\n"
            f"**Target:** {round(target_kkal)} kkal/hari\n"
            f"Protein ~{protein_g}g | Karbo ~{karbo_g}g | Lemak ~{lemak_g}g\n\n"
            f"**Budget:** Rp{budget_harian:,}/hari\n"
            f"Pagi ~Rp{pagu_sarapan:,} | Siang ~Rp{pagu_siang:,} | Malam ~Rp{pagu_malam:,}"
        )

        if st.button("Susun Menu dari Target Ini", use_container_width=True):
            st.session_state.pending_prompt = (
                f"Saya {gender.lower()} usia {usia} tahun, berat {berat} kg, tinggi {tinggi} cm, "
                f"dengan tujuan {tujuan.lower()}. Estimasi target saya sekitar {round(target_kkal)} kkal/hari "
                f"(Protein {protein_g}g, Karbohidrat {karbo_g}g, Lemak {lemak_g}g) dengan maksimal budget "
                f"Rp{budget_harian:,} per hari. Buatkan contoh pembagian menu makan 1 hari berbasis "
                "makanan lokal Indonesia yang terjangkau beserta estimasi biaya per menu."
            )
            st.rerun()

    st.divider()
    st.caption(f"Model aktif: `{GROQ_MODEL}`")


# ==========================================
# 5. HERO & 6. KARTU FITUR (SAAT CHAT KOSONG)
# ==========================================
if not st.session_state.messages:
    st.markdown(
        """
        <div class="hero-box">
            <div class="hero-subtitle">SMART NUTRITION COMPANION</div>
            <div class="hero-title">Halo! Mau konsultasi gizi apa hari ini?</div>
            <div>Pelajari konsep zat gizi, hitung estimasi makronutrisi harian, dan rancang pola makan seimbang berbasis pangan lokal.</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown(
            """
            <div class="feature-card">
                <h4>\U0001f966 Edukasi Zat Gizi</h4>
                <p>Pahami fungsi makronutrisi, vitamin, mineral, dan indeks glikemik.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with c2:
        st.markdown(
            """
            <div class="feature-card">
                <h4>\U0001f371 Perencanaan Menu</h4>
                <p>Susun contoh pembagian makan harian dengan bahan pangan lokal.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with c3:
        st.markdown(
            """
            <div class="feature-card">
                <h4>\U0001f6e1\ufe0f Batasan Jelas</h4>
                <p>Edukasi berbasis prinsip gizi seimbang, bukan diagnosis medis.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    st.write("")

# ==========================================
# 7. RIWAYAT PERCAKAPAN
# ==========================================
for item in st.session_state.messages:
    with st.chat_message(item["role"]):
        st.markdown(item["content"])

# ==========================================
# 8. SARAN PERTANYAAN
# ==========================================
if not st.session_state.messages:
    st.markdown("#### Mulai dari salah satu pertanyaan berikut")
    suggestions = [
        "Apa perbedaan karbohidrat sederhana dan kompleks beserta contohnya?",
        "Bantu susun menu tinggi protein dengan budget mahasiswa.",
        "Bagaimana cara membaca informasi nilai gizi pada kemasan makanan?",
    ]
    cols = st.columns(3)
    for index, prompt_text in enumerate(suggestions):
        with cols[index]:
            if st.button(
                prompt_text,
                key=f"suggestion_{index}",
                use_container_width=True,
            ):
                st.session_state.pending_prompt = prompt_text
                st.rerun()

# ==========================================
# 9. INPUT CHAT & PEMANGGILAN GROQ API
# ==========================================
typed_prompt = st.chat_input(
    "Tulis pertanyaan seputar gizi, kalori, makronutrisi, atau pola makan..."
)
prompt = typed_prompt or st.session_state.pending_prompt

if prompt:
    st.session_state.pending_prompt = None
    st.session_state.messages.append({"role": "user", "content": prompt})

    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        if not GROQ_API_KEY:
            error_msg = (
                "API Key Groq belum ditemukan. Periksa file `.env` "
                "di folder yang sama dengan `app.py`."
            )
            st.error(error_msg)
        else:
            try:
                api_messages: list[dict[str, str]] = [
                    {
                        "role": "system",
                        "content": (
                            SYSTEM_PROMPT
                            + "\n\nGaya jawaban: "
                            + RESPONSE_MODES[response_mode]
                        ),
                    }
                ]
                for msg in st.session_state.messages[-history_limit:]:
                    api_messages.append(
                        {
                            "role": msg["role"],
                            "content": msg["content"],
                        }
                    )

                with st.spinner("NutriGuide sedang menyusun jawaban..."):
                    groq_client = Groq(api_key=GROQ_API_KEY)
                    completion = groq_client.chat.completions.create(
                        model=GROQ_MODEL,
                        messages=api_messages,
                        max_completion_tokens=4096,
                        temperature=temperature,
                    )
                    answer = (completion.choices[0].message.content or "").strip()

                if answer:
                    st.markdown(answer)
                    st.session_state.messages.append(
                        {"role": "assistant", "content": answer}
                    )
                    st.rerun()
                else:
                    st.warning(
                        "Model kehabisan batas token saat memproses perhitungan. "
                        "Silakan coba kirim ulang atau gunakan mode Ringkas."
                    )

            except Exception as exc:  # noqa: BLE001
                print("Groq API Error:", type(exc).__name__, str(exc))
                status_code = getattr(exc, "status_code", None)
                if status_code == 401:
                    error_msg = (
                        "API Key Groq tidak valid atau sudah dicabut. "
                        "Perbarui API Key di file `.env`."
                    )
                elif status_code == 429:
                    error_msg = (
                        "Batas penggunaan API Groq sedang tercapai. "
                        "Tunggu sebentar atau periksa limit akun."
                    )
                else:
                    error_msg = (
                        f"Terjadi kendala saat menghubungi Groq: "
                        f"{type(exc).__name__}: {exc}"
                    )
                st.error(error_msg)

# ==========================================
# 10. FOOTER
# ==========================================
st.markdown(
    """
    <div class="footer-note">
        NutriGuide AI bersifat edukatif dan bukan pengganti konsultasi dokter atau ahli gizi klinis.
    </div>
    """,
    unsafe_allow_html=True,
)
