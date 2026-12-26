# Sinaga Garden — Kebun Rempah Nusantara *(Beta / Lite)*

> [!NOTE]
> **Status: Beta / Lite Version**
> Project ini masih berada pada tahap **Beta / Lite** dan sedang dalam pengembangan aktif. Fitur, keseimbangan ekonomi, aset visual, serta mekanik gameplay masih dapat berubah dan disempurnakan di pembaruan berikutnya.

Game simulasi bertani bergaya *pixel art* bernuansa desa Nusantara — berkebun rempah, menanam pohon buah, beternak, memancing, menambang, memasak, dan menyelesaikan misi harian desa.

---

## Fitur Utama (Versi Beta / Lite)

- **Kebun Rempah (10×8 petak):** Tanam dan panen **Jahe**, **Kunyit**, dan **Kopi** dengan sistem cangkul, siram, dan stamina.
- **Kebun Pohon Buah:** Tanam bibit **Pohon Mangga** & **Pohon Pisang** yang berbuah berkala.
- **Peternakan:** Pelihara **Ayam Kampung** (telur) dan **Sapi Desa** (susu) di area kandang & padang rumput.
- **Aktivitas Desa Lainnya:** Menebang kayu di hutan, memancing di sungai (termasuk Arwana Emas), menambang batu/besi/emas/akik di gua, serta mengambil air dari sumur.
- **Dapur Masak & Olahan:** Masak **Wedang Rempah**, **Kopi Susu Nusantara**, **Telur Dadar Rempah**, dan **Ikan Bakar Rempah** untuk memulihkan stamina atau dijual.
- **Upgrade & Misi Harian:** Upgrade alat (Cangkul/Gembor Besi, Alat Emas 3×3, Sprinkler Bambu, Kandang Luas) dan papan misi harian warga desa.
- **Dua Implementasi:**
  - **Python (Pygame)** — di folder root (`main.py`)
  - **Godot 4** — di folder [`godot_kebun_rempah/`](godot_kebun_rempah/)

---

## Cara Menjalankan

### 1. Versi Python (Pygame)

Pastikan Python 3.10+ sudah terpasang, lalu install dependensi dan jalankan:

```bash
pip install -r requirements.txt
python main.py
```

*(Opsional: jika ingin men-generate ulang sprite pixel art, jalankan `python generate_pixel_assets.py`.)*

### 2. Versi Godot 4

1. Buka **Godot Engine 4**.
2. Pilih **Import**, lalu arahkan ke file `godot_kebun_rempah/project.godot`.
3. Jalankan scene utama (`scenes/main.tscn`).

---

## Catatan Beta / Lite

- Masih berfokus pada *core gameplay loop* dan prototipe dunia desa.
- Save/load penuh, konten cerita tambahan, dan polish lanjutan masih dalam rencana pengembangan.
- Masukan dan laporan bug sangat diterima!
