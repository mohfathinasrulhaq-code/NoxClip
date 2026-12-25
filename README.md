# NoxClip

> **Local-first AI Video Clipping Engine** — Ubah video YouTube panjang menjadi klip vertikal 9:16 siap upload (TikTok, Reels, YouTube Shorts) secara otomatis di mesin lokal Anda.

---

## Fitur Utama

- **100% Local-First**: Tanpa biaya langganan, tanpa watermark, dan API key terenkripsi secara lokal di SQLite.
- **Durasi Klip Terkurasi (45s – 120s)**: AI secara otomatis memilih momen terbaik berdurasi minimal **45 detik** dan maksimal **2 menit**.
- **Subtitle 2 Bahasa (Indonesia & Inggris)**: Dirancang khusus untuk kreator & clipper Indonesia dengan **4 gaya animasi narasi** (*Pop Bounce*, *Karaoke Highlight*, *Story Slide*, dan *Word-by-Word*).
- **Efek Ilustrasi Sumber Terbuka**: Menambahkan overlay ilustrasi kontekstual (*Twemoji CC-BY 4.0*) sesuai kata kunci narasi agar video lebih menarik.
- **Smart 9:16 Reframing**: Deteksi wajah (MediaPipe), layout otomatis (*single, tutorial, podcast, panel*), dan pelacakan pembicara aktif.

---

## Prasyarat Sistem

Pastikan perangkat Anda sudah terpasang:
- **Python 3.11+**
- **Node.js 18+**
- **FFmpeg** (terdaftar di `PATH`)

---

## Cara Instalasi & Menjalankan (Windows / PowerShell)

1. **Jalankan Setup Pertama Kali** (membuat `.venv`, menginstal dependensi Python & Node.js, serta membuat file `.env`):
   ```powershell
   powershell -ExecutionPolicy Bypass -File .\setup.ps1
   ```

2. **Jalankan Aplikasi**:
   ```powershell
   powershell -ExecutionPolicy Bypass -File .\start.ps1
   ```

3. **Buka di Browser**:
   - **Dashboard NoxClip:** http://localhost:5000
   - **Backend API:** http://localhost:8000
   - **API Docs (Swagger):** http://localhost:8000/docs

---

## Cara Instalasi (Linux / macOS)

```bash
bash setup.sh
bash start.sh
```

---

## Lisensi

Proyek ini dirilis di bawah lisensi [MIT](LICENSE).
