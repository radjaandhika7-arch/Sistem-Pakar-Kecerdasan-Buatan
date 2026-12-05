import streamlit as st
from database.init_db import init_db
from modules.repository import (
    get_symptoms, get_diagnoses, get_rules, get_diagnosis_details,
    save_consultation, get_history
)
from modules.forward_chaining import run_forward_chaining
from modules.certainty_factor import calculate_rule_cf

st.set_page_config(
    page_title="Sistem Pakar Diagnosis Komputer",
    page_icon="🖥️",
    layout="wide",
)

init_db()

st.markdown("""
<style>
.main-header {padding: 1.1rem 1.3rem; border-radius: 14px;
background: linear-gradient(120deg,#12365a,#176b87); color:white; margin-bottom:1rem;}
.small-muted {color:#64748b; font-size:0.9rem;}
.result-card {padding:1rem; border:1px solid rgba(128,128,128,.3);
border-radius:12px; margin:.5rem 0;}
</style>
""", unsafe_allow_html=True)

if "last_results" not in st.session_state:
    st.session_state.last_results = None

symptoms = get_symptoms()
diagnoses = get_diagnoses()
rules = get_rules()

st.sidebar.title("🖥️ Sistem Pakar")
st.sidebar.caption("Diagnosis awal kerusakan komputer dan laptop")
page = st.sidebar.radio(
    "Navigasi",
    ["Dashboard", "Konsultasi", "Hasil Diagnosis", "Riwayat", "Basis Pengetahuan"]
)
st.sidebar.divider()
st.sidebar.caption("Prototipe akademik UAS Kecerdasan Buatan")

if page == "Dashboard":
    st.markdown("""
    <div class="main-header">
      <h1>Diagnosis Kerusakan Komputer & Laptop</h1>
      <p>Sistem pakar berbasis Forward Chaining dan Certainty Factor</p>
    </div>
    """, unsafe_allow_html=True)
    st.write(
        "Aplikasi ini membantu melakukan identifikasi awal kemungkinan "
        "kerusakan berdasarkan gejala yang dipilih pengguna."
    )
    c1, c2, c3 = st.columns(3)
    c1.metric("Gejala", len(symptoms))
    c2.metric("Aturan", len(rules))
    c3.metric("Diagnosis", len(diagnoses))
    st.subheader("Cara menggunakan")
    st.markdown("""
    1. Buka menu **Konsultasi**.
    2. Pilih jenis perangkat.
    3. Centang gejala yang dialami.
    4. Tentukan tingkat keyakinan untuk setiap gejala.
    5. Jalankan diagnosis dan baca aturan serta perhitungan yang digunakan.
    """)
    st.info(
        "Hasil merupakan kemungkinan diagnosis awal, bukan kepastian kerusakan. "
        "Pemeriksaan teknisi tetap diperlukan."
    )
    with st.expander("Tentang metode AI"):
        st.write(
            "**Forward Chaining** mencocokkan fakta/gejala dengan aturan untuk "
            "menghasilkan kesimpulan. **Certainty Factor** menghitung tingkat "
            "keyakinan berdasarkan nilai pengguna dan bobot aturan."
        )

elif page == "Konsultasi":
    st.title("Form Konsultasi")
    st.write("Pilih gejala yang benar-benar dialami perangkat.")
    with st.form("consultation_form"):
        device_type = st.selectbox(
            "Jenis perangkat", ["Laptop", "Komputer desktop"]
        )
        selected = {}
        for symptom in symptoms:
            checked = st.checkbox(
                f'{symptom["code"]} — {symptom["name"]}',
                key=f'check_{symptom["code"]}'
            )
            if checked:
                confidence_label = st.select_slider(
                    f'Tingkat keyakinan: {symptom["code"]}',
                    options=[
                        "Sedikit yakin", "Cukup yakin", "Yakin",
                        "Sangat yakin", "Pasti"
                    ],
                    value="Yakin",
                    key=f'cf_{symptom["code"]}'
                )
                mapping = {
                    "Sedikit yakin": 0.2,
                    "Cukup yakin": 0.4,
                    "Yakin": 0.6,
                    "Sangat yakin": 0.8,
                    "Pasti": 1.0,
                }
                selected[symptom["code"]] = mapping[confidence_label]
        submitted = st.form_submit_button(
            "🔎 Jalankan Diagnosis", type="primary", use_container_width=True
        )

    if submitted:
        if not selected:
            st.error("Pilih minimal satu gejala sebelum menjalankan diagnosis.")
        else:
            matched = run_forward_chaining(selected, rules)
            results = []
            for rule in matched:
                cf_value = calculate_rule_cf(rule, selected)
                results.append({
                    "diagnosis_code": rule["diagnosis_code"],
                    "diagnosis_name": rule["diagnosis_name"],
                    "rule_code": rule["code"],
                    "conditions": rule["matched_conditions"],
                    "expert_cf": rule["expert_cf"],
                    "user_cf": min(selected[c] for c in rule["matched_conditions"]),
                    "cf_value": cf_value,
                })
            consultation_id = save_consultation(device_type, selected, results)
            st.session_state.last_results = {
                "consultation_id": consultation_id,
                "device_type": device_type,
                "selected": selected,
                "results": results,
            }
            st.success("Konsultasi selesai dan riwayat berhasil disimpan.")
            if results:
                st.subheader("Ringkasan hasil")
                for result in results:
                    st.write(
                        f'**{result["diagnosis_name"]}** — '
                        f'{result["cf_value"]*100:.1f}%'
                    )
                st.info("Buka menu Hasil Diagnosis untuk melihat penjelasan lengkap.")
            else:
                st.warning(
                    "Belum ada aturan yang cocok dengan gejala yang dipilih. "
                    "Sistem belum dapat menentukan kemungkinan diagnosis dari "
                    "basis pengetahuan saat ini."
                )

