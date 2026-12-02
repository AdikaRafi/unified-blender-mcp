<p align="center">
  <img src="assets/readme/hero.svg" alt="Unified Blender MCP — Single-port Blender MCP server for Gemini Web, ChatGPT, Claude, Cursor, Antigravity, and n8n" width="100%" />
</p>

**Unified Blender MCP** menggabungkan eksekusi kode & asset library dari [`ahujasid/mcp-for-blender`](https://github.com/ahujasid/mcp-for-blender) dengan structured modeling, 3D-print checks, 760 local FDM design rules, dan Streamable HTTP connector dari [`seehiong/blender-mcp-bridge`](https://github.com/seehiong/blender-mcp-bridge). Semua fitur berjalan lewat **1 port Blender (`9876`)** tanpa telemetry.

## Quickstart

### Prasyarat & Install Addon Blender (Sudah Termasuk di Repo)
1. Clone repo ini:
   ```powershell
   git clone https://github.com/AdikaRafi/unified-blender-mcp.git
   cd unified-blender-mcp
   ```
2. **Install Addon di Blender** (hanya sekali):
   - Buka Blender > **Edit > Preferences > Add-ons > Install from Disk...** (ikon panah kanan atas di Blender 4.2+ atau tombol **Install...** di Blender 3.x/4.1).
   - Pilih file `addon/addon.py` dari repo ini.
   - Centang **Interface: MCP for Blender** untuk mengaktifkannya.
   - Di 3D Viewport tekan `N` > tab **MCP for Blender** > pastikan server aktif di port `9876` (**Start MCP Server**).
3. Install **[uv](https://docs.astral.sh/uv/)** dan **`cloudflared`** (gratis tanpa akun) atau **`ngrok`** jika dipakai lewat Remote Connector (Gemini Web / ChatGPT / n8n):

```powershell
# Install uv & cloudflared di Windows (sekali saja)
winget install --id astral-sh.uv -e
winget install --id Cloudflare.cloudflared -e
```

### 1. Remote Connector (Gemini Web, ChatGPT, n8n)

Jalankan server HTTP `/mcp` beserta Cloudflare Quick Tunnel:

```powershell
powershell -ExecutionPolicy Bypass -File start.ps1
```

Salin URL `https://<random>.trycloudflare.com` yang muncul, tambahkan `/mcp` di belakangnya, lalu masukkan ke:
- **Gemini Web:** *Konektor > + Kustom > URL Server MCP* (`https://<random>.trycloudflare.com/mcp`)
- **n8n / ChatGPT / MCP Remote Client:** arahkan ke URL `/mcp` yang sama.

Opsi `start.ps1`:

```powershell
# Path acak (/mcp-<hex>) agar URL tunnel publik sulit ditebak
powershell -ExecutionPolicy Bypass -File start.ps1 -SecretPath

# Gunakan ngrok sebagai pengganti Cloudflare Tunnel
powershell -ExecutionPolicy Bypass -File start.ps1 -Provider ngrok

# Rekam semua tool call ke file JSON untuk audit atau replay
powershell -ExecutionPolicy Bypass -File start.ps1 -Record session.json

# Jalankan lokal di http://127.0.0.1:9878/mcp tanpa tunnel
powershell -ExecutionPolicy Bypass -File start.ps1 -Provider local
```

### 2. Local IDE & Desktop Client (`stdio`)

Untuk Antigravity, Claude Desktop, Claude Code, Cursor, atau Codex, tambahkan konfigurasi berikut (ganti `/path/to/unified-blender-mcp` dengan lokasi folder repo):

```json
{
  "mcpServers": {
    "unified-blender": {
      "command": "uv",
      "args": [
        "run",
        "--with",
        "mcp>=1.26.0,<2",
        "/path/to/unified-blender-mcp/unified_mcp.py",
        "--transport",
        "stdio"
      ]
    }
  }
}
```

### 3. Verifikasi Lokal (Tanpa Membuka Blender)

```powershell
uv run --with "mcp>=1.26.0,<2" unified_mcp.py --self-test
```

Output yang diharapkan:
```text
UNIFIED_SELF_TEST_OK tools=15 safe_mode=True design_rules=OK
Loaded 760 design rules from .../data/design-rules.json
```

---

## Perbandingan Fitur

| Kemampuan | `mcp-for-blender` | `blender-mcp-bridge` | **Unified Blender MCP** |
| :--- | :---: | :---: | :---: |
| Eksekusi `bpy`/`bmesh` (`execute_blender_code`) | Ya | Tidak | **Ya** (`safe_mode` ON default) |
| Structured modeling, material, 3D-print & export | Tidak | Ya | **Ya** (lewat port `9876`) |
| 760 FDM 3D-print design rules (offline lokal) | Tidak | Ya | **Ya** (`data/design-rules.json`) |
| Asset library (Poly Haven, Poly Pizza, Sketchfab) | Ya | Tidak | **Ya** |
| Streamable HTTP `/mcp` (Gemini Web, ChatGPT, n8n) | Tidak | Ya | **Ya** (bebas `421` tunnel) |
| Native `stdio` (Antigravity, Claude, Cursor) | Ya | Tidak | **Ya** |
| Jumlah port Blender dibutuhkan | 1 (`9876`) | 1 (`8888`) | **1 (`9876`)** |
| Telemetry / Supabase | Opt-in | 0 | **0** |

---

## Arsitektur

<p align="center">
  <img src="assets/readme/architecture.svg" alt="Arsitektur Unified Blender MCP: Remote AI dan Local AI terhubung ke unified_mcp.py lalu ke satu port Blender 9876" width="100%" />
</p>

Semua tool terstruktur (`create_primitive`, `transform_object`, `add_modifier`, `assign_material`, `check_3d_print`, `export_model`) dieksekusi secara deterministik lewat satu socket TCP addon Blender (`127.0.0.1:9876`), sehingga tidak perlu menginstal dua addon atau membuka dua port berbeda.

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

## Keamanan & Privasi

- **`safe_mode` aktif secara default:** `execute_blender_code` melewati validator AST [vendor/safe_mode.py](vendor/safe_mode.py) yang memblokir `os`, `sys`, `subprocess`, `socket`, `numpy`, dunder escape, dan operator eksekusi skrip. Gunakan `--unsafe` hanya di lingkungan lokal tepercaya.
- **0 Telemetry:** Tidak ada pengumpulan prompt, UUID, screenshot, atau koneksi ke Supabase/server eksternal.
- **Keamanan Tunnel Publik:** Gunakan `-SecretPath` agar endpoint memakai path acak (`/mcp-<hex>`), lalu tutup terminal (`Ctrl+C`) setelah selesai.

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

1. **[ahujasid/mcp-for-blender](https://github.com/ahujasid/mcp-for-blender)** *(GPL-3.0-or-later)*: referensi protokol socket TCP addon Blender (`port 9876`), eksekusi `bpy`, integrasi asset library, dan modul keamanan AST `safe_mode.py`.
2. **[seehiong/blender-mcp-bridge](https://github.com/seehiong/blender-mcp-bridge)** *(MIT)*: referensi pola Streamable HTTP `/mcp` untuk konektor remote, structured modeling & 3D-print checks, session recording, serta knowledge base `design_rules.py` dan `data/design-rules.json`.

---

## Lisensi

Didistribusikan di bawah lisensi **GNU General Public License v3.0 (GPL-3.0-or-later)**. Lihat [LICENSE](LICENSE) dan [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
