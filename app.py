import os
import re
from google import genai
from PIL import Image
import streamlit as st
from supabase import Client, create_client

st.set_page_config(
    page_title="PRAKTIKA — Laboratorium Virtual AI",
    page_icon="🌿",
    layout="wide",
)

# Tema Beige/Krim Menenangkan & Animasi Tombol
st.markdown(
    """
<style>
    .stApp {
        background-color: #F7F3EB;
        color: #3D352E;
        font-family: 'Segoe UI', sans-serif;
    }
    [data-testid="stSidebar"] {
        background-color: #EFE8D8;
        border-right: 1px solid #DFD5C0;
    }
    .card-beige {
        background-color: #FFFDF9;
        padding: 24px;
        border-radius: 16px;
        border: 1px solid #E5DCCB;
        box-shadow: 0 4px 14px rgba(61, 53, 46, 0.05);
        margin-bottom: 16px;
    }
    div.stButton > button, div.stDownloadButton > button {
        background-color: #8C7A6B;
        color: #FFFDF9;
        border: none;
        border-radius: 10px;
        padding: 10px 22px;
        font-weight: 600;
        transition: all 0.28s cubic-bezier(0.25, 0.8, 0.25, 1);
        box-shadow: 0 3px 8px rgba(140, 122, 107, 0.25);
    }
    div.stButton > button:hover, div.stDownloadButton > button:hover {
        background-color: #6E5D4F;
        color: #FFFFFF;
        transform: translateY(-3px) scale(1.02);
        box-shadow: 0 7px 16px rgba(110, 93, 79, 0.35);
    }
    div.stButton > button:active {
        transform: translateY(0px) scale(0.98);
    }
    .stTextInput > div > div > input {
        background-color: #FFFDF9;
        border: 1px solid #D6CBB8;
        border-radius: 8px;
        color: #3D352E;
    }
</style>
""",
    unsafe_allow_html=True,
)

SUPABASE_URL = st.secrets.get("SUPABASE_URL", "")
SUPABASE_KEY = st.secrets.get("SUPABASE_KEY", "")
GEMINI_API_KEY = st.secrets.get("GEMINI_API_KEY", "")

if not (SUPABASE_URL and SUPABASE_KEY and GEMINI_API_KEY):
  st.error(
      "⚠️ Harap isi SUPABASE_URL, SUPABASE_KEY, dan GEMINI_API_KEY di menu Settings -> Secrets Streamlit."
  )
  st.stop()

supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)
gemini_client = genai.Client(api_key=GEMINI_API_KEY)

if "user" not in st.session_state:
  st.session_state.user = None
def halaman_autentikasi():
  st.markdown(
      "<h1 style='text-align:center; color:#4A3F35;'>🌿 PRAKTIKA</h1>",
      unsafe_allow_html=True,
  )
  st.markdown(
      "<p style='text-align:center; color:#6E5D4F; font-size:17px;'>Platform Rekayasa Aplikasi Praktikum Berbasis Visi Komputer & Kecerdasan Artifisial</p>",
      unsafe_allow_html=True,
  )

  col_kiri, col_tengah, col_kanan = st.columns([1, 1.4, 1])

  with col_tengah:
    st.markdown("<div class='card-beige'>", unsafe_allow_html=True)
    tab_login, tab_daftar, tab_reset = st.tabs(
        ["🔑 Masuk (Login)", "📝 Daftar Akun", "✉️ Lupa Password"]
    )

    with tab_login:
      login_email = st.text_input("Email Terdaftar", key="login_email")
      login_pw = st.text_input("Password", type="password", key="login_pw")

      if st.button("Masuk Sekarang", use_container_width=True):
        try:
          res = supabase.auth.sign_in_with_password(
              {"email": login_email.strip(), "password": login_pw}
          )
          st.session_state.user = res.user
          st.success("Berhasil masuk!")
          st.rerun()
        except Exception:
          st.error("Gagal masuk. Periksa kembali email dan password Anda.")

      st.markdown(
          "<p style='text-align:center; margin:10px 0; color:#8C7A6B;'>— atau —</p>",
          unsafe_allow_html=True,
      )
      try:
        oauth = supabase.auth.sign_in_with_oauth({"provider": "google"})
        st.link_button(
            "🌐 Lanjutkan dengan Akun Google",
            oauth.url,
            use_container_width=True,
        )
      except Exception:
        st.caption(
            "Login Google aktif setelah Google Provider diatur di Supabase."
        )

    with tab_daftar:
      reg_username = st.text_input("Buat Username", key="reg_user")
      reg_email = st.text_input("Alamat Email", key="reg_email")
      reg_pw = st.text_input(
          "Buat Password (min. 6 karakter)", type="password", key="reg_pw"
      )

      if st.button("Daftar Akun Baru", use_container_width=True):
        if len(reg_pw) < 6 or not reg_email or not reg_username:
          st.warning(
              "Isi username, email, dan password minimal 6 karakter."
          )
        else:
          try:
            supabase.auth.sign_up({
                "email": reg_email.strip(),
                "password": reg_pw,
                "options": {"data": {"username": reg_username.strip()}},
            })
            st.success(
                "✅ Akun berhasil dibuat! Silakan pindah ke tab Masuk (Login)."
            )
          except Exception as e:
            st.error(f"Gagal mendaftar: {e}")

    with tab_reset:
      st.write(
          "Masukkan email Anda untuk menerima tautan pengaturan ulang password."
      )
      reset_email = st.text_input(
          "Email Terdaftar", key="reset_email_input"
      )
      if st.button("Kirim Link Reset Password", use_container_width=True):
        if not reset_email:
          st.warning("Masukkan email Anda terlebih dahulu.")
        else:
          try:
            supabase.auth.reset_password_for_email(reset_email.strip())
            st.success(
                "📩 Link reset password telah dikirim ke email Anda!"
            )
          except Exception as e:
            st.error(f"Gagal mengirim email: {e}")

    st.markdown("</div>", unsafe_allow_html=True)
