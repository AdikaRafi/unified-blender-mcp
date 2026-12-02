<p align="center">
  <img src="assets/readme/hero.svg" alt="Unified Blender MCP: Single-port Blender MCP server for Gemini Web, ChatGPT, Claude, Cursor, Antigravity, and n8n" width="100%" />
</p>

**Unified Blender MCP** menghubungkan **Blender** ke AI seperti **Gemini Web, ChatGPT, Claude, Cursor, Antigravity, dan n8n** sehingga AI bisa membuat objek 3D, mengatur material, mengecek kelayakan 3D printing, mencari asset Poly Haven/Sketchfab, hingga mengekspor model (STL/GLB/OBJ/FBX) langsung di Blender Anda.

Proyek ini menggabungkan fitur dari [`ahujasid/mcp-for-blender`](https://github.com/ahujasid/mcp-for-blender) dan [`seehiong/blender-mcp-bridge`](https://github.com/seehiong/blender-mcp-bridge) dalam **satu addon, satu port Blender (`9876`), dan nol telemetry**.

---

## Panduan Lengkap dari Awal (Untuk Pemula / Windows)

Ikuti langkah 1 sampai 5 secara berurutan. Tidak perlu paham coding dan tidak wajib punya Git.

### Langkah 1: Download Proyek Ini

Pilih salah satu cara:

- **Cara termudah (tanpa Git):**
  1. Buka halaman repo ini di GitHub, klik tombol hijau **Code** > **Download ZIP**.
  2. Ekstrak file `unified-blender-mcp-main.zip` ke folder mana saja (misalnya di `D:\BlenderMCP\`).
- **Atau via Git (jika sudah terpasang):**
  ```powershell
  git clone https://github.com/AdikaRafi/unified-blender-mcp.git
  ```

### Langkah 2: Install Alat Pendukung (Sekali Saja)

Buka **PowerShell** (klik Start > ketik `PowerShell` > Enter), lalu jalankan 2 perintah ini satu per satu:

```powershell
winget install --id astral-sh.uv -e
winget install --id Cloudflare.cloudflared -e
```

- `uv` dipakai untuk menjalankan server Python otomatis tanpa perlu repot install library satu-satu.
- `cloudflared` dipakai untuk membuat link HTTPS gratis (tanpa perlu buat akun) agar **Gemini Web / ChatGPT** bisa terhubung ke Blender di komputer Anda.

> **Penting:** Setelah kedua instalasi selesai, **tutup jendela PowerShell** lalu buka jendela PowerShell baru supaya perintah `uv` dan `cloudflared` terbaca oleh Windows.

*(Opsional: jika Anda lebih suka memakai **ngrok** daripada Cloudflare, install `winget install --id Ngrok.Ngrok -e`, lalu daftarkan token sekali dengan `ngrok config add-authtoken <TOKEN_ANDA>`.)*

### Langkah 3: Pasang Addon di Blender (Sekali Saja)

Addon Blender sudah tersedia langsung di dalam folder proyek ini (`addon/addon.py`):

1. Buka aplikasi **Blender**.
2. Masuk ke menu **Edit** > **Preferences** > **Add-ons**.
3. Install file addon:
   - **Blender 4.2 ke atas:** klik ikon panah kecil di pojok kanan atas panel Add-ons > pilih **Install from Disk...**
   - **Blender 3.x / 4.1:** klik tombol **Install...** di kanan atas.
4. Cari folder proyek hasil ekstrak tadi, buka folder `addon`, lalu pilih file **`addon.py`** > klik **Install Add-on**.
5. Centang kotak **Interface: MCP for Blender** agar aktif.
6. Kembali ke tampilan 3D Viewport Blender, tekan tombol **`N`** di keyboard untuk membuka panel samping kanan.
7. Klik tab **MCP for Blender** > pastikan port adalah **`9876`** > klik **Start MCP Server** (jika belum berjalan).

### Langkah 4: Jalankan Bridge & Tunnel

1. Buka folder hasil ekstrak (`unified-blender-mcp-main`) di File Explorer.
2. Klik address bar di atas, ketik **`powershell`**, lalu tekan **Enter** (PowerShell akan terbuka langsung di dalam folder tersebut).
3. Jalankan perintah ini:

```powershell
powershell -ExecutionPolicy Bypass -File start.ps1
```

4. Tunggu beberapa detik sampai muncul kotak hijau/putih berisi link Cloudflare seperti contoh ini:
   ```text
   https://contoh-random-kata.trycloudflare.com
   ```
5. **Biarkan jendela PowerShell ini tetap terbuka** selama Anda memakai AI + Blender. Jika sudah selesai nanti, cukup tekan `Ctrl + C` atau tutup jendela ini.

> **Tips keamanan:** Jika ingin link publik lebih aman (path acak `/mcp-<kode>`), jalankan:
> ```powershell
> powershell -ExecutionPolicy Bypass -File start.ps1 -SecretPath
> ```
> Jika memakai ngrok:
> ```powershell
> powershell -ExecutionPolicy Bypass -File start.ps1 -Provider ngrok
> ```

### Langkah 5: Hubungkan ke AI Pilihan Anda

#### A. Gemini Web (`gemini.google.com`)
1. Buka [gemini.google.com](https://gemini.google.com).
2. Buka menu **Setelan / Konektor** > klik **+ Kustom** (Terhubung ke server MCP).
3. Pada kolom **URL Server MCP**, masukkan link Cloudflare dari Langkah 4 lalu **tambahkan `/mcp` di belakangnya** (tanpa garis miring di ujung):
   ```text
   https://contoh-random-kata.trycloudflare.com/mcp
   ```
   *(Jika tadi memakai `-SecretPath`, gunakan path `/mcp-xxxxxxxx` persis seperti yang tercetak di PowerShell.)*
4. Klik **Berikutnya** dan selesaikan koneksi.
5. **Coba prompt pertama Anda di Gemini:**
   > "Cek isi scene Blender saya sekarang, lalu buat meja kayu sederhana dengan 4 kaki dan beri warna cokelat."

#### B. ChatGPT / n8n / Remote MCP Client Lain
Gunakan URL yang sama persis (`https://<domain-tunnel>/mcp`) dengan transport **Streamable HTTP**.

#### C. Antigravity, Claude Desktop, Claude Code, Cursor, atau Codex (Lokal `stdio`)
Untuk aplikasi AI desktop/IDE di komputer yang sama, Anda tidak butuh tunnel. Cukup tambahkan konfigurasi ini ke file pengaturan MCP client Anda (ganti path sesuai lokasi folder Anda):

```json
{
  "mcpServers": {
    "unified-blender": {
      "command": "uv",
      "args": [
        "run",
        "--with",
        "mcp>=1.26.0,<2",
        "D:/BlenderMCP/unified-blender-mcp-main/unified_mcp.py",
        "--transport",
        "stdio"
      ]
    }
  }
}
```

---

## Troubleshooting (Jika Muncul Error)

| Masalah | Penyebab & Cara Mengatasi |
| :--- | :--- |
| `'git' is not recognized` | Tidak masalah. Gunakan **Download ZIP** di Langkah 1. |
| `'uv'` atau `'cloudflared' is not recognized` | Tutup PowerShell lalu buka ulang setelah `winget install`. Jika masih gagal, restart Windows. |
| `Unable to reach the origin service ... 127.0.0.1:9878` | Pastikan memakai `start.ps1` versi terbaru dan cek pesan error di atas baris tunnel. Pastikan tidak ada program lain memakai port `9878`. |
| AI menjawab `Blender connection error (127.0.0.1:9876)` | Blender belum terbuka atau addon belum dinyalakan. Tekan `N` di Blender > tab **MCP for Blender** > klik **Start MCP Server**. |
| Gemini Web gagal konek ke URL | Pastikan link diawali `https://` dan diakhiri `/mcp` (bukan `/` saja dan bukan `/mcp/`). Pastikan jendela PowerShell `start.ps1` masih terbuka. |
| `Safe mode blocked: ...` | Fitur keamanan `safe_mode` memblokir kode berbahaya (`os`, `subprocess`, dll.). Minta AI menulis ulang hanya dengan `bpy`/`bmesh`. |

---

## Perbandingan Fitur

| Kemampuan | `mcp-for-blender` | `blender-mcp-bridge` | **Unified Blender MCP** |
| :--- | :---: | :---: | :---: |
| Eksekusi `bpy`/`bmesh` (`execute_blender_code`) | Ya | Tidak | **Ya** (`safe_mode` ON default) |
| Structured modeling, material, 3D-print & export | Tidak | Ya | **Ya** (lewat port `9876`) |
| 760 FDM 3D-print design rules (offline lokal) | Tidak | Ya | **Ya** (`data/design-rules.json`) |
| Asset library (Poly Haven, Poly Pizza, Sketchfab) | Ya | Tidak | **Ya** |
| Streamable HTTP `/mcp` (Gemini Web, ChatGPT, n8n) | Tidak | Ya | **Ya** (siap tunnel, bebas `421`) |
| Native `stdio` (Antigravity, Claude, Cursor) | Ya | Tidak | **Ya** |
| Jumlah port Blender dibutuhkan | 1 (`9876`) | 1 (`8888`) | **1 (`9876`)** |
| Telemetry / Supabase | Opt-in | 0 | **0** |

---

## Arsitektur

<p align="center">
  <img src="assets/readme/architecture.svg" alt="Arsitektur Unified Blender MCP: Remote AI dan Local AI terhubung ke unified_mcp.py lalu ke satu port Blender 9876" width="100%" />
</p>

Semua tool terstruktur (`create_primitive`, `transform_object`, `add_modifier`, `assign_material`, `check_3d_print`, `export_model`) berjalan deterministik lewat satu socket TCP addon Blender (`127.0.0.1:9876`), sehingga cukup satu addon dan satu port saja.

---

## Daftar 15 Tools

### Core, Visual & Asset Libraries (berbasis `mcp-for-blender`)
| Tool | Fungsi |
| :--- | :--- |
| `get_scene_info` | Ringkasan scene Blender aktif (objek, lampu, kamera, material) |
| `get_object_info` | Detail transform, mesh, dan material satu objek |
| `execute_blender_code` | Eksekusi Python `bpy`/`bmesh` (dijaga AST allowlist `safe_mode` secara default) |
| `get_viewport_screenshot` | Ambil tangkapan viewport 3D untuk verifikasi visual |
| `search_assets` | Cari asset di `polyhaven`, `polypizza`, atau `sketchfab` |
| `import_asset` | Unduh & impor asset dari `polyhaven`, `polypizza`, atau `sketchfab` |
| `send_blender_command_raw` | Pass-through ke command addon lain di port `9876` |

### Structured Modeling, 3D-Print & Knowledge Base (berbasis `blender-mcp-bridge`)
| Tool | Fungsi |
| :--- | :--- |
| `create_primitive` | Buat mesh dasar (`cube`, `sphere`, `cylinder`, `cone`, `torus`, `plane`, `monkey`) |
| `transform_object` | Atur `location`, `rotation` (radian), dan `scale` secara presisi |
| `add_modifier` | Tambah modifier (`SUBSURF`, `BEVEL`, `BOOLEAN`, `SOLIDIFY`, `ARRAY`, `MIRROR`, dll.) |
| `assign_material` | Buat atau update material Principled BSDF dan pasang ke objek |
| `check_3d_print` | Cek manifold/watertight, non-manifold edges, volume, dimensi, dan overhang |
| `export_model` | Ekspor scene atau objek tertentu ke `STL`, `OBJ`, `GLB`, atau `FBX` |
| `query_design_rules` | Cari 760 aturan desain FDM 3D printing secara lokal (tanpa perlu Blender nyala) |
| `list_design_topics` | Daftar topik dan jumlah aturan desain 3D printing |

---

## Keamanan, Privasi & Verifikasi

- **`safe_mode` aktif secara default:** `execute_blender_code` melewati validator AST [vendor/safe_mode.py](vendor/safe_mode.py) yang memblokir `os`, `sys`, `subprocess`, `socket`, `numpy`, dan operator eksekusi skrip.
- **0 Telemetry:** Tidak mengirim prompt, UUID, screenshot, atau data scene ke server eksternal mana pun.
- **Verifikasi cepat (tanpa membuka Blender):**
  ```powershell
  uv run --with "mcp>=1.26.0,<2" unified_mcp.py --self-test
  ```
  Harus menampilkan `UNIFIED_SELF_TEST_OK tools=15 safe_mode=True design_rules=OK`.

---

## Struktur Repositori

```text
unified-blender-mcp/
├── addon/
│   └── addon.py             # Addon Blender siap install (TCP port 9876, dari mcp-for-blender)
├── unified_mcp.py           # Server MCP utama (stdio + Streamable HTTP /mcp, 15 tools)
├── start.ps1                # Launcher 1-klik + Cloudflare Tunnel / ngrok
├── pyproject.toml           # Metadata paket & dependency (mcp>=1.26.0,<2)
├── vendor/
│   ├── safe_mode.py         # AST allowlist dari ahujasid/mcp-for-blender (GPLv3)
│   └── design_rules.py      # Engine query aturan 3D-print dari seehiong/blender-mcp-bridge (MIT)
├── data/
│   └── design-rules.json    # 760 aturan desain FDM 3D printing (offline)
├── assets/readme/
│   ├── hero.svg             # Header visual README (pure SVG)
│   └── architecture.svg     # Diagram arsitektur 1-port dual-transport (pure SVG)
├── LICENSE                  # GPL-3.0-or-later
└── THIRD_PARTY_NOTICES.md   # Atribusi lisensi kedua repositori referensi
```

---

## Referensi & Kredit

Proyek ini dikembangkan dengan merujuk, menganalisis, dan menggabungkan konsep serta komponen open-source dari dua repositori GitHub berikut:

1. **[ahujasid/mcp-for-blender](https://github.com/ahujasid/mcp-for-blender)** *(GPL-3.0-or-later)*: referensi protokol socket TCP addon Blender (`port 9876`), file `addon/addon.py`, eksekusi `bpy`, integrasi asset library, dan modul keamanan AST `safe_mode.py`.
2. **[seehiong/blender-mcp-bridge](https://github.com/seehiong/blender-mcp-bridge)** *(MIT)*: referensi pola Streamable HTTP `/mcp` untuk konektor remote, structured modeling & 3D-print checks, session recording, serta knowledge base `design_rules.py` dan `data/design-rules.json`.

---

## Lisensi

Didistribusikan di bawah lisensi **GNU General Public License v3.0 (GPL-3.0-or-later)**. Lihat [LICENSE](LICENSE) dan [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