elif page == "Hasil Diagnosis":
    st.title("Hasil Diagnosis")
    data = st.session_state.last_results
    if not data:
        st.info("Belum ada hasil pada sesi ini. Silakan lakukan konsultasi terlebih dahulu.")
    else:
        st.caption(
            f'Konsultasi #{data["consultation_id"]} • {data["device_type"]}'
        )
        st.subheader("Gejala yang dipilih")
        for code, value in data["selected"].items():
            symptom = next((s for s in symptoms if s["code"] == code), None)
            if symptom:
                st.write(
                    f'- {code}: {symptom["name"]} '
                    f'(keyakinan pengguna {value:.1f})'
                )
        st.divider()
        if not data["results"]:
            st.warning("Tidak ditemukan aturan yang cocok.")
        else:
            for index, result in enumerate(data["results"], start=1):
                detail = get_diagnosis_details(result["diagnosis_code"])
                with st.container(border=True):
                    st.subheader(f'{index}. {result["diagnosis_name"]}')
                    st.metric("Tingkat keyakinan sistem", f'{result["cf_value"]*100:.1f}%')
                    st.progress(min(max(result["cf_value"], 0.0), 1.0))
                    st.write(detail["description"])
                    st.markdown(f'**Aturan aktif:** `{result["rule_code"]}`')
                    st.markdown(
                        f'**Gejala pemicu:** {", ".join(result["conditions"])}'
                    )
                    st.markdown(
                        f'**Perhitungan:** min(CF pengguna) × CF pakar '
                        f'= {result["user_cf"]:.2f} × {result["expert_cf"]:.2f} '
                        f'= {result["cf_value"]:.2f}'
                    )
                    st.markdown("**Rekomendasi penanganan awal**")
                    st.write(detail["recommendation"])
        st.warning(
            "Persentase adalah tingkat keyakinan menurut bobot basis pengetahuan "
            "prototipe, bukan probabilitas klinis/teknis terukur atau jaminan "
            "komponen tersebut rusak."
        )

elif page == "Riwayat":
    st.title("Riwayat Konsultasi")
    history = get_history()
    if not history:
        st.info("Belum ada riwayat konsultasi.")
    else:
        for row in history:
            title = f'Konsultasi #{row["id"]} — {row["device_type"]} — {row["created_at"]}'
            with st.expander(title):
                if row["diagnosis_name"]:
                    st.write(f'**{row["diagnosis_name"]}**')
                    st.write(f'Aturan: {row["rule_code"]}')
                    st.write(f'Keyakinan: {row["cf_value"]*100:.1f}%')
                else:
                    st.write("Tidak ada aturan yang cocok pada konsultasi ini.")

elif page == "Basis Pengetahuan":
    st.title("Basis Pengetahuan")
    st.caption("Data gejala, diagnosis, dan aturan yang digunakan sistem.")
    tab1, tab2, tab3 = st.tabs(["Gejala", "Diagnosis", "Aturan"])
    with tab1:
        for symptom in symptoms:
            with st.expander(f'{symptom["code"]} — {symptom["name"]}'):
                st.write(symptom["description"])
    with tab2:
        for diagnosis in diagnoses:
            st.markdown(f'**{diagnosis["code"]} — {diagnosis["name"]}**')
            st.write(diagnosis["description"])
            st.caption(f'Rekomendasi: {diagnosis["recommendation"]}')
            st.divider()
    with tab3:
        for rule in rules:
            conditions = " AND ".join(rule["conditions"])
            st.code(
                f'{rule["code"]}: IF {conditions} THEN '
                f'{rule["diagnosis_code"]} | CF pakar={rule["expert_cf"]:.2f}'
            )

st.divider()
st.caption(
    "Sistem Pakar Diagnosis Kerusakan Komputer dan Laptop • "
    "Prototipe akademik. Hasil perlu diverifikasi oleh teknisi."
)
