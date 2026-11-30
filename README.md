# Sistem Rekomendasi Bidang Keilmuan Berdasarkan Minat Siswa

Prototipe sistem rekomendasi bidang keilmuan yang mencocokkan teks minat siswa dengan enam profil bidang
(Teknik, Kesehatan, Akuntansi, Manajemen, Psikologi, Sastra) menggunakan **TF-IDF** dan **Cosine Similarity**.

Repositori ini adalah kode pendukung artikel:

> H. Fauzi, R. N. Shofa, dan A. N. Rachman, "Sistem Rekomendasi Bidang Keilmuan Berdasarkan Minat Siswa
> Menggunakan TF-IDF dan Cosine Similarity," [nama jurnal, tahun, DOI — diisi setelah terbit].

## Catatan penting

- Skor kemiripan menunjukkan **kedekatan teks**, bukan bakat, kemampuan akademik, atau hasil psikologis.
- Sistem adalah referensi tambahan bagi siswa dan guru BK, bukan pengganti psikotes.
- Data uji berupa **teks contoh (dummy)** yang disusun penulis. Repositori ini tidak berisi data pribadi siswa.
- Profil bidang disusun penulis berdasarkan ISCED-F 2013 dan belum divalidasi pakar atau guru BK.

## Fitur

- Prapemrosesan teks: case folding, pembersihan karakter, tokenisasi, stopword (tanpa stemming).
- Validasi masukan lima tahap (minimal dua kata relevan, skor tertinggi minimal 0,05).
- Perhitungan TF-IDF dan Cosine Similarity terhadap enam profil bidang (scikit-learn).
- Tiga rekomendasi teratas beserta rincian skor enam bidang.
- Riwayat per kode siswa (SQLite) dan perbandingan dua penggunaan.

## Cara menjalankan

Prasyarat: Python 3.10 atau lebih baru [sesuaikan dengan versi yang Anda pakai].

```bash
# 1. Salin repositori
git clone https://github.com/[USERNAME]/[NAMA-REPO].git
cd [NAMA-REPO]

# 2. (Disarankan) buat lingkungan virtual
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 3. Pasang dependensi
pip install -r requirements.txt

# 4. Jalankan aplikasi
streamlit run app_rekomendasi_final.py
```

Aplikasi akan terbuka di browser (biasanya `http://localhost:8501`). Berkas basis data riwayat
dibuat otomatis saat aplikasi dijalankan dan tidak disertakan di repositori.

## Struktur folder

```
prototype_skripsi/
├── app_rekomendasi_final.py   # aplikasi utama (profil bidang, prapemrosesan, TF-IDF, Cosine Similarity, riwayat)
├── requirements.txt           # dependensi (streamlit, scikit-learn)
├── README.md
└── .gitignore
```

Enam profil bidang dan stopword berada di dalam `app_rekomendasi_final.py`.

## Pengujian

Pengujian fungsional (Black Box Testing) dilakukan pada 31 skenario masukan (kelompok A–F) dan
10 skenario riwayat (H1–H10), dengan hasil 37 sesuai, 4 sesuai rancangan, dan 0 tidak sesuai.
Angka tersebut menyatakan kesesuaian fungsi dengan skenario, bukan akurasi penjurusan.

## Keterbatasan

- Data uji berupa teks contoh; belum diuji dengan bahasa siswa yang sebenarnya.
- Tanpa stemming, bentuk kata harus persis sama dengan yang ada pada profil.
- Aturan minimal dua kata relevan menolak masukan satu kata yang bermakna.
- Riwayat belum memiliki autentikasi; jangan dipakai untuk data siswa nyata tanpa perlindungan data.

## Lisensi

[Pilih lisensi, misalnya MIT atau CC BY 4.0, lalu tambahkan berkas LICENSE.]

## Kontak

Penulis korespondensi: [nama dan surel]
Program Studi Sistem Informasi, Fakultas Teknik, Universitas Siliwangi.
