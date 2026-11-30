import re
import sqlite3
import json
from datetime import datetime
import streamlit as st
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

st.set_page_config(
    page_title="Sistem Rekomendasi Bidang Keilmuan",
    page_icon="📚",
    layout="centered"
)


# Database lokal untuk menyimpan riwayat rekomendasi prototype.
DB_PATH = "riwayat_rekomendasi.db"

def inisialisasi_database():
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS riwayat_rekomendasi (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                kode_siswa TEXT NOT NULL,
                tanggal TEXT NOT NULL,
                input_minat TEXT NOT NULL,
                hasil_skor TEXT NOT NULL
            )
        """)

def simpan_riwayat(kode_siswa, input_minat, hasil):
    skor_json = json.dumps(
        {item["Bidang"]: item["Similarity"] for item in hasil},
        ensure_ascii=False
    )
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """INSERT INTO riwayat_rekomendasi
               (kode_siswa, tanggal, input_minat, hasil_skor)
               VALUES (?, ?, ?, ?)""",
            (
                kode_siswa.strip().upper(),
                datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                input_minat,
                skor_json
            )
        )

def ambil_riwayat(kode_siswa):
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute(
            """SELECT id, kode_siswa, tanggal, input_minat, hasil_skor
               FROM riwayat_rekomendasi
               WHERE kode_siswa = ?
               ORDER BY tanggal DESC, id DESC""",
            (kode_siswa.strip().upper(),)
        ).fetchall()
    return [dict(row) for row in rows]

inisialisasi_database()

# Tata letak dan hierarki tipografi halaman
st.markdown(
    """
    <style>
    .main-title {
        text-align: center;
        font-size: 2rem;
        line-height: 1.2;
        font-weight: 750;
        margin: 0.2rem 0 0.45rem 0;
        color: var(--text-color);
    }
    .main-description {
        text-align: center;
        max-width: 720px;
        margin: 0 auto 1.35rem auto;
        font-size: 0.92rem;
        line-height: 1.55;
        color: var(--text-color);
        opacity: 0.78;
    }
    .section-heading {
        font-size: 1.12rem;
        line-height: 1.3;
        font-weight: 700;
        margin: 1.05rem 0 0.65rem 0;
        color: var(--text-color);
    }
    .field-card {
        border: 1px solid rgba(128, 128, 128, 0.28);
        border-radius: 10px;
        padding: 0.75rem 0.85rem;
        min-height: 112px;
        margin-bottom: 0.65rem;
        background: rgba(128, 128, 128, 0.045);
    }
    .field-name {
        font-size: 0.98rem;
        line-height: 1.25;
        font-weight: 700;
        margin-bottom: 0.35rem;
        color: var(--text-color);
    }
    .field-description {
        font-size: 0.82rem;
        line-height: 1.45;
        color: var(--text-color);
        opacity: 0.78;
    }
    .result-heading {
        font-size: 1.18rem;
        line-height: 1.3;
        font-weight: 700;
        margin: 1rem 0 0.7rem 0;
        color: var(--text-color);
    }
    .result-item {
        border: 1px solid rgba(128, 128, 128, 0.28);
        border-radius: 9px;
        padding: 0.7rem 0.85rem;
        margin: 0.45rem 0;
    }
    .result-name {
        font-size: 1.02rem;
        font-weight: 700;
        line-height: 1.3;
        margin-bottom: 0.25rem;
        color: var(--text-color);
    }
    .result-description {
        font-size: 0.84rem;
        line-height: 1.45;
        color: var(--text-color);
        opacity: 0.82;
        margin-bottom: 0.25rem;
    }
    .result-score {
        font-size: 0.78rem;
        color: var(--text-color);
        opacity: 0.68;
    }
    .helper-note {
        font-size: 0.78rem;
        line-height: 1.45;
        color: var(--text-color);
        opacity: 0.75;
    }
    @media (max-width: 640px) {
        .main-title { font-size: 1.55rem; }
        .field-card { min-height: 0; }
    }
    </style>
    """,
    unsafe_allow_html=True
)

st.markdown(
    '<div class="main-title">Sistem Rekomendasi Bidang Keilmuan</div>',
    unsafe_allow_html=True
)
st.markdown(
    '<div class="main-description">'
    'Tuliskan minat atau topik yang ingin dipelajari. Sistem akan membandingkan '
    'teks tersebut dengan profil enam bidang keilmuan untuk memberikan rekomendasi.'
    '</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="section-heading">Enam Bidang Keilmuan</div>',
    unsafe_allow_html=True
)
st.caption("Berikut gambaran singkat bidang yang digunakan dalam sistem rekomendasi.")

bidang_tampilan = [
    ("Kesehatan", "Kedokteran, keperawatan, farmasi, gizi, dan kesehatan masyarakat."),
    ("Teknik", "Rekayasa, mesin, sipil, elektro, informatika, dan pengembangan teknologi."),
    ("Akuntansi", "Pencatatan transaksi, pembukuan, laporan keuangan, audit, dan perpajakan."),
    ("Sastra", "Bahasa, linguistik, karya sastra, penulisan, penerjemahan, dan penyuntingan."),
    ("Psikologi", "Perilaku, pikiran, emosi, proses mental, dan hubungan sosial manusia."),
    ("Manajemen", "Pengelolaan organisasi, sumber daya manusia, pemasaran, dan usaha.")
]

kolom_bidang = st.columns(3)
for indeks, (nama, keterangan) in enumerate(bidang_tampilan):
    with kolom_bidang[indeks % 3]:
        st.markdown(
            f'<div class="field-card">'
            f'<div class="field-name">{nama}</div>'
            f'<div class="field-description">{keterangan}</div>'
            f'</div>',
            unsafe_allow_html=True
        )

st.markdown(
    '<div class="section-heading">Ceritakan Minat</div>',
    unsafe_allow_html=True
)
st.caption(
    "Ceritakan hal yang kamu sukai, topik yang menarik perhatianmu, "
    "atau aktivitas yang ingin kamu pelajari lebih dalam."
)

# Stopword dan fungsi preprocessing sama dengan notebook penelitian.
# Penelitian ini tidak menerapkan stemming.
stopwords_indonesia = {
    "yang", "dan", "di", "ke", "dari", "untuk", "dengan",
    "pada", "dalam", "adalah", "itu", "ini", "saya", "aku",
    "juga", "atau", "karena", "serta", "dapat", "akan",
    "sebagai", "sebuah", "suatu", "lebih", "sangat",
    "antara", "tujuan",
    # Kata umum yang tidak menunjukkan karakteristik bidang tertentu
    "bidang", "jurusan", "minat", "tertarik", "suka", "ingin",
    "mempelajari", "belajar", "mencari", "mengetahui", "tentang",
    "hal", "sesuatu", "yaitu", "merupakan"
}

# Parameter validasi awal. Nilainya perlu dievaluasi melalui pengujian data.
MIN_KATA_RELEVAN = 2
SKOR_MINIMUM = 0.05

def preprocessing(teks):
    # 1. Case folding
    teks = teks.lower()

    # 2. Menghapus karakter selain huruf dan spasi
    teks = re.sub(r'[^a-z\s]', ' ', teks)

    # 3. Tokenisasi
    tokens = teks.split()

    # 4. Stopword removal
    tokens = [
        kata for kata in tokens
        if kata not in stopwords_indonesia
    ]

    # 5. Menggabungkan kembali token menjadi teks
    return " ".join(tokens)

profil_bidang = {
    "Kesehatan": """
    Bidang Kesehatan mencakup ilmu kedokteran, kedokteran gigi, keperawatan,
    kebidanan, farmasi, gizi, dan kesehatan masyarakat. Kegiatan di bidang ini
    meliputi pemeriksaan pasien, diagnosis penyakit, pengobatan, perawatan di
    klinik, puskesmas, dan bangsal, pemberian obat, tindakan medis, operasi,
    imunisasi, vaksin, rehabilitasi, dan fisioterapi. Ilmu dasarnya antara lain
    anatomi, fisiologi, biologi, biokimia, farmakologi, patologi, mikrobiologi,
    dan epidemiologi. Profesi yang dihasilkan antara lain dokter, dokter gigi,
    perawat, bidan, apoteker, ahli gizi, analis laboratorium, dan tenaga
    kesehatan masyarakat. Topik yang dekat dengan bidang ini adalah tubuh,
    organ, jantung, darah, penyakit, infeksi, virus, bakteri, nutrisi, gizi
    seimbang, pertolongan pertama, dan sanitasi.
    """,

    "Teknik": """
    Bidang Teknik mencakup rekayasa, perancangan, dan pembangunan mesin,
    bangunan, perangkat elektronik, serta sistem komputer. Cabangnya meliputi
    teknik mesin, teknik sipil, teknik elektro, teknik kimia, teknik industri,
    teknik informatika, arsitektur, dan teknik lingkungan. Ilmu dasarnya antara
    lain kalkulus, fisika, mekanika, termodinamika, statika, rangkaian listrik,
    material, gambar teknik, algoritma, pemrograman, basis data, dan jaringan
    komputer. Kegiatan di bidang ini meliputi merakit dan memperbaiki mesin,
    merancang jembatan, gedung, dan bendungan, menghitung struktur beton, memasang
    instalasi listrik, merakit robot, otomasi, coding, pengembangan aplikasi dan
    website, serta keamanan siber. Profesi yang dihasilkan antara lain insinyur,
    programmer, arsitek, teknisi, dan ahli jaringan. Topik yang dekat dengan
    bidang ini adalah komputer, laptop, mikrokontroler, sensor, kendaraan,
    motor, listrik, energi, konstruksi, kecerdasan buatan, dan teknologi.
    """,

    "Akuntansi": """
    Bidang Akuntansi mencakup pencatatan, pengukuran, dan pelaporan transaksi
    keuangan. Cabangnya meliputi akuntansi keuangan, akuntansi biaya, akuntansi
    manajerial, auditing, perpajakan, sistem informasi akuntansi, dan akuntansi
    sektor publik. Ilmu dasarnya antara lain pengantar akuntansi, jurnal, buku
    besar, neraca saldo, neraca, laba rugi, arus kas, depresiasi, persediaan,
    dan standar akuntansi. Kegiatan di bidang ini meliputi mencatat pemasukan
    dan pengeluaran, menyusun laporan keuangan, menghitung pajak, memeriksa
    laporan atau audit, menyusun anggaran, rekonsiliasi bank, dan pembukuan.
    Profesi yang dihasilkan antara lain akuntan, auditor, konsultan pajak,
    analis keuangan, dan staf pembukuan. Topik yang dekat dengan bidang ini
    adalah uang, kas, utang, piutang, aset, modal, laba, pajak, bank, dan
    keuangan perusahaan.
    """,

    "Sastra": """
    Bidang Sastra mencakup kajian bahasa, karya sastra, dan budaya. Cabangnya
    meliputi sastra Indonesia, sastra Inggris, linguistik, filologi,
    jurnalistik, penerjemahan, dan kajian budaya. Ilmu dasarnya antara lain
    teori sastra, kritik sastra, sejarah sastra, sintaksis, semantik, fonologi,
    morfologi, retorika, serta apresiasi puisi dan prosa. Kegiatan di bidang
    ini meliputi menulis cerita, puisi, novel, cerpen, naskah drama, dan esai,
    menafsirkan karya, menyunting naskah, menerjemahkan, bercerita,
    berpidato, dan mengajarkan bahasa. Profesi yang dihasilkan antara lain
    penulis, sastrawan, editor, penerjemah, jurnalis, dan guru bahasa. Topik
    yang dekat dengan bidang ini adalah buku, bacaan, tulisan, penulisan
    kreatif, pantun, dongeng, legenda, kosakata, dan tata bahasa.
    """,

    "Psikologi": """
    Bidang Psikologi mencakup kajian perilaku, pikiran, emosi, dan proses mental
    manusia. Cabangnya meliputi psikologi klinis, psikologi pendidikan,
    psikologi industri dan organisasi, psikologi perkembangan, psikologi sosial,
    dan neuropsikologi. Ilmu dasarnya antara lain psikologi kepribadian,
    psikologi kognitif, psikometri, statistik perilaku, motivasi, dan metode
    observasi. Kegiatan di bidang ini meliputi konseling, psikotes, asesmen,
    wawancara, terapi, mendengarkan keluhan klien, menangani stres, cemas,
    trauma, depresi, dan masalah mental, serta memahami kepribadian dan tumbuh
    kembang anak. Profesi yang dihasilkan antara lain psikolog, konselor,
    terapis, dan peneliti perilaku. Topik yang dekat dengan bidang ini adalah
    perasaan, empati, kecemasan, kesehatan mental, remaja, pikiran, dan
    hubungan sosial.
    """,

    "Manajemen": """
    Bidang Manajemen mencakup perencanaan, pengorganisasian, kepemimpinan, dan
    pengendalian usaha serta organisasi. Cabangnya meliputi manajemen sumber
    daya manusia, manajemen pemasaran, manajemen operasional, manajemen
    strategis, kewirausahaan, dan manajemen keuangan. Ilmu dasarnya antara lain
    pengantar manajemen, perilaku organisasi, studi kelayakan bisnis, riset
    pemasaran, logistik, dan manajemen proyek. Kegiatan di bidang ini meliputi
    memimpin dan mengatur tim, merencanakan strategi bisnis, memasarkan dan
    menjual produk, merintis usaha, mengelola karyawan, mengatur jadwal dan
    anggaran, bernegosiasi, serta berorganisasi. Profesi yang dihasilkan antara
    lain manajer, pengusaha, wirausahawan, marketing, dan konsultan bisnis.
    Topik yang dekat dengan bidang ini adalah kepemimpinan, perusahaan, startup,
    promosi, penjualan, pelanggan, dan target.
    """
}

deskripsi_bidang = {
    "Teknik": "Bidang yang berkaitan dengan teknologi, rekayasa, komputasi, dan pemecahan masalah teknis.",
    "Kesehatan": "Bidang yang mempelajari kesehatan manusia, pencegahan penyakit, perawatan, dan layanan kesehatan.",
    "Akuntansi": "Bidang yang berkaitan dengan pencatatan transaksi, laporan keuangan, audit, dan informasi keuangan.",
    "Manajemen": "Bidang yang mempelajari perencanaan, pengorganisasian, pengarahan, dan pengendalian sumber daya.",
    "Psikologi": "Bidang yang mempelajari pikiran, perilaku, emosi, dan proses mental manusia.",
    "Sastra": "Bidang yang berkaitan dengan bahasa, karya sastra, analisis teks, dan penulisan kreatif."
}

with st.form("form_rekomendasi"):
    kode_siswa = st.text_input(
        "Kode siswa",
        placeholder="Contoh: S001",
        help="Gunakan kode yang sama setiap kali ingin melihat riwayat milik siswa yang sama."
    )
    teks_minat = st.text_area(
        "Tuliskan minat atau topik yang kamu sukai",
        placeholder="Contoh: Saya tertarik pada komputer, pemrograman, dan membuat aplikasi.",
        height=140
    )
    submitted = st.form_submit_button("Cari Rekomendasi")

if submitted:
    if not kode_siswa.strip():
        st.warning("Silakan masukkan kode siswa terlebih dahulu agar riwayat dapat dikelompokkan.")
    elif not teks_minat.strip():
        st.warning("Silakan tuliskan minat atau hal yang ingin kamu pelajari terlebih dahulu.")
    else:
        profil_preprocessed = {
            bidang: preprocessing(teks)
            for bidang, teks in profil_bidang.items()
        }
        teks_preprocessed = preprocessing(teks_minat)

        if not teks_preprocessed.strip():
            st.warning(
                "Deskripsi belum memuat kata kunci yang dapat digunakan. "
                "Tuliskan topik atau kegiatan yang diminati secara lebih spesifik."
            )
        else:
            dokumen_profil = list(profil_preprocessed.values())
            vectorizer = TfidfVectorizer()
            tfidf_bidang = vectorizer.fit_transform(dokumen_profil)
            tfidf_siswa = vectorizer.transform([teks_preprocessed])

            if tfidf_siswa.nnz == 0:
                st.warning(
                    "Kata-kata dalam deskripsi belum ditemukan pada kosakata profil. "
                    "Coba jelaskan minat menggunakan istilah atau contoh kegiatan yang lebih spesifik."
                )
            else:
                # Hitung jumlah profil yang memuat setiap kata.
                # Kata yang muncul pada hampir semua profil dianggap terlalu umum
                # untuk menjadi bukti utama kecocokan bidang.
                fitur = vectorizer.get_feature_names_out()
                document_frequency = (tfidf_bidang > 0).sum(axis=0).A1
                df_kata = dict(zip(fitur, document_frequency))

                kata_input = set(teks_preprocessed.split())
                kata_relevan = {
                    kata for kata in kata_input
                    if kata in df_kata and df_kata[kata] <= 4
                }

                if len(kata_relevan) < MIN_KATA_RELEVAN:
                    st.warning(
                        "Deskripsi minat belum cukup spesifik untuk menghasilkan rekomendasi. "
                        "Silakan lengkapi deskripsi dengan menjelaskan minat, ketertarikan, "
                        "atau aktivitas yang ingin dipelajari secara lebih terperinci."
                    )
                else:
                    skor = cosine_similarity(tfidf_siswa, tfidf_bidang)[0]
                    hasil = sorted(
                        [
                            {"Bidang": bidang, "Similarity": float(nilai)}
                            for bidang, nilai in zip(profil_preprocessed.keys(), skor)
                        ],
                        key=lambda item: item["Similarity"],
                        reverse=True
                    )

                    # Tolak rekomendasi jika kemiripan tertinggi belum mencapai ambang.
                    if not hasil or hasil[0]["Similarity"] < SKOR_MINIMUM:
                        st.warning(
                            "Tingkat kemiripan teks dengan seluruh profil bidang masih "
                            "di bawah batas minimum. Coba berikan deskripsi minat yang "
                            "lebih terperinci."
                        )
                    else:
                        simpan_riwayat(kode_siswa, teks_minat, hasil)
                        st.success("Hasil rekomendasi berhasil disimpan ke riwayat siswa.")
                        st.markdown(
                            '<div class="result-heading">Tiga Rekomendasi Teratas</div>',
                            unsafe_allow_html=True
                        )
                        for nomor, item in enumerate(hasil[:3], start=1):
                            keterangan = deskripsi_bidang.get(item["Bidang"], "")
                            st.markdown(
                                f'<div class="result-item">'
                                f'<div class="result-name">{nomor}. {item["Bidang"]}</div>'
                                f'<div class="result-description">{keterangan}</div>'
                                f'<div class="result-score">Skor kemiripan teks: '
                                f'{item["Similarity"]:.4f} ({item["Similarity"]*100:.2f}%)</div>'
                                f'</div>',
                                unsafe_allow_html=True
                            )

                        with st.expander("Lihat skor semua bidang"):
                            for item in hasil:
                                st.write(f"**{item['Bidang']}** — {item['Similarity']:.4f}")

                        st.markdown(
                            '<div class="helper-note">Catatan: skor menunjukkan kemiripan teks '
                            'terhadap profil bidang, bukan probabilitas atau penilaian pasti '
                            'tentang kemampuan maupun masa depan siswa.</div>',
                            unsafe_allow_html=True
                        )


# ==========================================================
# RIWAYAT DAN PERBANDINGAN HASIL REKOMENDASI
# ==========================================================
st.divider()
st.markdown(
    '<div class="section-heading">Riwayat dan Perbandingan Rekomendasi</div>',
    unsafe_allow_html=True
)
st.caption(
    "Masukkan kode siswa yang sama untuk melihat riwayat penggunaannya. "
    "Pilih dua riwayat untuk membandingkan skor enam bidang keilmuan."
)

kode_riwayat = st.text_input(
    "Kode siswa untuk melihat riwayat",
    key="kode_riwayat",
    placeholder="Contoh: S001"
)

if kode_riwayat.strip():
    daftar_riwayat = ambil_riwayat(kode_riwayat)

    if not daftar_riwayat:
        st.info("Belum ada riwayat rekomendasi untuk kode siswa tersebut.")
    else:
        st.write(f"Jumlah riwayat ditemukan: **{len(daftar_riwayat)}**")

        for riwayat in daftar_riwayat:
            hasil_riwayat = json.loads(riwayat["hasil_skor"])
            bidang_teratas = max(hasil_riwayat, key=hasil_riwayat.get)
            with st.expander(
                f"Penggunaan {riwayat['tanggal']} — Rekomendasi: {bidang_teratas}"
            ):
                st.write("**Deskripsi minat:**")
                st.write(riwayat["input_minat"])
                st.write("**Skor kemiripan:**")
                for nama_bidang, nilai in sorted(
                    hasil_riwayat.items(),
                    key=lambda pasangan: pasangan[1],
                    reverse=True
                ):
                    st.write(f"- {nama_bidang}: {nilai:.4f}")

        if len(daftar_riwayat) >= 2:
            # Opsi ditampilkan dari yang paling lama ke paling baru agar
            # perbandingan waktu lebih mudah dibaca.
            riwayat_urut = list(reversed(daftar_riwayat))
            opsi_riwayat = {
                f"{r['tanggal']} | ID riwayat {r['id']}": r
                for r in riwayat_urut
            }
            label_opsi = list(opsi_riwayat.keys())

            col_a, col_b = st.columns(2)
            with col_a:
                pilihan_1 = st.selectbox(
                    "Riwayat pertama",
                    label_opsi,
                    index=0,
                    key="pilih_riwayat_1"
                )
            with col_b:
                pilihan_2 = st.selectbox(
                    "Riwayat kedua",
                    label_opsi,
                    index=len(label_opsi) - 1,
                    key="pilih_riwayat_2"
                )

            if pilihan_1 == pilihan_2:
                st.warning("Pilih dua riwayat yang berbeda untuk dibandingkan.")
            else:
                data_1 = opsi_riwayat[pilihan_1]
                data_2 = opsi_riwayat[pilihan_2]
                skor_1 = json.loads(data_1["hasil_skor"])
                skor_2 = json.loads(data_2["hasil_skor"])

                st.markdown("**Perbandingan skor kemiripan**")
                bidang_urut = [
                    "Teknik", "Kesehatan", "Akuntansi",
                    "Manajemen", "Psikologi", "Sastra"
                ]
                tabel_perbandingan = []
                for bidang in bidang_urut:
                    nilai_1 = float(skor_1.get(bidang, 0))
                    nilai_2 = float(skor_2.get(bidang, 0))
                    tabel_perbandingan.append({
                        "Bidang keilmuan": bidang,
                        "Penggunaan pertama": round(nilai_1, 4),
                        "Penggunaan kedua": round(nilai_2, 4),
                        "Perubahan skor": round(nilai_2 - nilai_1, 4)
                    })

                st.dataframe(
                    tabel_perbandingan,
                    use_container_width=True,
                    hide_index=True
                )

                bidang_1 = max(skor_1, key=skor_1.get)
                bidang_2 = max(skor_2, key=skor_2.get)
                c1, c2 = st.columns(2)
                with c1:
                    st.metric("Rekomendasi pertama", bidang_1)
                with c2:
                    st.metric("Rekomendasi kedua", bidang_2)

                if bidang_1 == bidang_2:
                    st.info(
                        f"Bidang dengan skor tertinggi tetap **{bidang_1}** "
                        "pada kedua penggunaan."
                    )
                else:
                    st.info(
                        f"Rekomendasi dengan skor tertinggi berubah dari "
                        f"**{bidang_1}** menjadi **{bidang_2}**."
                    )

                st.caption(
                    "Perubahan skor menunjukkan perubahan kemiripan teks terhadap "
                    "profil bidang, bukan bukti bahwa minat atau bakat siswa berubah."
                )
        else:
            st.info("Perbandingan tersedia setelah siswa memiliki minimal dua riwayat.")
else:
    st.caption("Masukkan kode siswa di atas untuk menampilkan riwayat rekomendasi.")