def halaman_utama():
  user = st.session_state.user
  username = user.user_metadata.get("username", user.email.split("@"))

  with st.sidebar:
    st.markdown(f"### 👋 Halo, {username}!")
    st.caption(f"Email: {user.email}")
    if st.button("🚪 Keluar (Logout)", use_container_width=True):
      supabase.auth.sign_out()
      st.session_state.user = None
      st.rerun()

    st.divider()
    st.subheader("📚 Riwayat Praktikum")
    try:
      data_riwayat = (
          supabase.table("riwayat_praktikum")
          .select("*")
          .eq("user_id", user.id)
          .order("created_at", desc=True)
          .execute()
      )
      if data_riwayat.data:
        for item in data_riwayat.data:
          if st.button(
              f"🧪 {item['judul'][:26]}...",
              key=item["id"],
              use_container_width=True,
          ):
            st.session_state.simulasi_aktif = item
      else:
        st.caption("Belum ada praktikum tersimpan.")
    except Exception:
      st.caption("Memuat riwayat...")

  st.title("🌿 Meja Laboratorium Virtual PRAKTIKA")
  st.write(
      "Unggah foto Lembar Kerja Peserta Didik (LKPD) atau soal praktikum SMA untuk merakit simulasi interaktif."
  )

  uploaded_file = st.file_uploader(
      "Pilih atau foto dokumen praktikum (JPG, JPEG, PNG)",
      type=["jpg", "jpeg", "png"],
  )

  if uploaded_file is not None:
    image = Image.open(uploaded_file)
    col1, col2 = st.columns([1, 2])

    with col1:
      st.markdown("<div class='card-beige'>", unsafe_allow_html=True)
      st.image(image, caption="Dokumen LKPD", use_container_width=True)
      proses = st.button(
          "✨ Bangun & Simpan Simulasi", use_container_width=True
      )
      st.markdown("</div>", unsafe_allow_html=True)

    with col2:
      if proses:
        with st.spinner(
            "Gemini AI sedang menganalisis rumus sains dan merakit laboratorium..."
        ):
          prompt = """
                    Kamu adalah insinyur perangkat lunak pendidikan dan guru sains SMA ahli. Analisis gambar praktikum ini.
                    Berikan 3 bagian output dengan tag persis berikut:
                    <JUDUL>(Judul singkat praktikum, maks 5 kata)</JUDUL>
                    <PENJELASAN>(Tujuan, alat & bahan, rumus sains, serta langkah percobaan dalam bahasa Indonesia)</PENJELASAN>
                    <KODE_SIMULASI>(SATU file kode HTML5 lengkap mandiri dengan CSS dan JS menggunakan <canvas> atau <svg>, lengkap dengan slider pengatur variabel dan perhitungan rumus sains nyata secara real-time. Gunakan latar belakang lembut #FFFDF9)</KODE_SIMULASI>
                    """
          try:
            resp = gemini_client.models.generate_content(
                model="gemini-2.5-flash", contents=
            )
            hasil = resp.text
            judul = re.search(r"<JUDUL>(.*?)</JUDUL>", hasil, re.DOTALL)
            penj = re.search(
                r"<PENJELASAN>(.*?)</PENJELASAN>", hasil, re.DOTALL
            )
            kode = re.search(
                r"<KODE_SIMULASI>(.*?)</KODE_SIMULASI>", hasil, re.DOTALL
            )

            if judul and penj and kode:
              judul_txt = judul.group(1).strip()
              penj_txt = penj.group(1).strip()
              kode_txt = (
                  kode.group(1)
                  .replace("```html", "")
                  .replace("```", "")
                  .strip()
              )

              supabase.table("riwayat_praktikum").insert({
                  "user_id": user.id,
                  "email": user.email,
                  "judul": judul_txt,
                  "penjelasan": penj_txt,
                  "kode_html": kode_txt,
              }).execute()

              st.session_state.simulasi_aktif = {
                  "judul": judul_txt,
                  "penjelasan": penj_txt,
                  "kode_html": kode_txt,
              }
              st.rerun()
            else:
              st.warning(
                  "Gagal memformat simulasi. Coba unggah foto yang lebih jelas dan klik ulang."
              )
          except Exception as e:
            st.error(f"Terjadi kendala pemrosesan: {e}")

  if "simulasi_aktif" in st.session_state:
    sim = st.session_state.simulasi_aktif
    st.markdown("<div class='card-beige'>", unsafe_allow_html=True)
    st.subheader(f"🔬 {sim['judul']}")
    st.components.v1.html(sim["kode_html"], height=540, scrolling=True)
    st.download_button(
        label="💾 Unduh Simulasi Offline (.html)",
        data=sim["kode_html"],
        file_name=f"{sim['judul'].replace(' ', '_')}.html",
        mime="text/html",
    )
    st.divider()
    st.markdown("### 📘 Penjelasan Konsep & Panduan")
    st.markdown(sim["penjelasan"])
    st.markdown("</div>", unsafe_allow_html=True)


if st.session_state.user is None:
  halaman_autentikasi()
else:
  halaman_utama()
