# Third-Party Notices & Attributions

This project is built by combining ideas, architecture, and selected components from two open-source projects:

1. **mcp-for-blender** (formerly `blender-mcp`) by Siddharth Ahuja  
   - Repository: https://github.com/ahujasid/mcp-for-blender  
   - License: GNU General Public License v3.0 (GPL-3.0-or-later)  
   - Used components: `addon/addon.py` (Blender addon TCP server on port `9876`), `vendor/safe_mode.py` (AST allowlist validator), and compatibility with the Blender addon TCP protocol.

2. **blender-mcp-bridge** by seehiong  
   - Repository: https://github.com/seehiong/blender-mcp-bridge  
   - License: MIT License  
   - Used components: `vendor/design_rules.py`, `data/design-rules.json` (760 FDM 3D-printing design rules), and structured modeling / 3D-print / session-recording design patterns.

Because this repository incorporates GPLv3-licensed code (`vendor/safe_mode.py`), the combined distribution is licensed under **GPL-3.0-or-later** (see `LICENSE`).
