<div align="center">
  <img src="assets/readme/hero.svg" alt="Unified Blender MCP: Server MCP Blender satu port untuk Gemini Web, ChatGPT, Claude, Cursor, Antigravity, dan n8n" width="100%" />

  <h1>Unified Blender MCP</h1>

  <p>
    Server MCP Blender lintas platform (Windows, macOS, Linux) dengan satu port Blender (<code>9876</code>), transport ganda (<code>stdio</code> dan Streamable HTTP <code>/mcp</code>), 15 tools modeling/3D-print/asset, <code>safe_mode</code> AST default, dan nol telemetry.
  </p>

  <p>
    <a href="LICENSE"><img alt="License GPL-3.0-or-later" src="https://img.shields.io/github/license/AdikaRafi/unified-blender-mcp?style=flat-square" /></a>
    <a href="pyproject.toml"><img alt="Python >=3.10" src="https://img.shields.io/badge/python-%3E%3D3.10-3776AB?style=flat-square&logo=python&logoColor=white" /></a>
    <a href="#daftar-15-tools"><img alt="15 MCP Tools" src="https://img.shields.io/badge/MCP_Tools-15-0F766E?style=flat-square" /></a>
    <a href="#arsitektur"><img alt="Blender Port 9876" src="https://img.shields.io/badge/Blender_Port-9876-EA7600?style=flat-square&logo=blender&logoColor=white" /></a>
  </p>

  <p>
    <a href="#quickstart">Quickstart</a> &middot;
    <a href="#instalasi-windows-macos-linux">Windows / macOS / Linux</a> &middot;
    <a href="#koneksi-ai-client">AI Client</a> &middot;
    <a href="#contoh-prompt--workflow">Contoh Prompt</a> &middot;
    <a href="#daftar-15-tools">15 Tools</a> &middot;
    <a href="#opsi-cli--environment-variables">CLI &amp; Env</a> &middot;
    <a href="#troubleshooting">Troubleshooting</a>
  </p>
</div>

**Unified Blender MCP** menghubungkan **Blender (3.x / 4.x)** ke **Gemini Web, ChatGPT, Claude Desktop, Claude Code, Cursor, Antigravity, Codex, dan n8n** sehingga AI dapat membuat objek 3D, mengatur material Principled BSDF, memeriksa kelayakan 3D printing (berbasis 760 aturan desain FDM offline), mencari asset Poly Haven/Poly Pizza/Sketchfab, hingga mengekspor model (`STL`/`GLB`/`OBJ`/`FBX`) langsung di Blender.

