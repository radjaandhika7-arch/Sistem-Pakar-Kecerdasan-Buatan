# Sistem Pakar Diagnosis Kerusakan Komputer dan Laptop

Aplikasi prototipe UAS Kecerdasan Buatan menggunakan:
- Python
- Streamlit
- SQLite
- Forward Chaining
- Certainty Factor

## 1. Persiapan

Disarankan menggunakan Python 3.10 atau lebih baru.

Buka terminal pada folder proyek, lalu jalankan:

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Jika PowerShell memblokir aktivasi, jalankan Python melalui `.venv\Scripts\python.exe` tanpa mengaktifkan environment.

Install dependensi:

```bash
pip install -r requirements.txt
```

## 2. Menjalankan aplikasi

```bash
streamlit run app.py
```

Database SQLite akan dibuat otomatis pada folder `database/` saat aplikasi pertama kali dijalankan.

## 3. Isi basis pengetahuan

Aplikasi menyediakan:
- 10 gejala (G01–G10)
- 5 kemungkinan diagnosis (K01–K05)
- 10 aturan (R01–R10)

Bobot CF pakar pada versi awal adalah **nilai rancangan/prototipe**, bukan hasil wawancara teknisi atau validasi empiris. Sebelum laporan final, bobot perlu diberi dasar referensi dan/atau divalidasi oleh orang yang kompeten.

## 4. Cara kerja

1. Pengguna memilih perangkat dan gejala.
2. Pengguna memberi tingkat keyakinan pada setiap gejala terpilih.
3. Forward Chaining mencocokkan fakta dengan aturan. Aturan dengan kondisi paling spesifik diprioritaskan untuk diagnosis yang sama.
4. Certainty Factor dihitung dari nilai keyakinan pengguna dan bobot aturan.
5. Hasil dan jejak aturan disimpan ke SQLite.

Untuk aturan dengan kondisi AND, nilai keyakinan pengguna menggunakan nilai minimum dari gejala yang menjadi kondisi aturan. Aplikasi memilih satu aturan paling spesifik per diagnosis agar aturan tunggal yang tumpang tindih tidak menghitung bukti yang sama dua kali.

## 5. Batasan

Aplikasi memberikan identifikasi awal berdasarkan basis pengetahuan terbatas. Gejala komputer dapat memiliki banyak penyebab. Hasil bukan kepastian kerusakan dan bukan pengganti pemeriksaan teknisi. Bunyi beep, misalnya, dapat memiliki arti berbeda menurut BIOS/UEFI dan produsen perangkat.

## 6. Pengungkapan bantuan AI

Jika menggunakan bantuan AI generatif dalam penyusunan kode atau dokumentasi, jelaskan secara jujur pada laporan sesuai ketentuan dosen. Pastikan seluruh kode dipahami dan diuji oleh mahasiswa.
