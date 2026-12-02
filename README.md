<div align="center">
  <img src="assets/readme/hero.svg" alt="Unified Blender MCP: Server MCP Blender satu port untuk Gemini Web, ChatGPT, Claude, Cursor, Antigravity, dan n8n" width="100%" />

  <h1>Unified Blender MCP</h1>

  <p>
    Server MCP Blender satu port (<code>9876</code>) dengan transport ganda (<code>stdio</code> dan Streamable HTTP <code>/mcp</code>), 15 tools modeling/3D-print/asset, <code>safe_mode</code> AST aktif default, dan nol telemetry.
  </p>

  <p>
    <a href="LICENSE"><img alt="License GPL-3.0-or-later" src="https://img.shields.io/github/license/AdikaRafi/unified-blender-mcp?style=flat-square" /></a>
    <a href="pyproject.toml"><img alt="Python >=3.10" src="https://img.shields.io/badge/python-%3E%3D3.10-3776AB?style=flat-square&logo=python&logoColor=white" /></a>
    <a href="#daftar-15-tools"><img alt="15 MCP Tools" src="https://img.shields.io/badge/MCP_Tools-15-0F766E?style=flat-square" /></a>
    <a href="#arsitektur"><img alt="Blender Port 9876" src="https://img.shields.io/badge/Blender_Port-9876-EA7600?style=flat-square&logo=blender&logoColor=white" /></a>
  </p>

  <p>
    <a href="#quickstart-developer">Quickstart</a> &middot;
    <a href="#panduan-pemula-windows">Panduan Pemula (Windows)</a> &middot;
    <a href="#koneksi-ai-client">Koneksi AI Client</a> &middot;
    <a href="#daftar-15-tools">15 Tools</a> &middot;
    <a href="#opsi-cli--launcher">Opsi CLI</a> &middot;
    <a href="#troubleshooting">Troubleshooting</a>
  </p>
</div>

**Unified Blender MCP** menghubungkan **Blender** ke **Gemini Web, ChatGPT, Claude, Cursor, Antigravity, dan n8n** sehingga AI dapat membuat objek 3D, mengatur material, memeriksa kelayakan 3D printing (760 aturan desain FDM offline), mencari asset Poly Haven/Poly Pizza/Sketchfab, hingga mengekspor model (`STL`/`GLB`/`OBJ`/`FBX`) langsung di Blender.