Proyek ini menggabungkan kapabilitas [`ahujasid/mcp-for-blender`](https://github.com/ahujasid/mcp-for-blender#readme) dan [`seehiong/blender-mcp-bridge`](https://github.com/seehiong/blender-mcp-bridge#readme) dalam **satu addon (`addon/addon.py`), satu port Blender (`9876`), dan nol telemetry**.

<details>
  <summary><strong>Daftar Isi</strong></summary>

- [Quickstart](#quickstart)
- [Instalasi (Windows, macOS, Linux)](#instalasi-windows-macos-linux)
- [Pasang Addon Blender](#pasang-addon-blender)
- [Menjalankan Server & Tunnel](#menjalankan-server--tunnel)
- [Koneksi AI Client](#koneksi-ai-client)
- [Contoh Prompt & Workflow](#contoh-prompt--workflow)
- [Perbandingan Fitur](#perbandingan-fitur)
- [Arsitektur](#arsitektur)
- [Daftar 15 Tools](#daftar-15-tools)
- [Opsi CLI & Environment Variables](#opsi-cli--environment-variables)
- [Keamanan, Privasi & Batasan](#keamanan-privasi--batasan)
- [Troubleshooting](#troubleshooting)
- [Struktur Repositori](#struktur-repositori)
- [Kontribusi, Referensi & Lisensi](#kontribusi-referensi--lisensi)

</details>

---

## Quickstart

Prasyarat: **Python 3.10+**, [`uv`](https://docs.astral.sh/uv/), **Blender 3.x / 4.x**, dan `cloudflared` (hanya jika menghubungkan AI web remote seperti Gemini Web/ChatGPT).

```bash
# 1. Clone repo (atau Download ZIP dari GitHub)
git clone https://github.com/AdikaRafi/unified-blender-mcp.git
cd unified-blender-mcp

# 2. Verifikasi server tanpa membuka Blender
uv run --with "mcp>=1.26.0,<2" unified_mcp.py --self-test
# Output: UNIFIED_SELF_TEST_OK tools=15 safe_mode=True design_rules=OK
```

Selanjutnya:
1. Pasang [`addon/addon.py`](addon/addon.py) di Blender, tekan `N` > tab **MCP for Blender** > **Start MCP Server** (port `9876`).
2. Jalankan mode **HTTP + Tunnel** (untuk Gemini Web / ChatGPT / n8n) atau hubungkan langsung lewat **`stdio`** (untuk Claude Desktop / Claude Code / Cursor / Antigravity / Codex).

---

## Instalasi (Windows, macOS, Linux)

### 1. Ambil Kode Proyek

- **Via Git (semua OS):**
  ```bash
  git clone https://github.com/AdikaRafi/unified-blender-mcp.git
  cd unified-blender-mcp
  ```
- **Tanpa Git (pemula):** klik tombol **Code** > **Download ZIP** di GitHub, lalu ekstrak ke folder lokal (misalnya `D:\BlenderMCP\` di Windows atau `~/BlenderMCP/` di macOS/Linux).

### 2. Install `uv` dan `cloudflared`

`cloudflared` hanya diperlukan untuk AI web remote (Gemini Web / ChatGPT). Untuk AI lokal (`stdio`), cukup install `uv`.

<details open>
  <summary><strong>Windows (PowerShell)</strong></summary>

```powershell
winget install --id astral-sh.uv -e
winget install --id Cloudflare.cloudflared -e
```

> [!IMPORTANT]
> Setelah `winget install` selesai, **tutup PowerShell** lalu buka jendela PowerShell baru agar perintah `uv` dan `cloudflared` terbaca oleh Windows.

*(Opsional ngrok: `winget install --id Ngrok.Ngrok -e` lalu `ngrok config add-authtoken <TOKEN>`.)*

</details>

<details>
  <summary><strong>macOS (Homebrew)</strong></summary>

```bash
brew install uv
brew install cloudflared
```

*(Opsional tanpa Homebrew untuk `uv`: `curl -LsSf https://astral.sh/uv/install.sh | sh`. Opsional ngrok: `brew install ngrok`.)*

</details>

<details>
  <summary><strong>Linux (Ubuntu / Debian / Arch / Fedora)</strong></summary>

```bash
# Install uv
curl -LsSf https://astral.sh/uv/install.sh | sh
source "$HOME/.local/bin/env"

# Install cloudflared (Debian/Ubuntu)
curl -fsSL https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-amd64.deb -o /tmp/cloudflared.deb
sudo dpkg -i /tmp/cloudflared.deb
```

Untuk Arch Linux: `sudo pacman -S uv cloudflared`. Untuk ARM64 / distro lain, unduh binary resmi dari [Cloudflare cloudflared releases](https://github.com/cloudflare/cloudflared/releases).

</details>

---

## Pasang Addon Blender

Langkah ini sama untuk Windows, macOS, dan Linux (cukup sekali saja):

1. Buka **Blender** > **Edit** > **Preferences** > **Add-ons**.
2. Install file [`addon/addon.py`](addon/addon.py):
   - **Blender 4.2+:** klik ikon panah kecil di pojok kanan atas panel Add-ons > **Install from Disk...**
   - **Blender 3.x / 4.1:** klik tombol **Install...** di kanan atas.
3. Pilih `addon/addon.py` dari folder proyek > klik **Install Add-on**.
4. Centang kotak **Interface: MCP for Blender** agar aktif.
5. Di 3D Viewport, tekan **`N`** > klik tab **MCP for Blender** > pastikan port **`9876`** > klik **Start MCP Server**.

---

## Menjalankan Server & Tunnel

### Windows (1-Klik via `start.ps1`)

Buka folder proyek di File Explorer, ketik `powershell` di address bar > Enter, lalu jalankan:

```powershell
powershell -ExecutionPolicy Bypass -File start.ps1
```

> [!TIP]
> Gunakan `-SecretPath` untuk endpoint acak (`/mcp-<hex>`), `-Provider ngrok` untuk ngrok, atau `-Provider local` untuk menjalankan HTTP lokal (`127.0.0.1:9878/mcp`) tanpa tunnel.

### macOS & Linux (2 Terminal atau Background)

Jalankan server Streamable HTTP di Terminal 1:

```bash
uv run --with "mcp>=1.26.0,<2" unified_mcp.py --transport http --port 9878
```

*(Tambahkan `--secret-path` jika ingin URL acak `/mcp-<hex>`.)*

Lalu buka Cloudflare Quick Tunnel di Terminal 2:

```bash
cloudflared tunnel --url http://127.0.0.1:9878
```

Salin URL `https://<random-subdomain>.trycloudflare.com` yang muncul di terminal dan biarkan kedua proses tetap berjalan selama sesi AI + Blender aktif.

---

## Koneksi AI Client

### A. Gemini Web (`gemini.google.com`)

1. Buka [gemini.google.com](https://gemini.google.com) > **Setelan / Konektor** > **+ Kustom** (Server MCP).
2. Masukkan URL tunnel dan **tambahkan `/mcp` di belakangnya** (tanpa garis miring di akhir):
   ```text
   https://contoh-random-kata.trycloudflare.com/mcp
   ```
   *(Jika memakai `--secret-path` / `-SecretPath`, gunakan path `/mcp-xxxxxxxx` persis seperti yang tercetak di terminal.)*
3. Selesaikan koneksi dan uji dengan prompt di bagian [Contoh Prompt & Workflow](#contoh-prompt--workflow).

### B. ChatGPT, n8n, atau Remote MCP Client Lain

Gunakan URL yang sama (`https://<domain-tunnel>/mcp`) dengan transport **Streamable HTTP**.

### C. Claude Code (CLI 1-Perintah, Semua OS)

```bash
claude mcp add unified-blender -- uv run --with "mcp>=1.26.0,<2" /ABSOLUTE/PATH/TO/unified-blender-mcp/unified_mcp.py --transport stdio
```

### D. Claude Desktop, Cursor, Antigravity, atau Codex (Lokal `stdio`)

Client desktop/IDE di mesin yang sama tidak membutuhkan tunnel. Tambahkan konfigurasi berikut (sesuaikan path absolut folder proyek):

- **Lokasi config Claude Desktop:**
  - Windows: `%APPDATA%\Claude\claude_desktop_config.json`
  - macOS: `~/Library/Application Support/Claude/claude_desktop_config.json`
  - Linux: `~/.config/Claude/claude_desktop_config.json`

```json
{
  "mcpServers": {
    "unified-blender": {
      "command": "uv",
      "args": [
        "run",
        "--with",
        "mcp>=1.26.0,<2",
        "/ABSOLUTE/PATH/TO/unified-blender-mcp/unified_mcp.py",
        "--transport",
        "stdio"
      ]
    }
  }
}
```

*(Di Windows gunakan forward slash, misalnya `D:/BlenderMCP/unified-blender-mcp/unified_mcp.py`.)*

---

## Contoh Prompt & Workflow

| Skenario | Contoh Prompt ke AI | Tools yang Terlibat |
| :--- | :--- | :--- |
| **Modeling & Material** | *"Cek isi scene sekarang, buat meja kayu 1.2m x 0.6m dengan 4 kaki, beri bevel halus dan material kayu cokelat, lalu ambil viewport screenshot."* | `get_scene_info`, `create_primitive`, `add_modifier`, `assign_material`, `get_viewport_screenshot` |
| **Cek 3D Print (FDM)** | *"Cari aturan toleransi snap-fit untuk PLA, lalu periksa apakah objek `Enclosure` sudah watertight dan bebas overhang bermasalah."* | `query_design_rules`, `check_3d_print` |
| **Asset Library** | *"Cari tekstur kayu oak di Poly Haven dan impor ke scene aktif."* | `search_assets`, `import_asset` |
| **Export Produksi** | *"Ekspor objek `Enclosure` ke `exports/enclosure.stl` dan seluruh scene ke `exports/scene.glb`."* | `export_model` |

**Rekam Sesi ke JSON (`--record`):**
```bash
uv run --with "mcp>=1.26.0,<2" unified_mcp.py --transport http --record logs/session.json
```
Semua panggilan tool beserta timestamp dan argumennya disimpan ke `logs/session.json` untuk audit atau reproduksi.

---

## Perbandingan Fitur

| Kemampuan | `mcp-for-blender` | `blender-mcp-bridge` | **Unified Blender MCP** |
| :--- | :---: | :---: | :---: |
| Eksekusi `bpy`/`bmesh` (`execute_blender_code`) | Ya | Tidak | **Ya** (`safe_mode` ON default) |
| Structured modeling, material, 3D-print & export | Tidak | Ya | **Ya** (lewat port `9876`) |
| 760 FDM 3D-print design rules (offline lokal) | Tidak | Ya | **Ya** (`data/design-rules.json`) |
| Asset library (Poly Haven, Poly Pizza, Sketchfab) | Ya | Tidak | **Ya** |
| Streamable HTTP `/mcp` (Gemini Web, ChatGPT, n8n) | Tidak | Ya | **Ya** (siap tunnel, bebas `421`) |
| Native `stdio` (Antigravity, Claude, Cursor, Codex) | Ya | Tidak | **Ya** |
| Session command recording (`--record`) | Tidak | Ya | **Ya** |
| Jumlah port Blender dibutuhkan | 1 (`9876`) | 1 (`8888`) | **1 (`9876`)** |
| Telemetry / Supabase | Opt-in | 0 | **0** |

---

## Arsitektur

<div align="center">
  <img src="assets/readme/architecture.svg" alt="Arsitektur Unified Blender MCP: Remote AI dan Local AI terhubung ke unified_mcp.py lalu ke satu port Blender 9876" width="100%" />
</div>

Seluruh tool terstruktur (`create_primitive`, `transform_object`, `add_modifier`, `assign_material`, `check_3d_print`, `export_model`) berjalan deterministik melalui satu socket TCP addon Blender (`127.0.0.1:9876`) dengan proteksi thread lock (`_blender_lock`) dan timeout respons 180 detik, sehingga cukup satu addon dan satu port saja.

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
| `list_design_topics` | Daftar 9 topik (`modeling`: 451, `tolerances`: 127, `orientation`: 62, `supports`: 59, `materials`: 18, `slicer`: 18, `hardware`: 15, `post-processing`: 6, `bed-adhesion`: 4) |

---

## Opsi CLI & Environment Variables

<details>
  <summary><strong>Flag <code>unified_mcp.py</code>, parameter <code>start.ps1</code>, dan Environment Variables</strong></summary>

### `unified_mcp.py`

| Flag | Default | Fungsi |
| :--- | :--- | :--- |
| `--transport {http,stdio}` | `http` | Mode transport MCP (`http` untuk remote/tunnel, `stdio` untuk desktop/IDE) |
| `--port PORT` | `9878` | Port HTTP lokal saat `--transport http` |
| `--path PATH` | `/mcp` | Endpoint path HTTP MCP |
| `--secret-path` | `False` | Gunakan path acak `/mcp-<hex>` untuk tunnel publik |
| `--blender-host HOST` | `127.0.0.1` | Host socket addon Blender |
| `--blender-port PORT` | `9876` | Port socket addon Blender |
| `--unsafe` | `False` | Matikan AST allowlist `safe_mode.py` (hanya untuk lingkungan lokal tepercaya) |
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

### Environment Variables

| Variable | Default | Fungsi |
| :--- | :--- | :--- |
| `BLENDER_HOST` | `127.0.0.1` | Override host TCP addon Blender |
| `BLENDER_PORT` | `9876` | Override port TCP addon Blender |
| `DESIGN_RULES_PATH` | `./data/design-rules.json` | Path kustom database aturan desain 3D printing |

</details>

---

## Keamanan, Privasi & Batasan

### Model Keamanan `safe_mode`

`execute_blender_code` otomatis melewati validator AST [`vendor/safe_mode.py`](vendor/safe_mode.py) untuk melindungi dari *prompt injection* (misalnya teks berbahaya di deskripsi asset eksternal):

- **Diizinkan:** `bpy`, `bmesh`, `mathutils`, modul stdlib Python murni, render (`bpy.ops.render.*`), simpan/buka `.blend`, dan operator import/export.
- **Diblokir:** `os`, `sys`, `subprocess`, `socket`, `eval`/`exec`/`compile`/`open`, dunder escape (`__subclasses__`/`__globals__`), persistensi (`bpy.app.handlers`, `bpy.app.timers`, drivers), serta operator eksekusi/instalasi (`bpy.ops.script.*`, `bpy.ops.text.*`, `bpy.ops.preferences.*`, `bpy.ops.extensions.*`, `wm.append`/`wm.link`).
- **0 Telemetry:** Tidak mengirim prompt, UUID, screenshot, atau data scene ke server pihak ketiga mana pun.

### Batasan (Limitations)

- **Lingkup `safe_mode`:** Validator menjaga jalur MCP (`unified_mcp.py`), bukan OS sandbox penuh di sekitar proses Blender. Port TCP addon (`127.0.0.1:9876`) tetap menerima koneksi lokal mentah di mesin yang sama.
- **Satu Koneksi Aktif per Operasi:** Koneksi ke Blender menggunakan lock sinkron (`_blender_lock`) dengan timeout respons 180 detik; operasi berat yang melewati 180 detik akan timeout.
- **Launcher Otomatis Tunnel:** `start.ps1` hanya untuk Windows; pengguna macOS dan Linux menjalankan `uv run` dan `cloudflared` secara terpisah seperti di bagian [Menjalankan Server & Tunnel](#menjalankan-server--tunnel).

### Verifikasi Cepat (Tanpa Blender)

```bash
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
| `'uv'` atau `'cloudflared' is not recognized` / `command not found` | Buka ulang terminal setelah instalasi. Di Linux, jalankan `source "$HOME/.local/bin/env"`. |
| `Unable to reach the origin service ... 127.0.0.1:9878` | Pastikan `unified_mcp.py --transport http` sudah berjalan dan tidak ada proses lain memakai port `9878`. |
| AI menjawab `Blender connection error (127.0.0.1:9876)` | Blender belum terbuka atau addon belum aktif. Tekan `N` di Blender > tab **MCP for Blender** > **Start MCP Server**. |
| Gemini Web gagal konek ke URL | Pastikan URL diawali `https://` dan diakhiri `/mcp` (bukan `/` dan bukan `/mcp/`), serta tunnel masih aktif. |
| `Safe mode blocked: ...` | Validator `safe_mode` memblokir modul/operator terlarang (`os`, `subprocess`, dll.). Minta AI menulis ulang hanya dengan `bpy`/`bmesh`. |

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
│   └── design-rules.json    # 760 aturan desain FDM 3D printing (9 topik, offline)
├── assets/readme/
│   ├── hero.svg             # Header visual README (SVG)
│   └── architecture.svg     # Diagram arsitektur 1-port dual-transport (SVG)
├── LICENSE                  # GPL-3.0-or-later
└── THIRD_PARTY_NOTICES.md   # Atribusi lisensi kedua repositori referensi
```

---

## Kontribusi, Referensi & Lisensi

### Kontribusi

Pull request dan laporan bug diterima melalui [GitHub Issues](https://github.com/AdikaRafi/unified-blender-mcp/issues). Sebelum mengirim PR, pastikan `uv run --with "mcp>=1.26.0,<2" unified_mcp.py --self-test` lulus tanpa error.

### Referensi & Kredit

1. **[ahujasid/mcp-for-blender](https://github.com/ahujasid/mcp-for-blender#readme)** *(GPL-3.0-or-later)*: protokol socket TCP addon Blender (`port 9876`), `addon/addon.py`, eksekusi `bpy`, asset library, dan validator AST `safe_mode.py`.
2. **[seehiong/blender-mcp-bridge](https://github.com/seehiong/blender-mcp-bridge#readme)** *(MIT)*: pola Streamable HTTP `/mcp`, structured modeling & 3D-print checks, session recording, serta `design_rules.py` dan `data/design-rules.json`.

### Lisensi

Didistribusikan di bawah lisensi **GNU General Public License v3.0 (GPL-3.0-or-later)**. Lihat [LICENSE](LICENSE) dan [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
