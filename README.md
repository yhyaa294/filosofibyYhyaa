# Bot Asisten Pribadi Telegram

Bot Telegram ini dirancang untuk membantu Anda mengelola jadwal, tugas, dan keuangan harian Anda.

## Fitur

- **Manajemen Jadwal**: Tambah dan lihat jadwal kegiatan Anda.
- **Manajemen Tugas**: Tambah, lihat, dan tandai tugas sebagai selesai.
- **Manajemen Keuangan**: Catat pemasukan dan pengeluaran.
- **Pengingat Otomatis**: Dapatkan pengingat untuk jadwal dan tugas yang akan datang.

## Pengaturan

1.  **Clone Repositori**
    ```bash
    git clone <url-repositori-ini>
    cd <nama-direktori>
    ```

2.  **Buat Virtual Environment**
    ```bash
    python -m venv venv
    source venv/bin/activate  # Di Windows, gunakan `venv\Scripts\activate`
    ```

3.  **Install Dependensi**
    ```bash
    pip install -r requirements.txt
    ```

4.  **Konfigurasi Token Bot**
    - Dapatkan token bot dari [BotFather](https://t.me/BotFather) di Telegram.
    - Buat file bernama `.env` di direktori root proyek.
    - Tambahkan token Anda ke dalam file `.env` seperti berikut:
      ```
      TELEGRAM_TOKEN=123456:ABC-DEF1234ghIkl-zyx57W2v1u123ew11
      ```

5.  **Inisialisasi Database**
    Jalankan skrip database untuk membuat file database `personal_assistant.db` dan tabel yang diperlukan.
    ```bash
    python database.py
    ```

## Cara Menjalankan Bot

Setelah menyelesaikan langkah-langkah pengaturan, jalankan bot dengan perintah berikut:
```bash
python bot.py
```

Bot Anda sekarang akan aktif dan merespons perintah di Telegram.

## Perintah yang Tersedia

- `/start`: Memulai interaksi dengan bot.
- `/help`: Menampilkan daftar semua perintah yang tersedia.
- `/tambahjadwal <nama> <dd-mm-yyyy hh:mm>`: Menambah jadwal baru.
- `/lihatjadwal`: Melihat semua jadwal Anda.
- `/tambahtugas <nama> <dd-mm-yyyy>`: Menambah tugas baru.
- `/lihattugas`: Melihat semua tugas Anda.
- `/tugasselesai <id>`: Menandai tugas sebagai selesai.
- `/pemasukan <jumlah> <deskripsi>`: Mencatat pemasukan.
- `/pengeluaran <jumlah> <deskripsi>`: Mencatat pengeluaran.
- `/lihatkeuangan`: Melihat ringkasan keuangan.
