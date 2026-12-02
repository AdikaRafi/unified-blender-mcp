<p align="center">
  <img src="assets/readme/hero.svg" alt="Unified Blender MCP — Single-port Blender MCP server for Gemini Web, ChatGPT, Claude, Cursor, Antigravity, and n8n" width="100%" />
</p>

**Unified Blender MCP** menggabungkan eksekusi kode & asset library dari [`ahujasid/mcp-for-blender`](https://github.com/ahujasid/mcp-for-blender) dengan structured modeling, 3D-print checks, 760 FDM design rules, dan Streamable HTTP dari [`seehiong/blender-mcp-bridge`](https://github.com/seehiong/blender-mcp-bridge). Semua fitur berjalan lewat **1 port Blender (`9876`)** tanpa telemetry.

## Perbandingan Fitur

| Fitur | `mcp-for-blender` | `blender-mcp-bridge` | **Unified Blender MCP** |
| :--- | :---: | :---: | :---: |
| Eksekusi `bpy`/`bmesh` (`execute_blender_code`) | ✅ | ❌ | ✅ (`safe_mode` ON default) |
| Structured modeling, material, 3D-print & export | ❌ | ✅ | ✅ (lewat port `9876`) |
| 760 FDM 3D-print design rules (offline lokal) | ❌ | ✅ | ✅ (`data/design-rules.json`) |
| Asset libraries (Poly Haven, Poly Pizza, Sketchfab) | ✅ | ❌ | ✅ |
| Remote Connector **Streamable HTTP `/mcp`** | ❌ | ✅ | ✅ (Cloudflare/ngrok ready) |
| Local **stdio** (Antigravity, Claude, Cursor, Codex) | ✅ | ❌ | ✅ |
| Port Blender dibutuhkan | 1 (`9876`) | 1 (`8888`) | **1 (`9876`)** |
| Telemetry / Supabase | Opt-in | 0 | **0** |

## Arsitektur

<p align="center">
  <img src="assets/readme/architecture.svg" alt="Arsitektur Unified Blender MCP: Remote AI dan Local AI terhubung ke unified_mcp.py lalu ke satu port Blender 9876" width="100%" />
</p>

Tool terstruktur (`create_primitive`, `transform_object`, `add_modifier`, `assign_material`, `check_3d_print`, `export_model`) berjalan lewat socket TCP addon Blender yang sama (`127.0.0.1:9876`). Cukup pasang satu addon dan buka satu port di Blender.

## Quickstart

### Prasyarat
- **Blender** dengan addon **MCP for Blender** aktif di port `9876` (`N` → tab **MCP for Blender** → **Start MCP Server**).
- **[uv](https://docs.astral.sh/uv/)** untuk menjalankan Python dan `mcp>=1.26.0,<2` tanpa pip install global.
- **`cloudflared`** (tanpa akun) atau **`ngrok`** jika ingin pakai Remote Connector (Gemini Web / ChatGPT / n8n).

```powershell
winget install --id astral-sh.uv -e
winget install --id Cloudflare.cloudflared -e
```

### 1. Remote Connector (Gemini Web / ChatGPT / n8n)

```powershell
powershell -ExecutionPolicy Bypass -File start.ps1
```

Salin URL `https://<random>.trycloudflare.com` yang muncul, tambahkan `/mcp`, lalu masukkan ke **Gemini Web → Konektor → + Kustom → URL Server MCP** (`https://<random>.trycloudflare.com/mcp`).

Opsi tambahan:

```powershell
# Path acak (/mcp-<hex>) agar URL tunnel publik sulit ditebak
powershell -ExecutionPolicy Bypass -File start.ps1 -SecretPath

# Gunakan ngrok sebagai pengganti Cloudflare Tunnel
powershell -ExecutionPolicy Bypass -File start.ps1 -Provider ngrok

# Rekam semua tool call ke file JSON
powershell -ExecutionPolicy Bypass -File start.ps1 -Record session.json

# Jalankan lokal saja di http://127.0.0.1:9878/mcp tanpa tunnel
powershell -ExecutionPolicy Bypass -File start.ps1 -Provider local
```

### 2. Local Stdio (Antigravity / Claude Desktop / Cursor / Codex)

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

### 3. Self-Test (Tanpa Membuka Blender)

```powershell
uv run --with "mcp>=1.26.0,<2" unified_mcp.py --self-test
```

```text
UNIFIED_SELF_TEST_OK tools=15 safe_mode=True design_rules=OK
Loaded 760 design rules from .../data/design-rules.json
```

## 15 Tools

### Core, Visual & Asset Libraries (dari `mcp-for-blender`)
| Tool | Fungsi |
| :--- | :--- |
| `get_scene_info` | Ringkasan scene aktif (objek, lampu, kamera, material) |
| `get_object_info` | Detail transform, mesh, dan material satu objek |
| `execute_blender_code` | Jalankan Python `bpy`/`bmesh` (lewat AST `safe_mode` default) |
| `get_viewport_screenshot` | Ambil tangkapan viewport 3D |
| `search_assets` | Cari asset di `polyhaven`, `polypizza`, atau `sketchfab` |
| `import_asset` | Unduh dan impor asset ke Blender |
| `send_blender_command_raw` | Kirim command mentah ke addon port `9876` |

### Structured Modeling, 3D-Print & Design Rules (dari `blender-mcp-bridge`)
| Tool | Fungsi |
| :--- | :--- |
| `create_primitive` | Buat mesh dasar (`cube`, `sphere`, `cylinder`, `cone`, `torus`, `plane`, `monkey`) |
| `transform_object` | Atur `location`, `rotation` (radian), dan `scale` |
| `add_modifier` | Tambah modifier (`SUBSURF`, `BEVEL`, `BOOLEAN`, `SOLIDIFY`, `ARRAY`, `MIRROR`) |
| `assign_material` | Buat atau update material Principled BSDF dan pasang ke objek |
| `check_3d_print` | Cek manifold, non-manifold edges, volume, dimensi, dan overhang |
| `export_model` | Ekspor scene atau objek ke `STL`, `OBJ`, `GLB`, atau `FBX` |
| `query_design_rules` | Cari 760 aturan desain FDM 3D printing secara lokal |
| `list_design_topics` | Daftar topik dan jumlah aturan 3D printing |

## Keamanan & Privasi

- **`safe_mode` ON default:** `execute_blender_code` disaring oleh [vendor/safe_mode.py](vendor/safe_mode.py) (blokir `os`, `sys`, `subprocess`, `socket`, `numpy`, dunder escape, dan operator skrip). Tambahkan `--unsafe` hanya di lingkungan lokal tepercaya.
- **0 Telemetry:** Tidak mengirim prompt, UUID, screenshot, atau data scene ke server mana pun.
- **Tunnel Publik:** Pakai `-SecretPath` agar path jadi `/mcp-<hex>` dan hentikan terminal (`Ctrl+C`) setelah selesai.

## Struktur Repo

```text
unified-blender-mcp/
├── unified_mcp.py           # Server MCP (stdio + Streamable HTTP /mcp, 15 tools)
├── start.ps1                # Launcher + Cloudflare Tunnel / ngrok
├── pyproject.toml           # Metadata & dependency (mcp>=1.26.0,<2)
├── vendor/
│   ├── safe_mode.py         # AST allowlist dari ahujasid/mcp-for-blender (GPLv3)
│   └── design_rules.py      # Query engine dari seehiong/blender-mcp-bridge (MIT)
├── data/
│   └── design-rules.json    # 760 aturan desain FDM 3D printing (offline)
├── assets/readme/
│   ├── hero.svg             # Header README (pure SVG)
│   └── architecture.svg     # Diagram arsitektur (pure SVG)
├── LICENSE                  # GPL-3.0-or-later
└── THIRD_PARTY_NOTICES.md   # Atribusi lisensi kedua repo referensi
```

## Referensi

Proyek ini dibuat dengan merujuk dan menggabungkan komponen dari dua repositori GitHub:

1. **[ahujasid/mcp-for-blender](https://github.com/ahujasid/mcp-for-blender)** (`GPL-3.0-or-later`) — protokol TCP addon Blender (`port 9876`), eksekusi `bpy`, asset library, dan `safe_mode.py`.
2. **[seehiong/blender-mcp-bridge](https://github.com/seehiong/blender-mcp-bridge)** (`MIT`) — pola Streamable HTTP `/mcp`, structured modeling & 3D-print checks, session recorder, serta `design_rules.py` & `data/design-rules.json`.

## Lisensi

**GNU General Public License v3.0 (GPL-3.0-or-later)** — lihat [LICENSE](LICENSE) dan [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
