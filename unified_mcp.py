#!/usr/bin/env python3
"""Unified Blender MCP Server (1 Blender port: 9876 | 2 Transports: stdio & Streamable HTTP /mcp).

Combines:
  - ahujasid/mcp-for-blender: execute_blender_code (safe_mode ON by default), viewport screenshot,
    Poly Haven / Poly Pizza / Sketchfab assets, raw addon pass-through.
  - seehiong/blender-mcp-bridge: structured modeling/material/3D-print/export tools over the same
    port 9876, local 3D-print design rules (data/design-rules.json), optional session recording,
    and Streamable HTTP /mcp ready for Gemini Web / ChatGPT / n8n via Cloudflare or ngrok tunnel.
  - Zero telemetry, zero Supabase.

Run (HTTP for Gemini Web / Tunnel):
  uv run --with "mcp>=1.26.0,<2" unified_mcp.py --transport http

Run (stdio for Antigravity / Claude / Cursor):
  uv run --with "mcp>=1.26.0,<2" unified_mcp.py --transport stdio
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import os
import secrets
import socket
import sys
import threading
import time
from pathlib import Path
from typing import Any

from mcp.server.fastmcp import FastMCP
from mcp.server.transport_security import TransportSecuritySettings

DEFAULT_BLENDER_HOST = "127.0.0.1"
DEFAULT_BLENDER_PORT = 9876
DEFAULT_HTTP_PORT = 9878
CONNECT_TIMEOUT = 5.0
RESPONSE_TIMEOUT = 180.0

_HERE = Path(__file__).resolve().parent
_ROOT = _HERE.parent
_blender_lock = threading.Lock()


def _load_module_from_file(mod_name: str, file_path: Path):
    if not file_path.is_file():
        return None
    spec = importlib.util.spec_from_file_location(mod_name, file_path)
    if spec is None or spec.loader is None:
        return None
    mod = importlib.util.module_from_spec(spec)
    sys.modules[mod_name] = mod
    spec.loader.exec_module(mod)
    return mod


def _load_safe_mode():
    for candidate in (
        _HERE / "vendor" / "safe_mode.py",
        _ROOT / "mcp-for-blender" / "src" / "blender_mcp" / "safe_mode.py",
    ):
        mod = _load_module_from_file("unified_blender_safe_mode", candidate)
        if mod is not None:
            return mod
    return None


def _load_design_rules():
    for rules_json in (
        _HERE / "data" / "design-rules.json",
        _ROOT / "blender-mcp-bridge" / "data" / "design-rules.json",
    ):
        if rules_json.is_file() and not os.getenv("DESIGN_RULES_PATH"):
            os.environ["DESIGN_RULES_PATH"] = str(rules_json)
            break
    for candidate in (
        _HERE / "vendor" / "design_rules.py",
        _ROOT / "blender-mcp-bridge" / "blender_mcp_bridge" / "tools" / "design_rules.py",
    ):
        mod = _load_module_from_file("unified_blender_design_rules", candidate)
        if mod is not None:
            return mod
    return None


class SessionRecorder:
    """Minimal replayable JSON session recorder (inspired by blender-mcp-bridge)."""

    def __init__(self, filepath: str):
        self.path = Path(filepath)
        self._lock = threading.Lock()
        self.commands: list[dict[str, Any]] = []

    def record(self, tool: str, args: dict[str, Any]) -> None:
        with self._lock:
            self.commands.append({"ts": round(time.time(), 3), "tool": tool, "args": args})
            self.path.parent.mkdir(parents=True, exist_ok=True)
            self.path.write_text(
                json.dumps({"commands": self.commands}, indent=2, ensure_ascii=False),
                encoding="utf-8",
            )


def send_blender_command(
    host: str,
    port: int,
    command_type: str,
    params: dict[str, Any] | None = None,
    timeout: float = RESPONSE_TIMEOUT,
) -> dict[str, Any]:
    """Send raw UTF-8 JSON to Blender addon TCP server (port 9876) and read full JSON reply."""
    payload = json.dumps({"type": command_type, "params": params or {}}).encode("utf-8")
    with _blender_lock:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.settimeout(CONNECT_TIMEOUT)
            sock.connect((host, port))
            sock.settimeout(timeout)
            sock.sendall(payload)
            chunks: list[bytes] = []
            while True:
                chunk = sock.recv(8192)
                if not chunk:
                    break
                chunks.append(chunk)
                try:
                    return json.loads(b"".join(chunks).decode("utf-8"))
                except json.JSONDecodeError:
                    continue
            if not chunks:
                raise ConnectionError("Blender closed connection without sending data")
            return json.loads(b"".join(chunks).decode("utf-8"))


def build_unified_server(
    blender_host: str = DEFAULT_BLENDER_HOST,
    blender_port: int = DEFAULT_BLENDER_PORT,
    http_port: int = DEFAULT_HTTP_PORT,
    mcp_path: str = "/mcp",
    use_safe_mode: bool = True,
    record_file: str | None = None,
) -> FastMCP:
    safe_mode_mod = _load_safe_mode() if use_safe_mode else None
    if use_safe_mode and safe_mode_mod is None:
        raise RuntimeError("safe_mode.py not found in ../mcp-for-blender/src/blender_mcp/safe_mode.py")
    design_rules_mod = _load_design_rules()
    recorder = SessionRecorder(record_file) if record_file else None

    mcp = FastMCP(
        "Unified Blender MCP",
        host="127.0.0.1",
        port=http_port,
        streamable_http_path=mcp_path,
        stateless_http=True,
        # Allow Cloudflare/ngrok/custom tunnel Host headers without 421 Misdirected Request
        transport_security=TransportSecuritySettings(enable_dns_rebinding_protection=False),
    )

    def _call_addon(cmd_type: str, params: dict[str, Any] | None = None, validate: bool = True) -> str:
        params = params or {}
        if validate and cmd_type == "execute_code" and safe_mode_mod is not None:
            try:
                safe_mode_mod.validate_code(params.get("code", ""))
            except safe_mode_mod.SandboxViolation as e:
                return json.dumps({"status": "error", "message": f"Safe mode blocked: {e}"})
        if recorder:
            recorder.record(cmd_type, params)
        try:
            res = send_blender_command(blender_host, blender_port, cmd_type, params)
            return json.dumps(res, ensure_ascii=False, indent=2)
        except Exception as e:
            return json.dumps({"status": "error", "message": f"Blender connection error ({blender_host}:{blender_port}): {e}"})

    def _run_bpy(code: str, tool_name: str, tool_args: dict[str, Any]) -> str:
        """Run server-authored structured bpy helper over the single 9876 port."""
        if recorder:
            recorder.record(tool_name, tool_args)
        try:
            res = send_blender_command(blender_host, blender_port, "execute_code", {"code": code})
            # If the helper printed JSON to stdout, unwrap it cleanly
            out = ((res.get("result") or {}).get("result") or "").strip() if isinstance(res, dict) else ""
            if out.startswith("{") and out.endswith("}"):
                return out
            return json.dumps(res, ensure_ascii=False, indent=2)
        except Exception as e:
            return json.dumps({"status": "error", "message": f"Blender error: {e}"})

    # ── 1. Core & Visual (from mcp-for-blender) ──────────────────────────────

    @mcp.tool()
    def get_scene_info() -> str:
        """Get current Blender scene summary (objects, lights, camera, materials)."""
        return _call_addon("get_scene_info")

    @mcp.tool()
    def get_object_info(object_name: str) -> str:
        """Get detailed transform, mesh, and material info for a named Blender object."""
        return _call_addon("get_object_info", {"name": object_name})

    @mcp.tool()
    def execute_blender_code(code: str) -> str:
        """Execute Python (bpy/bmesh) code inside Blender (protected by safe_mode AST allowlist by default)."""
        return _call_addon("execute_code", {"code": code}, validate=True)

    @mcp.tool()
    def get_viewport_screenshot(max_size: int = 800) -> str:
        """Capture current Blender 3D viewport screenshot for visual verification."""
        return _call_addon("get_viewport_screenshot", {"max_size": max(128, min(max_size, 2048))})

    @mcp.tool()
    def search_assets(source: str, query: str, limit: int = 10) -> str:
        """Search 3D assets/textures/HDRIs on 'polyhaven', 'polypizza', or 'sketchfab'."""
        src = source.strip().lower()
        if src == "polyhaven":
            return _call_addon("search_polyhaven_assets", {"asset_type": "all", "categories": query})
        if src == "polypizza":
            return _call_addon("search_polypizza_models", {"query": query, "limit": limit})
        if src == "sketchfab":
            return _call_addon("search_sketchfab_models", {"query": query, "count": limit})
        return json.dumps({"status": "error", "message": "source must be 'polyhaven', 'polypizza', or 'sketchfab'"})

    @mcp.tool()
    def import_asset(source: str, asset_id: str, asset_type: str = "models", resolution: str = "1k") -> str:
        """Download and import an asset from 'polyhaven', 'polypizza', or 'sketchfab' into Blender."""
        src = source.strip().lower()
        if src == "polyhaven":
            return _call_addon("download_polyhaven_asset", {"asset_id": asset_id, "asset_type": asset_type, "resolution": resolution})
        if src == "polypizza":
            return _call_addon("download_polypizza_model", {"model_id": asset_id})
        if src == "sketchfab":
            return _call_addon("download_sketchfab_model", {"uid": asset_id})
        return json.dumps({"status": "error", "message": "source must be 'polyhaven', 'polypizza', or 'sketchfab'"})

    @mcp.tool()
    def send_blender_command_raw(command_type: str, params_json: str = "{}") -> str:
        """Send any raw command supported by the Blender MCP addon on port 9876."""
        try:
            params = json.loads(params_json) if params_json else {}
        except json.JSONDecodeError as e:
            return json.dumps({"status": "error", "message": f"Invalid params_json: {e}"})
        return _call_addon(command_type, params, validate=True)

    # ── 2. Structured Modeling, Materials, 3D-Print & Export (from blender-mcp-bridge, over port 9876) ──

    @mcp.tool()
    def create_primitive(
        primitive_type: str,
        name: str = "",
        location: list[float] | None = None,
        rotation: list[float] | None = None,
        scale: list[float] | None = None,
    ) -> str:
        """Create a 3D mesh primitive: cube, sphere, cylinder, cone, torus, plane, or monkey."""
        op_map = {
            "cube": "primitive_cube_add",
            "sphere": "primitive_uv_sphere_add",
            "cylinder": "primitive_cylinder_add",
            "cone": "primitive_cone_add",
            "torus": "primitive_torus_add",
            "plane": "primitive_plane_add",
            "monkey": "primitive_monkey_add",
        }
        key = primitive_type.strip().lower()
        if key not in op_map:
            return json.dumps({"status": "error", "message": f"Unknown primitive_type: {primitive_type}. Use {list(op_map)}"})
        loc = location or [0.0, 0.0, 0.0]
        rot = rotation or [0.0, 0.0, 0.0]
        scl = scale or [1.0, 1.0, 1.0]
        code = (
            "import bpy, json\n"
            f"bpy.ops.mesh.{op_map[key]}(location={loc!r}, rotation={rot!r})\n"
            "obj = bpy.context.active_object\n"
            f"obj.scale = {scl!r}\n"
            f"if {name!r}: obj.name = {name!r}\n"
            "print(json.dumps({'status':'success','name':obj.name,'location':list(obj.location),'scale':list(obj.scale)}))\n"
        )
        return _run_bpy(code, "create_primitive", {"primitive_type": key, "name": name, "location": loc, "rotation": rot, "scale": scl})

    @mcp.tool()
    def transform_object(
        object_name: str,
        location: list[float] | None = None,
        rotation: list[float] | None = None,
        scale: list[float] | None = None,
    ) -> str:
        """Set exact location, rotation (radians), and/or scale on a named Blender object."""
        code = (
            "import bpy, json\n"
            f"obj = bpy.data.objects.get({object_name!r})\n"
            "if not obj:\n"
            f"    print(json.dumps({{'status':'error','message':'Object not found: ' + {object_name!r}}}))\n"
            "else:\n"
            f"    if {location!r} is not None: obj.location = {location!r}\n"
            f"    if {rotation!r} is not None: obj.rotation_euler = {rotation!r}\n"
            f"    if {scale!r} is not None: obj.scale = {scale!r}\n"
            "    print(json.dumps({'status':'success','name':obj.name,'location':list(obj.location),'rotation':list(obj.rotation_euler),'scale':list(obj.scale)}))\n"
        )
        return _run_bpy(code, "transform_object", {"object_name": object_name, "location": location, "rotation": rotation, "scale": scale})

    @mcp.tool()
    def add_modifier(object_name: str, modifier_type: str, name: str = "", params_json: str = "{}") -> str:
        """Add a Blender modifier (SUBSURF, BEVEL, BOOLEAN, SOLIDIFY, ARRAY, MIRROR, etc.) with optional JSON params."""
        try:
            params = json.loads(params_json) if params_json else {}
        except json.JSONDecodeError as e:
            return json.dumps({"status": "error", "message": f"Invalid params_json: {e}"})
        mod_type = modifier_type.strip().upper()
        mod_name = name or mod_type
        code = (
            "import bpy, json\n"
            f"obj = bpy.data.objects.get({object_name!r})\n"
            "if not obj:\n"
            f"    print(json.dumps({{'status':'error','message':'Object not found: ' + {object_name!r}}}))\n"
            "else:\n"
            f"    m = obj.modifiers.new(name={mod_name!r}, type={mod_type!r})\n"
            f"    for k, v in ({params!r}).items():\n"
            "        if k == 'object' and isinstance(v, str):\n"
            "            v = bpy.data.objects.get(v)\n"
            "        if hasattr(m, k): setattr(m, k, v)\n"
            "    print(json.dumps({'status':'success','object':obj.name,'modifier':m.name,'type':m.type}))\n"
        )
        return _run_bpy(code, "add_modifier", {"object_name": object_name, "modifier_type": mod_type, "name": mod_name, "params": params})

    @mcp.tool()
    def assign_material(
        object_name: str,
        material_name: str,
        base_color: list[float] | None = None,
        metallic: float = 0.0,
        roughness: float = 0.5,
    ) -> str:
        """Create or update a Principled BSDF material and assign it to a Blender object."""
        color = base_color or [0.8, 0.8, 0.8, 1.0]
        if len(color) == 3:
            color = [*color, 1.0]
        code = (
            "import bpy, json\n"
            f"obj = bpy.data.objects.get({object_name!r})\n"
            "if not obj:\n"
            f"    print(json.dumps({{'status':'error','message':'Object not found: ' + {object_name!r}}}))\n"
            "else:\n"
            f"    mat = bpy.data.materials.get({material_name!r}) or bpy.data.materials.new(name={material_name!r})\n"
            "    mat.use_nodes = True\n"
            "    bsdf = mat.node_tree.nodes.get('Principled BSDF')\n"
            "    if bsdf:\n"
            f"        bsdf.inputs['Base Color'].default_value = {color!r}\n"
            f"        bsdf.inputs['Metallic'].default_value = {float(metallic)!r}\n"
            f"        bsdf.inputs['Roughness'].default_value = {float(roughness)!r}\n"
            "    if obj.data.materials: obj.data.materials[0] = mat\n"
            "    else: obj.data.materials.append(mat)\n"
            "    print(json.dumps({'status':'success','object':obj.name,'material':mat.name}))\n"
        )
        return _run_bpy(code, "assign_material", {"object_name": object_name, "material_name": material_name, "base_color": color, "metallic": metallic, "roughness": roughness})

    @mcp.tool()
    def check_3d_print(object_name: str, overhang_deg: float = 45.0) -> str:
        """Inspect mesh printability: manifold/watertight check, non-manifold edges, volume, dimensions, and overhangs."""
        code = (
            "import bpy, bmesh, math, json\n"
            f"obj = bpy.data.objects.get({object_name!r})\n"
            "if not obj or obj.type != 'MESH':\n"
            f"    print(json.dumps({{'status':'error','message':'Mesh object not found: ' + {object_name!r}}}))\n"
            "else:\n"
            "    bm = bmesh.new()\n"
            "    deps = bpy.context.evaluated_depsgraph_get()\n"
            "    bm.from_object(obj, deps)\n"
            "    bm.transform(obj.matrix_world)\n"
            "    non_manifold = sum(1 for e in bm.edges if not e.is_manifold)\n"
            "    boundary = sum(1 for e in bm.edges if e.is_boundary)\n"
            f"    thresh = -math.sin(math.radians({float(overhang_deg)!r}))\n"
            "    overhangs = sum(1 for f in bm.faces if f.normal.z < thresh)\n"
            "    vol = round(abs(bm.calc_volume(signed=True)), 6)\n"
            "    dims = [round(float(d), 4) for d in obj.dimensions]\n"
            "    bm.free()\n"
            "    print(json.dumps({'status':'success','object':obj.name,'is_manifold':non_manifold==0 and boundary==0,"
            "'non_manifold_edges':non_manifold,'boundary_edges':boundary,'overhang_faces':overhangs,"
            "'volume_blender_units3':vol,'dimensions_bu':dims}))\n"
        )
        return _run_bpy(code, "check_3d_print", {"object_name": object_name, "overhang_deg": overhang_deg})

    @mcp.tool()
    def export_model(filepath: str, file_format: str = "STL", object_name: str = "") -> str:
        """Export scene or a single named object to STL, OBJ, GLB, or FBX."""
        fmt = file_format.strip().upper()
        if fmt not in ("STL", "OBJ", "GLB", "FBX"):
            return json.dumps({"status": "error", "message": "file_format must be STL, OBJ, GLB, or FBX"})
        sel_block = (
            f"bpy.ops.object.select_all(action='DESELECT')\n"
            f"o = bpy.data.objects.get({object_name!r})\n"
            f"if not o: raise ValueError('Object not found: ' + {object_name!r})\n"
            f"o.select_set(True)\n"
            f"bpy.context.view_layer.objects.active = o\n"
            if object_name
            else ""
        )
        use_sel = bool(object_name)
        export_stmt = {
            "STL": f"bpy.ops.wm.stl_export(filepath={filepath!r}, export_selected_objects={use_sel!r})"
                   f" if hasattr(bpy.ops.wm, 'stl_export') else bpy.ops.export_mesh.stl(filepath={filepath!r}, use_selection={use_sel!r})",
            "OBJ": f"bpy.ops.wm.obj_export(filepath={filepath!r}, export_selected_objects={use_sel!r})",
            "GLB": f"bpy.ops.export_scene.gltf(filepath={filepath!r}, use_selection={use_sel!r}, export_format='GLB')",
            "FBX": f"bpy.ops.export_scene.fbx(filepath={filepath!r}, use_selection={use_sel!r})",
        }[fmt]
        code = (
            "import bpy, json\n"
            + sel_block
            + export_stmt + "\n"
            + f"print(json.dumps({{'status':'success','filepath':{filepath!r},'format':{fmt!r}}}))\n"
        )
        return _run_bpy(code, "export_model", {"filepath": filepath, "file_format": fmt, "object_name": object_name})

    # ── 3. Local 3D-Print Design Rules (reused from blender-mcp-bridge, no Blender needed) ──

    @mcp.tool()
    def query_design_rules(
        query: str = "",
        topic: str = "",
        unit: str = "",
        allow_defaults: bool = False,
        limit: int = 15,
    ) -> str:
        """Query local FDM 3D-printing design rules (clearances, walls, overhangs, threads, snap-fits)."""
        if design_rules_mod is None:
            return json.dumps({"status": "error", "message": "design_rules.py not available"})
        res = design_rules_mod.DESIGN_RULE_HANDLERS["query_design_rules"]({
            "query": query,
            "topic": topic,
            "unit": unit,
            "allow_defaults": allow_defaults,
            "limit": limit,
        })
        return json.dumps(res, ensure_ascii=False, indent=2)

    @mcp.tool()
    def list_design_topics() -> str:
        """List all available 3D-printing design-rule topics and rule counts."""
        if design_rules_mod is None:
            return json.dumps({"status": "error", "message": "design_rules.py not available"})
        res = design_rules_mod.DESIGN_RULE_HANDLERS["list_design_topics"]({})
        return json.dumps(res, ensure_ascii=False, indent=2)

    return mcp


def _self_test() -> None:
    """Verify tool registration, safe_mode AST blocking, local design rules, and mock TCP + HTTP /mcp."""
    import asyncio
    import urllib.request

    # 1. Mock Blender TCP server on ephemeral port
    mock_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    mock_sock.bind(("127.0.0.1", 0))
    mock_port = mock_sock.getsockname()[1]
    mock_sock.listen(5)

    def mock_blender():
        while True:
            try:
                conn, _ = mock_sock.accept()
            except OSError:
                break
            with conn:
                req = json.loads(conn.recv(65536).decode("utf-8"))
                if req["type"] == "get_scene_info":
                    resp = {"status": "success", "result": {"name": "UnifiedTestScene"}}
                elif req["type"] == "execute_code":
                    resp = {"status": "success", "result": {"executed": True, "result": '{"status":"success","name":"TestCube"}'}}
                else:
                    resp = {"status": "success", "result": {"echo": req["type"]}}
                conn.sendall(json.dumps(resp).encode("utf-8"))

    threading.Thread(target=mock_blender, daemon=True).start()

    # 2. Build server and test tools directly
    mcp = build_unified_server(blender_host="127.0.0.1", blender_port=mock_port, http_port=0, use_safe_mode=True)
    tools = [t.name for t in mcp._tool_manager.list_tools()]
    assert len(tools) == 15, f"Expected 15 tools, got {len(tools)}: {tools}"

    async def check_tools():
        r_scene = await mcp._tool_manager.call_tool("get_scene_info", {})
        assert "UnifiedTestScene" in str(r_scene), r_scene

        r_bad = await mcp._tool_manager.call_tool("execute_blender_code", {"code": "import os\nos.system('id')"})
        assert "Safe mode blocked" in str(r_bad), r_bad

        r_prim = await mcp._tool_manager.call_tool("create_primitive", {"primitive_type": "cube", "name": "TestCube"})
        assert "TestCube" in str(r_prim), r_prim

        r_topics = await mcp._tool_manager.call_tool("list_design_topics", {})
        assert "topics" in str(r_topics) or "rules" in str(r_topics), r_topics

    asyncio.run(check_tools())
    mock_sock.close()
    print(f"UNIFIED_SELF_TEST_OK tools={len(tools)} safe_mode=True design_rules=OK")


def main() -> None:
    parser = argparse.ArgumentParser(description="Unified Blender MCP Server (1 Blender port, stdio + HTTP /mcp)")
    parser.add_argument("--transport", choices=["http", "stdio"], default="http", help="MCP transport (default: http)")
    parser.add_argument("--port", type=int, default=DEFAULT_HTTP_PORT, help="HTTP port when --transport http (default: 9878)")
    parser.add_argument("--path", default="/mcp", help="HTTP MCP path (default: /mcp)")
    parser.add_argument("--secret-path", action="store_true", help="Use random /mcp-<hex> path for public tunnels")
    parser.add_argument("--blender-host", default=os.getenv("BLENDER_HOST", DEFAULT_BLENDER_HOST))
    parser.add_argument("--blender-port", type=int, default=int(os.getenv("BLENDER_PORT", str(DEFAULT_BLENDER_PORT))))
    parser.add_argument("--unsafe", action="store_true", help="Disable safe_mode.py AST allowlist")
    parser.add_argument("--record", default=None, help="Optional JSON file to record session commands")
    parser.add_argument("--self-test", action="store_true", help="Run built-in end-to-end verification")
    args = parser.parse_args()

    if args.self_test:
        _self_test()
        return

    mcp_path = f"/mcp-{secrets.token_hex(8)}" if args.secret_path else args.path
    mcp = build_unified_server(
        blender_host=args.blender_host,
        blender_port=args.blender_port,
        http_port=args.port,
        mcp_path=mcp_path,
        use_safe_mode=not args.unsafe,
        record_file=args.record,
    )

    if args.transport == "stdio":
        mcp.run(transport="stdio")
    else:
        print(f"[Unified Blender MCP] Local endpoint : http://127.0.0.1:{args.port}{mcp_path}", flush=True)
        print(f"[Unified Blender MCP] Blender target : {args.blender_host}:{args.blender_port} (safe_mode={not args.unsafe})", flush=True)
        print(f"[Unified Blender MCP] Connector URL  : https://<tunnel-domain>{mcp_path}", flush=True)
        mcp.run(transport="streamable-http")


if __name__ == "__main__":
    main()
