"""CareerMatch AI v0.1 — applicant-facing career learning assistant."""

import hmac
import streamlit as st
from career_engine import (
    build_markdown_report,
    compare_skills,
    generate_career_advice,
)

st.set_page_config(page_title="CareerMatch AI", page_icon="🎯", layout="wide")

SAMPLE_CV = """Saya telah membuat proyek Python untuk chatbot menggunakan Groq LLM.
Saya menggunakan Streamlit untuk dashboard, Git dan GitHub untuk version control,
serta Pytest untuk menguji beberapa fungsi. Saya belajar prompt engineering.
"""

SAMPLE_JOB = """Junior AI Engineer — proyek pembelajaran internal (contoh fiktif).
Membutuhkan Python, SQL, FastAPI, Docker, Git, RAG, dan LLM.
Pengalaman membuat aplikasi Streamlit merupakan nilai tambah.
"""

# Read secrets, never place real values in this repository.
try:
    api_key = st.secrets["GROQ_API_KEY"]
    demo_password = st.secrets["APP_PASSWORD"]
except (KeyError, FileNotFoundError):
    st.error("Secrets belum tersedia. Tambahkan GROQ_API_KEY dan APP_PASSWORD di Streamlit Cloud.")
    st.stop()

if not api_key or not demo_password:
    st.error("Secrets belum lengkap.")
    st.stop()

st.sidebar.title("🎯 CareerMatch AI")
st.sidebar.caption("Your Career Learning Companion")
password = st.sidebar.text_input("Password Demo", type="password")

if not hmac.compare_digest(password, demo_password):
    st.title("🎯 CareerMatch AI")
    st.info("Masukkan Password Demo pada sidebar untuk menggunakan aplikasi.")
    st.stop()

st.sidebar.divider()
st.sidebar.caption("Version 0.1 • Applicant-facing demo")

st.title("🎯 CareerMatch AI")
st.write("Pahami kata kunci keterampilan dalam lowongan dan susun rencana belajar yang relevan.")
st.caption("Bukan penilaian kandidat, prediksi diterima kerja, atau sistem seleksi rekrutmen.")

with st.expander("🔒 Privasi dan batasan analisis", expanded=False):
    st.write(
        "Teks CV dan lowongan akan dikirim ke penyedia API Groq jika kamu menekan Analisis. "
        "Aplikasi demo ini tidak membuat database atau menyimpan laporan secara permanen. "
        "Hapus nama, email, nomor telepon, alamat, dan data sensitif sebelum mengirimkan teks. "
        "Pencocokan versi 0.1 berbasis kata kunci: teks yang tidak menyebut sebuah skill "
        "bukan bukti orang tersebut tidak memilikinya."
    )

if "cv_input" not in st.session_state:
    st.session_state["cv_input"] = ""
if "job_input" not in st.session_state:
    st.session_state["job_input"] = ""
if "analysis_report" not in st.session_state:
    st.session_state["analysis_report"] = None

if st.button("🧪 Isi contoh data fiktif"):
    st.session_state["cv_input"] = SAMPLE_CV
    st.session_state["job_input"] = SAMPLE_JOB
    st.session_state["analysis_report"] = None

with st.form("career_form"):
    left, right = st.columns(2)
    with left:
        st.text_area("CV / pengalaman (teks)", height=260, key="cv_input")
    with right:
        st.text_area("Deskripsi lowongan (teks)", height=260, key="job_input")

    consent = st.checkbox(
        "Saya memahami bahwa teks akan dikirim ke Groq saat dianalisis, "
        "dan saya sudah menghapus informasi pribadi/sensitif."
    )
    submit = st.form_submit_button("✨ Analisis dan Buat Rencana Belajar", type="primary")

if submit:
    st.session_state["analysis_report"] = None
    cv_text = st.session_state["cv_input"].strip()
    job_text = st.session_state["job_input"].strip()

    if not cv_text or not job_text:
        st.warning("Isi kedua kolom dahulu.")
    elif len(cv_text) > 6000 or len(job_text) > 6000:
        st.warning("Maksimal 6.000 karakter untuk setiap kolom pada versi demo ini.")
    elif not consent:
        st.warning("Centang persetujuan pengiriman teks terlebih dahulu.")
    else:
        comparison = compare_skills(cv_text, job_text)
        advice = None
        with st.spinner("Menganalisis kata kunci dan meminta saran belajar dari AI..."):
            try:
                advice = generate_career_advice(api_key, cv_text, job_text, comparison)
            except Exception as error:
                st.warning(
                    "Saran Groq AI belum tersedia (" + type(error).__name__ + "). "
                    "Hasil pencocokan kata kunci tetap bisa dilihat."
                )

        st.session_state["analysis_report"] = {
            "comparison": comparison,
            "advice": advice,
        }

report = st.session_state["analysis_report"]
if report:
    comparison = report["comparison"]
    advice = report["advice"]

    st.divider()
    st.subheader("🔍 Hasil Pencocokan Kata Kunci")
    total = len(comparison["job_skills"])
    matched = len(comparison["matched"])
    a, b = st.columns(2)
    a.metric("Skill teknis terdeteksi di lowongan", total)
    b.metric("Skill disebut dalam kedua teks", matched)

    if total == 0:
        st.info("Belum ditemukan kata kunci teknis dari daftar versi 0.1. Jangan tafsirkan sebagai tidak ada persyaratan.")
    else:
        col1, col2 = st.columns(2)
        with col1:
            st.success("✅ Disebut di CV dan lowongan")
            for skill in comparison["matched"]:
                st.write("•", skill)
            if not comparison["matched"]:
                st.caption("Tidak ada kecocokan kata kunci dari daftar saat ini.")
        with col2:
            st.info("📚 Disebut di lowongan, belum terlihat di CV")
            for skill in comparison["not_evidenced"]:
                st.write("•", skill)
            if not comparison["not_evidenced"]:
                st.caption("Tidak ada celah kata kunci yang terdeteksi.")

    if advice:
        st.divider()
        st.subheader("🤖 Saran Pengembangan dari Groq AI")
        st.write(advice["ringkasan"])
        st.markdown("**Perbaikan CV (tanpa mengarang pengalaman)**")
        for item in advice["saran_cv"]:
            st.write("•", item)
        st.markdown("**Rencana belajar**")
        for index, step in enumerate(advice["rencana_belajar"], start=1):
            st.markdown(f"**{index}. {step['topik']}**")
            st.write(step["langkah"])
        st.caption(advice["catatan"])

    st.download_button(
        "⬇️ Download Laporan (.md)",
        data=build_markdown_report(comparison, advice),
        file_name="careermatch_ai_report.md",
        mime="text/markdown",
    )
    st.caption("Laporan unduhan tidak menyertakan teks CV atau lowongan asli.")

st.divider()
st.caption("CareerMatch AI v0.1 • Python + Streamlit + Groq • Educational portfolio project")