Proyek ini menggabungkan kapabilitas [`ahujasid/mcp-for-blender`](https://github.com/ahujasid/mcp-for-blender#readme) dan [`seehiong/blender-mcp-bridge`](https://github.com/seehiong/blender-mcp-bridge#readme) dalam **satu addon (`addon/addon.py`), satu port Blender (`9876`), dan nol telemetry**.

<details>
  <summary><strong>Daftar Isi</strong></summary>

- [Quickstart Developer](#quickstart-developer)
- [Panduan Pemula (Windows)](#panduan-pemula-windows)
- [Koneksi AI Client](#koneksi-ai-client)
- [Perbandingan Fitur](#perbandingan-fitur)
- [Arsitektur](#arsitektur)
- [Daftar 15 Tools](#daftar-15-tools)
- [Opsi CLI & Launcher](#opsi-cli--launcher)
- [Keamanan, Privasi & Verifikasi](#keamanan-privasi--verifikasi)
- [Troubleshooting](#troubleshooting)
- [Struktur Repositori](#struktur-repositori)
- [Referensi & Lisensi](#referensi--lisensi)

</details>

---

## Quickstart Developer

Prasyarat: **Python 3.10+**, [`uv`](https://docs.astral.sh/uv/), **Blender 3.x / 4.x**, dan `cloudflared` (hanya untuk koneksi remote web seperti Gemini Web/ChatGPT).

```powershell
# 1. Clone repo
git clone https://github.com/AdikaRafi/unified-blender-mcp.git
cd unified-blender-mcp

# 2. Verifikasi server tanpa membuka Blender
uv run --with "mcp>=1.26.0,<2" unified_mcp.py --self-test
# Output: UNIFIED_SELF_TEST_OK tools=15 safe_mode=True design_rules=OK

# 3. Install addon/addon.py di Blender -> tekan N -> tab MCP for Blender -> Start MCP Server (port 9876)

# 4. Jalankan Streamable HTTP + Cloudflare Quick Tunnel (Windows)
powershell -ExecutionPolicy Bypass -File start.ps1
```

Untuk client lokal (`stdio`) seperti Claude Desktop, Cursor, atau Antigravity, langsung lompat ke [Koneksi Lokal (`stdio`)](#c-antigravity-claude-desktop-claude-code-cursor-atau-codex-lokal-stdio).

---

## Panduan Pemula (Windows)

Ikuti langkah 1 sampai 4 secara berurutan. Tidak perlu paham coding dan tidak wajib memasang Git.

### Langkah 1: Download Proyek

- **Cara termudah (tanpa Git):** klik tombol hijau **Code** > **Download ZIP**, lalu ekstrak `unified-blender-mcp-main.zip` ke folder mana saja (misalnya `D:\BlenderMCP\`).
- **Atau via Git:**
  ```powershell
  git clone https://github.com/AdikaRafi/unified-blender-mcp.git
  ```

### Langkah 2: Install `uv` dan `cloudflared` (Sekali Saja)

Buka **PowerShell** (Start > ketik `PowerShell` > Enter), lalu jalankan:

```powershell
winget install --id astral-sh.uv -e
winget install --id Cloudflare.cloudflared -e
```

- `uv` menjalankan server Python dan dependensi `mcp` otomatis.
- `cloudflared` membuat URL HTTPS sementara gratis (tanpa akun) agar Gemini Web / ChatGPT bisa terhubung ke Blender lokal.

> [!IMPORTANT]
> Setelah kedua instalasi selesai, **tutup jendela PowerShell** lalu buka jendela PowerShell baru agar perintah `uv` dan `cloudflared` terbaca oleh Windows.

<details>
  <summary><strong>Opsional: Pakai ngrok sebagai pengganti Cloudflare</strong></summary>

```powershell
winget install --id Ngrok.Ngrok -e
ngrok config add-authtoken <TOKEN_ANDA>
```

</details>

### Langkah 3: Pasang Addon di Blender (Sekali Saja)

Addon sudah tersedia di [`addon/addon.py`](addon/addon.py):

1. Buka **Blender** > **Edit** > **Preferences** > **Add-ons**.
2. Install addon:
   - **Blender 4.2+:** klik ikon panah kecil di pojok kanan atas panel Add-ons > **Install from Disk...**
   - **Blender 3.x / 4.1:** klik tombol **Install...** di kanan atas.
3. Pilih file `addon/addon.py` dari folder proyek > klik **Install Add-on**.
4. Centang **Interface: MCP for Blender** agar aktif.
5. Di 3D Viewport, tekan **`N`** > buka tab **MCP for Blender** > pastikan port **`9876`** > klik **Start MCP Server**.

### Langkah 4: Jalankan Bridge & Tunnel

1. Buka folder proyek di File Explorer, klik address bar, ketik **`powershell`**, lalu tekan **Enter**.
2. Jalankan:
   ```powershell
   powershell -ExecutionPolicy Bypass -File start.ps1
   ```
3. Tunggu hingga muncul link Cloudflare seperti:
   ```text
   https://contoh-random-kata.trycloudflare.com
   ```
4. **Biarkan jendela PowerShell tetap terbuka** selama memakai AI + Blender. Tekan `Ctrl + C` untuk berhenti.

> [!TIP]
> Untuk link publik dengan path acak (`/mcp-<hex>`), jalankan `powershell -ExecutionPolicy Bypass -File start.ps1 -SecretPath`. Untuk ngrok, gunakan `-Provider ngrok`.

---

## Koneksi AI Client

### A. Gemini Web (`gemini.google.com`)

1. Buka [gemini.google.com](https://gemini.google.com) > **Setelan / Konektor** > **+ Kustom** (Server MCP).
2. Masukkan URL tunnel dari Langkah 4 dan **tambahkan `/mcp` di belakangnya** (tanpa garis miring di akhir):
   ```text
   https://contoh-random-kata.trycloudflare.com/mcp
   ```
   *(Jika memakai `-SecretPath`, gunakan path `/mcp-xxxxxxxx` persis seperti yang tercetak di PowerShell.)*
3. Selesaikan koneksi, lalu uji dengan prompt pertama:
   > "Cek isi scene Blender saya sekarang, lalu buat meja kayu sederhana dengan 4 kaki dan beri warna cokelat."

### B. ChatGPT, n8n, atau Remote MCP Client Lain

Gunakan URL yang sama (`https://<domain-tunnel>/mcp`) dengan transport **Streamable HTTP**.

### C. Antigravity, Claude Desktop, Claude Code, Cursor, atau Codex (Lokal `stdio`)

Aplikasi AI di komputer yang sama tidak membutuhkan tunnel. Tambahkan konfigurasi berikut ke file pengaturan MCP client (sesuaikan path folder Anda):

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

## Perbandingan Fitur

| Kemampuan | `mcp-for-blender` | `blender-mcp-bridge` | **Unified Blender MCP** |
| :--- | :---: | :---: | :---: |
| Eksekusi `bpy`/`bmesh` (`execute_blender_code`) | Ya | Tidak | **Ya** (`safe_mode` ON default) |
| Structured modeling, material, 3D-print & export | Tidak | Ya | **Ya** (lewat port `9876`) |
| 760 FDM 3D-print design rules (offline lokal) | Tidak | Ya | **Ya** (`data/design-rules.json`) |
| Asset library (Poly Haven, Poly Pizza, Sketchfab) | Ya | Tidak | **Ya** |
| Streamable HTTP `/mcp` (Gemini Web, ChatGPT, n8n) | Tidak | Ya | **Ya** (siap tunnel, bebas `421`) |
| Native `stdio` (Antigravity, Claude, Cursor) | Ya | Tidak | **Ya** |
| Session command recording (`--record`) | Tidak | Ya | **Ya** |
| Jumlah port Blender dibutuhkan | 1 (`9876`) | 1 (`8888`) | **1 (`9876`)** |
| Telemetry / Supabase | Opt-in | 0 | **0** |

---

## Arsitektur

<div align="center">
  <img src="assets/readme/architecture.svg" alt="Arsitektur Unified Blender MCP: Remote AI dan Local AI terhubung ke unified_mcp.py lalu ke satu port Blender 9876" width="100%" />
</div>

Seluruh tool terstruktur (`create_primitive`, `transform_object`, `add_modifier`, `assign_material`, `check_3d_print`, `export_model`) berjalan deterministik melalui satu socket TCP addon Blender (`127.0.0.1:9876`) dengan proteksi thread lock dan timeout respons 180 detik, sehingga cukup satu addon dan satu port saja.

---

## Daftar 15 Tools

### Core, Visual & Asset Libraries (berbasis `mcp-for-blender`)

| Tool | Fungsi |
| :--- | :--- |
| `get_scene_info` | Ringkasan scene Blender aktif (objek, lampu, kamera, material) |
| `get_object_info` | Detail transform, mesh, dan material satu objek |
| `execute_blender_code` | Eksekusi Python `bpy`/`bmesh` (dijaga AST allowlist `safe_mode` default) |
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
| `query_design_rules` | Cari 760 aturan desain FDM 3D printing secara lokal (tanpa membuka Blender) |
| `list_design_topics` | Daftar topik dan jumlah aturan desain 3D printing |

---

## Opsi CLI & Launcher

<details>
  <summary><strong>Flag <code>unified_mcp.py</code> dan parameter <code>start.ps1</code></strong></summary>

### `unified_mcp.py`

| Flag | Default | Fungsi |
| :--- | :--- | :--- |
| `--transport {http,stdio}` | `http` | Mode transport MCP (`http` untuk remote/tunnel, `stdio` untuk desktop/IDE) |
| `--port PORT` | `9878` | Port HTTP lokal saat `--transport http` |
| `--path PATH` | `/mcp` | Endpoint path HTTP MCP |
| `--secret-path` | `False` | Gunakan path acak `/mcp-<hex>` untuk tunnel publik |
| `--blender-host HOST` | `127.0.0.1` | Host socket addon Blender |
| `--blender-port PORT` | `9876` | Port socket addon Blender |
| `--unsafe` | `False` | Matikan AST allowlist `safe_mode.py` (gunakan hanya di lingkungan lokal tepercaya) |
| `--record FILE.json` | none | Rekam urutan tool call sesi ke file JSON |
| `--self-test` | `False` | Jalankan verifikasi mandiri tanpa membuka Blender |

### `start.ps1` (Windows)

| Parameter | Default | Fungsi |
| :--- | :--- | :--- |
| `-Provider` | `cloudflare` | Pilih `cloudflare`, `ngrok`, atau `local` (HTTP lokal tanpa tunnel) |
| `-Port` | `9878` | Port HTTP lokal `unified_mcp.py` |
| `-BlenderPort` | `9876` | Port socket addon Blender |
| `-SecretPath` | `$false` | Aktifkan `--secret-path` |
| `-Record` | `""` | Path file JSON untuk merekam sesi |

</details>

---

## Keamanan, Privasi & Verifikasi

- **`safe_mode` aktif default:** `execute_blender_code` melewati validator AST [`vendor/safe_mode.py`](vendor/safe_mode.py) yang memblokir `os`, `sys`, `subprocess`, `socket`, `numpy`, dan operator eksekusi skrip.
- **0 Telemetry:** Tidak mengirim prompt, UUID, screenshot, atau data scene ke server eksternal mana pun.
- **Verifikasi cepat (tanpa Blender):**
  ```powershell
  uv run --with "mcp>=1.26.0,<2" unified_mcp.py --self-test
  ```
  Output yang diharapkan:
  ```text
  Loaded 760 design rules from .../data/design-rules.json
  UNIFIED_SELF_TEST_OK tools=15 safe_mode=True design_rules=OK
  ```

---

## Troubleshooting

| Masalah | Penyebab & Solusi |
| :--- | :--- |
| `'git' is not recognized` | Gunakan **Download ZIP** pada Langkah 1. |
| `'uv'` atau `'cloudflared' is not recognized` | Tutup PowerShell lalu buka ulang setelah `winget install`. Jika masih gagal, restart Windows. |
| `Unable to reach the origin service ... 127.0.0.1:9878` | Pastikan tidak ada proses lain memakai port `9878` dan cek log error di atas baris tunnel. |
| AI menjawab `Blender connection error (127.0.0.1:9876)` | Blender belum terbuka atau addon belum aktif. Tekan `N` di Blender > tab **MCP for Blender** > **Start MCP Server**. |
| Gemini Web gagal konek ke URL | Pastikan URL diawali `https://` dan diakhiri `/mcp` (bukan `/` dan bukan `/mcp/`), serta jendela `start.ps1` masih berjalan. |
| `Safe mode blocked: ...` | Validator `safe_mode` memblokir modul terlarang (`os`, `subprocess`, dll.). Minta AI menulis ulang hanya dengan `bpy`/`bmesh`. |

---

## Struktur Repositori

```text
unified-blender-mcp/
├── addon/
│   └── addon.py             # Addon Blender siap install (TCP port 9876)
├── unified_mcp.py           # Server MCP utama (stdio + Streamable HTTP /mcp, 15 tools)
├── start.ps1                # Launcher Windows + Cloudflare Tunnel / ngrok / local
├── pyproject.toml           # Metadata paket & dependensi (mcp>=1.26.0,<2)
├── vendor/
│   ├── safe_mode.py         # AST allowlist dari ahujasid/mcp-for-blender (GPLv3)
│   └── design_rules.py      # Engine query aturan 3D-print dari seehiong/blender-mcp-bridge (MIT)
├── data/
│   └── design-rules.json    # 760 aturan desain FDM 3D printing (offline)
├── assets/readme/
│   ├── hero.svg             # Header visual README (SVG)
│   └── architecture.svg     # Diagram arsitektur 1-port dual-transport (SVG)
├── LICENSE                  # GPL-3.0-or-later
└── THIRD_PARTY_NOTICES.md   # Atribusi lisensi kedua repositori referensi
```

---

## Referensi & Lisensi

Dikembangkan dengan merujuk dan menggabungkan komponen open-source dari dua repositori berikut:

1. **[ahujasid/mcp-for-blender](https://github.com/ahujasid/mcp-for-blender#readme)** *(GPL-3.0-or-later)*: protokol socket TCP addon Blender (`port 9876`), `addon/addon.py`, eksekusi `bpy`, asset library, dan validator AST `safe_mode.py`.
2. **[seehiong/blender-mcp-bridge](https://github.com/seehiong/blender-mcp-bridge#readme)** *(MIT)*: pola Streamable HTTP `/mcp`, structured modeling & 3D-print checks, session recording, serta `design_rules.py` dan `data/design-rules.json`.

Didistribusikan di bawah lisensi **GNU General Public License v3.0 (GPL-3.0-or-later)**. Lihat [LICENSE](LICENSE) dan [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
