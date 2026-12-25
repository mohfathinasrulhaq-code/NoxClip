# NoxClip

> **Local-first AI Video Clipping Engine** — Ubah video YouTube panjang menjadi klip vertikal 9:16 siap upload (TikTok, Reels, YouTube Shorts) secara otomatis di mesin lokal Anda.

![NoxClip Dashboard Preview](frontend/public/screenshot.png)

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

## Diagram Proses Latar Belakang (Background Pipeline)

```mermaid
flowchart TD
    A["Input URL YouTube"] --> B["1. Download Video (yt-dlp)"]
    B --> C["2. Transkripsi (YouTube VTT / Gemini / Whisper)"]
    C --> D["3. Analisis AI LLM (Durasi 45s - 120s)"]
    D --> E["4. Smart Reframe 9:16 (MediaPipe + Audio RMS)"]
    E --> F["5. Overlay Ilustrasi Open Source (Twemoji)"]
    F --> G["6. Burn Subtitle (ID / EN + 4 Animasi)"]
    G --> H["7. Simpan Klip & Update Progress via WebSocket"]
```

---

## Apa yang Diperbaiki dari OpenClip ke NoxClip

- **Pembatasan Durasi Klip (45s – 120s)**: AI LLM kini dibatasi secara ketat untuk memilih klip berdurasi minimal 45 detik dan maksimal 2 menit agar lebih relevan untuk TikTok, Reels, dan Shorts.
- **Subtitle 2 Bahasa (Indonesia & Inggris) + Non-Subtitle**: Disesuaikan untuk kreator & clipper Indonesia dengan pilihan bahasa `Indonesia` / `English` serta opsi `Non-Subtitle`.
- **Lebih Banyak Font & 4 Animasi Narasi**: Penambahan berbagai font (*Impact, Montserrat, Bebas Neue, Poppins, Georgia, TrebuchetMS*) dan 4 animasi dinamis (*Pop Bounce, Karaoke Highlight, Story Slide, Word-by-Word*).
- **Efek Ilustrasi Sumber Terbuka**: Integrasi overlay ilustrasi otomatis (*Twemoji CC-BY 4.0*) sesuai kata kunci narasi.
- **Perombakan UI/UX & Branding**: Tema hitam dengan aksen merah-oranye mengikuti logo **NoxClip**, serta maskot baru dengan animasi ringan (*GPU-accelerated*).

---

## Ucapan Terima Kasih

Terima kasih sebesar-besarnya kepada **OpenClip by AIONIX** yang telah menyediakan fondasi tools ini secara *open-source*, sehingga dapat dikembangkan, disempurnakan, dan di-*remake* menjadi **NoxClip**.

---

## Kontributor

<table>
  <tr>
    <td align="center">
      <a href="https://github.com/aionixOS">
        <img src="https://github.com/aionixOS.png" width="100px;" alt="aionixOS"/><br />
        <sub><b>aionixOS</b></sub>
      </a><br />
      <sub>Original Creator (OpenClip)</sub>
    </td>
    <td align="center">
      <a href="https://github.com/claude">
        <img src="https://github.com/claude.png" width="100px;" alt="claude"/><br />
        <sub><b>claude</b></sub>
      </a><br />
      <sub>Contributor</sub>
    </td>
    <td align="center">
      <a href="https://github.com/romyshrestha81-lang">
        <img src="https://github.com/romyshrestha81-lang.png" width="100px;" alt="romyshrestha81-lang"/><br />
        <sub><b>romyshrestha81-lang</b></sub>
      </a><br />
      <sub>Contributor</sub>
    </td>
    <td align="center">
      <a href="https://github.com/mohfathinasrulhaq-code">
        <img src="https://github.com/mohfathinasrulhaq-code.png" width="100px;" alt="mohfathinasrulhaq-code"/><br />
        <sub><b>mohfathinasrulhaq-code</b></sub>
      </a><br />
      <sub>Remake & Maintainer (NoxClip)</sub>
    </td>
  </tr>
</table>

---

## Lisensi

Proyek ini dirilis di bawah lisensi [MIT](LICENSE).
