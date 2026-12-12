#!/usr/bin/env python3
"""Dependency-free local backend for the LibTV replica.

Serves the static replica and provides local-only progress, commerce catalog,
order placeholders and client error collection. No payment is processed and
no external model is called.
"""
from __future__ import annotations

import json
import os
import re
import sqlite3
import threading
import uuid
from contextlib import closing
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_STATIC = ROOT / "replica" / "libtv-replica"
DEFAULT_DB = Path(os.environ.get("STUDIO_DB", str(ROOT / "server" / "data" / "studio.db")))
ARTIFACT_DIR = Path(os.environ.get("STUDIO_ARTIFACTS", str(DEFAULT_DB.parent / "artifacts")))
MAX_UPLOAD = int(os.environ.get("STUDIO_MAX_UPLOAD_MB", "1024")) * 1024 * 1024
UPLOAD_TYPES = {".png", ".jpg", ".jpeg", ".webp", ".gif", ".mp4", ".mov", ".webm",
                ".wav", ".mp3", ".m4a", ".aac", ".ogg", ".flac", ".srt", ".json"}
PUBLIC_API = {"/api/health"}


def studio_token() -> str:
    return os.environ.get("STUDIO_TOKEN", "").strip()

CATALOG = {
    "currency": "CNY",
    "paymentEnabled": False,
    "note": "Local demonstration catalog. No payment is processed.",
    "memberships": [
        {"id": "free", "name": "免费版", "price": 0, "period": "month", "credits": 100},
        {"id": "creator-monthly", "name": "创作者月卡", "price": 39, "period": "month", "credits": 3000},
        {"id": "creator-yearly", "name": "创作者年卡", "price": 399, "period": "year", "credits": 36000},
    ],
    "credits": [
        {"id": "credits-100", "name": "100 积分", "price": 9, "credits": 100},
        {"id": "credits-500", "name": "500 积分", "price": 39, "credits": 500},
        {"id": "credits-2000", "name": "2000 积分", "price": 129, "credits": 2000},
    ],
    "enterprise": {"id": "enterprise", "contactRequired": True, "features": ["团队空间", "统一配额", "发票与采购", "专属支持"]},
}


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def init_db(db_path: Path) -> None:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(db_path)) as conn:
        conn.executescript("""
        CREATE TABLE IF NOT EXISTS academy_progress (
          article_id TEXT PRIMARY KEY,
          done INTEGER NOT NULL DEFAULT 0,
          completed_at TEXT
        );
        CREATE TABLE IF NOT EXISTS orders (
          id TEXT PRIMARY KEY,
          item_id TEXT NOT NULL,
          amount INTEGER NOT NULL,
          currency TEXT NOT NULL,
          status TEXT NOT NULL,
          created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS client_errors (
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          message TEXT NOT NULL,
          stack TEXT,
          created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS app_state (
          key TEXT PRIMARY KEY,
          value TEXT NOT NULL,
          updated_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS tasks (
          id TEXT PRIMARY KEY,
          kind TEXT NOT NULL,
          status TEXT NOT NULL,
          payload TEXT,
          result TEXT,
          cost REAL NOT NULL DEFAULT 0,
          created_at TEXT NOT NULL,
          updated_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS assets (
          id TEXT PRIMARY KEY,
          name TEXT NOT NULL,
          type TEXT NOT NULL,
          size INTEGER NOT NULL DEFAULT 0,
          created_at TEXT NOT NULL,
          metadata TEXT
        );
        """)


def db_connect(db_path: Path) -> sqlite3.Connection:
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn


def get_progress(db_path: Path) -> dict:
    with closing(db_connect(db_path)) as conn:
        rows = conn.execute("SELECT article_id, done, completed_at FROM academy_progress").fetchall()
    return {r["article_id"]: {"done": bool(r["done"]), "completedAt": r["completed_at"]} for r in rows}


def set_progress(db_path: Path, article_id: str, done: bool = True) -> dict:
    completed = now_iso() if done else None
    with closing(db_connect(db_path)) as conn:
        conn.execute(
            "INSERT INTO academy_progress(article_id, done, completed_at) VALUES(?,?,?) "
            "ON CONFLICT(article_id) DO UPDATE SET done=excluded.done, completed_at=excluded.completed_at",
            (article_id, int(done), completed),
        )
        conn.commit()
    return {"articleId": article_id, "done": done, "completedAt": completed}


def list_orders(db_path: Path) -> list[dict]:
    with closing(db_connect(db_path)) as conn:
        rows = conn.execute("SELECT * FROM orders ORDER BY created_at DESC LIMIT 100").fetchall()
    return [dict(r) for r in rows]


def create_order(db_path: Path, item_id: str) -> dict:
    items = CATALOG["memberships"] + CATALOG["credits"]
    item = next((x for x in items if x["id"] == item_id), None)
    if not item:
        raise ValueError("unknown item_id")
    order = {
        "id": "local_" + uuid.uuid4().hex[:16],
        "item_id": item_id,
        "amount": int(item["price"]),
        "currency": CATALOG["currency"],
        "status": "pending_payment",
        "created_at": now_iso(),
    }
    with closing(db_connect(db_path)) as conn:
        conn.execute(
            "INSERT INTO orders(id,item_id,amount,currency,status,created_at) VALUES(?,?,?,?,?,?)",
            (order["id"], item_id, order["amount"], order["currency"], order["status"], order["created_at"]),
        )
        conn.commit()
    return order


def get_state(db_path: Path, key: str):
    with closing(db_connect(db_path)) as conn:
        row = conn.execute("SELECT value FROM app_state WHERE key=?", (key,)).fetchone()
    return json.loads(row["value"]) if row else None


def put_state(db_path: Path, key: str, value) -> None:
    raw = json.dumps(value, ensure_ascii=False)
    with closing(db_connect(db_path)) as conn:
        conn.execute(
            "INSERT INTO app_state(key,value,updated_at) VALUES(?,?,?) "
            "ON CONFLICT(key) DO UPDATE SET value=excluded.value, updated_at=excluded.updated_at",
            (key, raw, now_iso()),
        )
        conn.commit()


def list_tasks(db_path: Path) -> list[dict]:
    with closing(db_connect(db_path)) as conn:
        rows = conn.execute("SELECT * FROM tasks ORDER BY created_at DESC LIMIT 100").fetchall()
    result = []
    for row in rows:
        item = dict(row)
        item["payload"] = json.loads(item["payload"] or "{}")
        item["result"] = json.loads(item["result"] or "{}")
        result.append(item)
    return result


def create_task(db_path: Path, kind: str, payload: dict, status: str = "queued") -> dict:
    if status not in {"queued", "pending_provider"}:
        raise ValueError("invalid task status")
    task_id = "task_" + uuid.uuid4().hex[:16]
    timestamp = now_iso()
    with closing(db_connect(db_path)) as conn:
        conn.execute(
            "INSERT INTO tasks(id,kind,status,payload,result,cost,created_at,updated_at) VALUES(?,?,?,?,?,?,?,?)",
            (task_id, kind, status, json.dumps(payload, ensure_ascii=False), "{}", 0, timestamp, timestamp),
        )
        conn.commit()
    return next(t for t in list_tasks(db_path) if t["id"] == task_id)


def update_task(db_path: Path, task_id: str, status: str | None, result=None, cost: float | None = None) -> dict:
    with closing(db_connect(db_path)) as conn:
        row = conn.execute("SELECT * FROM tasks WHERE id=?", (task_id,)).fetchone()
        if not row:
            raise KeyError("task not found")
        next_status = status or row["status"]
        next_result = json.dumps(result if result is not None else json.loads(row["result"] or "{}"), ensure_ascii=False)
        next_cost = float(cost) if cost is not None else float(row["cost"])
        conn.execute(
            "UPDATE tasks SET status=?, result=?, cost=?, updated_at=? WHERE id=?",
            (next_status, next_result, next_cost, now_iso(), task_id),
        )
        conn.commit()
    return next(t for t in list_tasks(db_path) if t["id"] == task_id)


def transition_task(db_path: Path, task_id: str, action: str) -> dict:
    allowed = {
        "retry": ({"failed"}, "queued"),
        "cancel": ({"queued", "pending_provider"}, "cancelled"),
    }
    if action not in allowed:
        raise ValueError("unsupported task action")
    source_status, target_status = allowed[action]
    with closing(db_connect(db_path)) as conn:
        row = conn.execute("SELECT status FROM tasks WHERE id=?", (task_id,)).fetchone()
        if not row:
            raise KeyError("task not found")
        if row["status"] not in source_status:
            raise ValueError(f"cannot {action} from {row['status']}")
        if action == "retry":
            conn.execute("UPDATE tasks SET status=?, result='{}', updated_at=? WHERE id=?",
                         (target_status, now_iso(), task_id))
        else:
            conn.execute("UPDATE tasks SET status=?, updated_at=? WHERE id=?",
                         (target_status, now_iso(), task_id))
        conn.commit()
    return next(t for t in list_tasks(db_path) if t["id"] == task_id)


def dispatch_task(db_path: Path, task_id: str, provider: str, model: str = "") -> dict:
    with closing(db_connect(db_path)) as conn:
        row = conn.execute("SELECT * FROM tasks WHERE id=?", (task_id,)).fetchone()
        if not row:
            raise KeyError("task not found")
        if row["status"] != "pending_provider":
            raise ValueError("only pending_provider tasks can be dispatched")
        payload = json.loads(row["payload"] or "{}")
        payload["provider"] = provider
        if model:
            payload["model"] = model
        conn.execute(
            "UPDATE tasks SET status='queued', payload=?, updated_at=? WHERE id=?",
            (json.dumps(payload, ensure_ascii=False), now_iso(), task_id),
        )
        conn.commit()
    return next(t for t in list_tasks(db_path) if t["id"] == task_id)


def list_assets(db_path: Path) -> list[dict]:
    with closing(db_connect(db_path)) as conn:
        rows = conn.execute("SELECT * FROM assets ORDER BY created_at DESC LIMIT 500").fetchall()
    result = []
    for row in rows:
        item = dict(row)
        item["metadata"] = json.loads(item["metadata"] or "{}")
        result.append(item)
    return result


def upsert_asset(db_path: Path, asset: dict) -> dict:
    asset_id = str(asset.get("id") or "")
    if not asset_id:
        raise ValueError("id required")
    created = str(asset.get("createdAt") or now_iso())
    metadata = {k: v for k, v in asset.items() if k not in {"id", "name", "type", "size", "createdAt", "blob", "url"}}
    with closing(db_connect(db_path)) as conn:
        conn.execute(
            "INSERT INTO assets(id,name,type,size,created_at,metadata) VALUES(?,?,?,?,?,?) "
            "ON CONFLICT(id) DO UPDATE SET name=excluded.name, type=excluded.type, size=excluded.size, metadata=excluded.metadata",
            (asset_id, str(asset.get("name") or "asset"), str(asset.get("type") or "application/octet-stream"),
             int(asset.get("size") or 0), created, json.dumps(metadata, ensure_ascii=False)),
        )
        conn.commit()
    return next(a for a in list_assets(db_path) if a["id"] == asset_id)


def delete_asset(db_path: Path, asset_id: str) -> None:
    with closing(db_connect(db_path)) as conn:
        conn.execute("DELETE FROM assets WHERE id=?", (asset_id,))
        conn.commit()


def record_error(db_path: Path, message: str, stack: str = "") -> None:
    with closing(db_connect(db_path)) as conn:
        conn.execute("INSERT INTO client_errors(message,stack,created_at) VALUES(?,?,?)", (message[:2000], stack[:8000], now_iso()))
        conn.commit()


def usage_summary(db_path: Path) -> dict:
    with closing(db_connect(db_path)) as conn:
        rows = conn.execute("SELECT kind,status,cost,result,created_at FROM tasks").fetchall()
    by_kind: dict[str, dict] = {}
    total_cost = 0.0
    audio_seconds = 0.0
    statuses = {"queued": 0, "running": 0, "completed": 0, "failed": 0,
                "pending_provider": 0, "cancelled": 0}
    for row in rows:
        kind = row["kind"]
        bucket = by_kind.setdefault(kind, {"total": 0, "completed": 0, "failed": 0, "cost": 0.0})
        bucket["total"] += 1
        bucket["cost"] += float(row["cost"] or 0)
        total_cost += float(row["cost"] or 0)
        if row["status"] in statuses:
            statuses[row["status"]] += 1
        if row["status"] in {"completed", "failed"}:
            bucket[row["status"]] += 1
        try:
            result = json.loads(row["result"] or "{}")
            audio_seconds += float(result.get("seconds") or 0)
        except (ValueError, TypeError):
            pass
    finished = statuses["completed"] + statuses["failed"]
    return {
        "total": len(rows), **statuses, "totalCost": round(total_cost, 4),
        "completionRate": round(statuses["completed"] / finished, 4) if finished else 0,
        "audioSeconds": round(audio_seconds, 2), "byKind": by_kind,
        "currency": "CREDITS",
    }


def export_workspace(db_path: Path) -> dict:
    with closing(db_connect(db_path)) as conn:
        state_rows = conn.execute("SELECT key,value FROM app_state").fetchall()
    state = {r["key"]: json.loads(r["value"]) for r in state_rows}
    return {
        "format": "libtv-full-workspace", "version": 1, "exportedAt": now_iso(),
        "state": state, "progress": get_progress(db_path), "assets": list_assets(db_path),
        "tasks": list_tasks(db_path), "orders": list_orders(db_path),
    }


def import_workspace(db_path: Path, backup: dict) -> dict:
    if backup.get("format") != "libtv-full-workspace" or int(backup.get("version") or 0) != 1:
        raise ValueError("unsupported backup format")
    counts = {"state": 0, "progress": 0, "assets": 0, "tasks": 0, "orders": 0}
    for key, value in (backup.get("state") or {}).items():
        put_state(db_path, key, value)
        counts["state"] += 1
    for article_id, item in (backup.get("progress") or {}).items():
        set_progress(db_path, article_id, bool(item.get("done")))
        counts["progress"] += 1
    for asset in backup.get("assets") or []:
        upsert_asset(db_path, {
            "id": asset.get("id"), "name": asset.get("name"), "type": asset.get("type"),
            "size": asset.get("size"), "createdAt": asset.get("created_at"),
            **(asset.get("metadata") or {}),
        })
        counts["assets"] += 1
    with closing(db_connect(db_path)) as conn:
        for task in backup.get("tasks") or []:
            conn.execute(
                "INSERT OR REPLACE INTO tasks(id,kind,status,payload,result,cost,created_at,updated_at) VALUES(?,?,?,?,?,?,?,?)",
                (task["id"], task["kind"], task["status"], json.dumps(task.get("payload") or {}, ensure_ascii=False),
                 json.dumps(task.get("result") or {}, ensure_ascii=False), float(task.get("cost") or 0),
                 task.get("created_at") or now_iso(), task.get("updated_at") or now_iso()),
            )
            counts["tasks"] += 1
        for order in backup.get("orders") or []:
            conn.execute(
                "INSERT OR IGNORE INTO orders(id,item_id,amount,currency,status,created_at) VALUES(?,?,?,?,?,?)",
                (order["id"], order["item_id"], order["amount"], order["currency"], order["status"], order["created_at"]),
            )
            counts["orders"] += 1
        conn.commit()
    return counts


def list_client_errors(db_path: Path, limit: int = 50) -> list[dict]:
    with closing(db_connect(db_path)) as conn:
        rows = conn.execute("SELECT id,message,stack,created_at FROM client_errors ORDER BY id DESC LIMIT ?", (limit,)).fetchall()
    return [dict(r) for r in rows]


class StudioHandler(BaseHTTPRequestHandler):
    server_version = "LibTVLocalStudio/0.1"
    static_root: Path = DEFAULT_STATIC
    db_path: Path = DEFAULT_DB

    def log_message(self, fmt: str, *args):
        return

    def _json(self, status: int, value):
        raw = json.dumps(value, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(raw)

    def _authorized(self, path: str) -> bool:
        token = studio_token()
        if not token or not path.startswith("/api/") or path in PUBLIC_API:
            return True
        import hmac
        from http.cookies import SimpleCookie
        supplied = self.headers.get("X-Studio-Token") or ""
        auth = self.headers.get("Authorization") or ""
        if auth.startswith("Bearer "):
            supplied = supplied or auth[7:]
        if not supplied and self.headers.get("Cookie"):
            cookie = SimpleCookie(self.headers.get("Cookie"))
            if "studio_token" in cookie:
                supplied = cookie["studio_token"].value
        return bool(supplied) and hmac.compare_digest(supplied.encode(), token.encode())

    def _deny(self) -> None:
        self._json(401, {"ok": False, "error": "unauthorized", "authRequired": True})

    def _body(self) -> dict:
        length = int(self.headers.get("Content-Length") or 0)
        if length > 1_000_000:
            raise ValueError("body too large")
        raw = self.rfile.read(length) if length else b"{}"
        return json.loads(raw.decode("utf-8") or "{}")

    def do_GET(self):  # noqa: N802
        path = urlparse(self.path).path
        if not self._authorized(path):
            return self._deny()
        if path == "/api/health":
            return self._json(200, {"ok": True, "service": "libtv-local-studio", "database": "sqlite",
                                    "authRequired": bool(studio_token())})
        if path.startswith("/api/render-plan/"):
            project_id = path.rsplit("/", 1)[-1]
            projects = get_state(self.db_path, "projects") or []
            project = next((p for p in projects if p.get("id") == project_id), None)
            if not project:
                return self._json(404, {"ok": False, "error": "project not found"})
            from .render import build_render_plan
            return self._json(200, build_render_plan(project, ARTIFACT_DIR))
        if path.startswith("/api/publish-package/"):
            project_id = path.rsplit("/", 1)[-1]
            projects = get_state(self.db_path, "projects") or []
            project = next((p for p in projects if p.get("id") == project_id), None)
            if not project:
                return self._json(404, {"ok": False, "error": "project not found"})
            from .publish import build_publish_package, publish_blockers
            blockers = publish_blockers(project, ARTIFACT_DIR)
            if blockers:
                return self._json(409, {"ok": False, "error": "not ready to publish", "blockers": blockers})
            data = build_publish_package(project, ARTIFACT_DIR)
            self.send_response(200)
            self.send_header("Content-Type", "application/zip")
            self.send_header("Content-Disposition", f'attachment; filename="publish-{project_id}.zip"')
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
            return
        if path == "/api/desktop/releases":
            from .desktop import fetch_release_manifest
            return self._json(200, fetch_release_manifest())
        if path == "/api/community/feed":
            from .community import fetch_feed_page
            query = parse_qs(urlparse(self.path).query)
            page = int(query.get("page", ["1"])[0])
            return self._json(200, fetch_feed_page(page))
        if path == "/api/providers":
            from .providers import provider_status
            return self._json(200, provider_status())
        if path == "/api/integrations/ai-editor":
            try:
                from studio.adapters.ai_editor_client import AIEditorClient
                health = AIEditorClient().health()
                return self._json(200, {"connected": True, "app": health.get("app"), "tools": health.get("tools")})
            except Exception:
                return self._json(200, {"connected": False, "status": "unavailable"})
        if path == "/api/academy/progress":
            return self._json(200, {"progress": get_progress(self.db_path)})
        if path == "/api/commerce/catalog":
            return self._json(200, CATALOG)
        if path == "/api/commerce/orders":
            return self._json(200, {"orders": list_orders(self.db_path)})
        if path.startswith("/api/state/"):
            key = path.rsplit("/", 1)[-1]
            return self._json(200, {"key": key, "value": get_state(self.db_path, key)})
        if path == "/api/tasks":
            return self._json(200, {"tasks": list_tasks(self.db_path)})
        if path == "/api/client-errors":
            return self._json(200, {"errors": list_client_errors(self.db_path)})
        if path == "/api/usage/summary":
            return self._json(200, usage_summary(self.db_path))
        if path == "/api/backup/export":
            return self._json(200, export_workspace(self.db_path))
        if path == "/api/assets":
            return self._json(200, {"assets": list_assets(self.db_path)})
        if path.startswith("/api/artifacts/"):
            name = Path(path.rsplit("/", 1)[-1]).name
            file = ARTIFACT_DIR / name
            if not file.is_file():
                return self._json(404, {"ok": False, "error": "artifact not found"})
            content_types = {".wav": "audio/wav", ".mp3": "audio/mpeg", ".mp4": "video/mp4",
                             ".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg",
                             ".webp": "image/webp", ".gif": "image/gif", ".json": "application/json"}
            return self._serve_file(file, content_types.get(file.suffix.lower(), "application/octet-stream"))
        if path.startswith("/api/"):
            return self._json(404, {"ok": False, "error": "not_found"})
        return self._serve_static(path)

    def do_POST(self):  # noqa: N802
        path = urlparse(self.path).path
        if not self._authorized(path):
            return self._deny()
        if path == "/api/artifacts/upload":
            return self._upload_artifact()
        try:
            body = self._body()
            if path == "/api/academy/progress":
                article_id = str(body.get("articleId") or "").strip()
                if not article_id:
                    return self._json(400, {"ok": False, "error": "articleId required"})
                return self._json(200, {"ok": True, "progress": set_progress(self.db_path, article_id, bool(body.get("done", True)))})
            if path == "/api/commerce/orders":
                order = create_order(self.db_path, str(body.get("itemId") or ""))
                return self._json(201, {"ok": True, "order": order, "paymentRequired": True})
            if path == "/api/backup/import":
                counts = import_workspace(self.db_path, body.get("backup") or {})
                return self._json(200, {"ok": True, "counts": counts})
            if path.startswith("/api/tasks/") and (path.endswith("/retry") or path.endswith("/cancel")):
                parts = path.strip("/").split("/")
                task_id, action = parts[-2], parts[-1]
                task = transition_task(self.db_path, task_id, action)
                return self._json(200, {"ok": True, "task": task})
            if path.startswith("/api/tasks/") and path.endswith("/dispatch"):
                task_id = path.split("/")[-2]
                tasks = list_tasks(self.db_path)
                task = next((t for t in tasks if t["id"] == task_id), None)
                if not task:
                    return self._json(404, {"ok": False, "error": "task not found"})
                requested = str(body.get("provider") or "")
                if not requested:
                    from .providers import provider_status
                    candidates = [p for p in provider_status()["providers"]
                                  if p.get("configured") and p.get("executable") and task["kind"] in p.get("kinds", [])]
                    requested = candidates[0]["id"] if candidates else ""
                if not requested:
                    return self._json(400, {"ok": False, "error": "no configured provider"})
                task = dispatch_task(self.db_path, task_id, requested, str(body.get("model") or ""))
                return self._json(200, {"ok": True, "task": task})
            if path == "/api/integrations/ai-editor/import":
                from studio.adapters.ai_editor import from_editor_project
                source = Path(str(body.get("path") or "")).expanduser()
                if source.is_dir():
                    source = source / "project.json"
                if not source.is_file():
                    return self._json(404, {"ok": False, "error": "project.json not found"})
                data = json.loads(source.read_text(encoding="utf-8"))
                return self._json(200, {"ok": True, "project": from_editor_project(data)})
            if path == "/api/integrations/ai-editor/export":
                from studio.adapters.ai_editor import export_project
                import tempfile
                folder = Path(str(body.get("folderPath") or "")).expanduser()
                if not str(folder):
                    return self._json(400, {"ok": False, "error": "folderPath required"})
                with tempfile.TemporaryDirectory(prefix="unified-project-") as tmp:
                    source = Path(tmp) / "project.json"
                    source.write_text(json.dumps(body.get("project") or {}, ensure_ascii=False), encoding="utf-8")
                    result = export_project(source, folder)
                return self._json(200, {"ok": True, "result": result})
            if path == "/api/render":
                project_id = str(body.get("projectId") or "")
                if not project_id:
                    return self._json(400, {"ok": False, "error": "projectId required"})
                projects = get_state(self.db_path, "projects") or []
                project = next((p for p in projects if p.get("id") == project_id), None)
                if not project:
                    return self._json(404, {"ok": False, "error": "project not found"})
                from .render import build_render_plan
                plan = build_render_plan(project, ARTIFACT_DIR)
                allow = bool(body.get("allowUnapproved"))
                if plan["missingShots"] or plan["missingAudio"] or not plan["shots"]:
                    return self._json(409, {"ok": False, "error": "media missing", "missingShots": plan["missingShots"],
                                            "missingAudio": plan["missingAudio"]})
                if plan["unapprovedShots"] and not allow:
                    return self._json(409, {"ok": False, "error": "review not complete",
                                            "unapprovedShots": plan["unapprovedShots"]})
                task = create_task(self.db_path, "render.timeline", {"projectId": project_id, "allowUnapproved": allow})
                return self._json(201, {"ok": True, "task": task, "draft": bool(plan["unapprovedShots"])})
            if path == "/api/tasks":
                kind = str(body.get("kind") or "").strip()
                if not kind:
                    return self._json(400, {"ok": False, "error": "kind required"})
                status = "pending_provider" if body.get("status") == "pending_provider" else "queued"
                task = create_task(self.db_path, kind, body.get("payload") or {}, status)
                return self._json(201, {"ok": True, "task": task})
            if path == "/api/assets":
                asset = upsert_asset(self.db_path, body)
                return self._json(201, {"ok": True, "asset": asset})
            if path == "/api/client-errors":
                record_error(self.db_path, str(body.get("message") or "unknown"), str(body.get("stack") or ""))
                return self._json(202, {"ok": True})
            return self._json(404, {"ok": False, "error": "not_found"})
        except KeyError:
            return self._json(404, {"ok": False, "error": "task not found"})
        except ValueError as e:
            return self._json(400, {"ok": False, "error": str(e)})
        except Exception as e:
            return self._json(500, {"ok": False, "error": type(e).__name__})

    def _upload_artifact(self):
        query = parse_qs(urlparse(self.path).query)
        raw_name = Path((query.get("name") or [""])[0]).name
        suffix = Path(raw_name).suffix.lower()
        if suffix not in UPLOAD_TYPES:
            return self._json(400, {"ok": False, "error": f"unsupported file type: {suffix or 'none'}"})
        length = int(self.headers.get("Content-Length") or 0)
        if length <= 0 or length > MAX_UPLOAD:
            return self._json(413 if length else 400, {"ok": False, "error": "invalid upload size"})
        stem = "".join(c if c.isalnum() or c in "-_" else "_" for c in Path(raw_name).stem)[:60] or "upload"
        name = f"up_{uuid.uuid4().hex[:10]}_{stem}{suffix}"
        ARTIFACT_DIR.mkdir(parents=True, exist_ok=True)
        target = ARTIFACT_DIR / name
        remaining = length
        with open(target, "wb") as out:
            while remaining:
                chunk = self.rfile.read(min(1 << 20, remaining))
                if not chunk:
                    break
                out.write(chunk)
                remaining -= len(chunk)
        if remaining:
            target.unlink(missing_ok=True)
            return self._json(400, {"ok": False, "error": "upload truncated"})
        asset = upsert_asset(self.db_path, {"id": name, "name": raw_name or name, "size": length,
                                            "type": self.headers.get("Content-Type") or "application/octet-stream",
                                            "artifactUrl": f"/api/artifacts/{name}", "source": "upload"})
        return self._json(201, {"ok": True, "artifactUrl": f"/api/artifacts/{name}", "asset": asset})

    def do_PUT(self):  # noqa: N802
        path = urlparse(self.path).path
        if not self._authorized(path):
            return self._deny()
        try:
            body = self._body()
            if path.startswith("/api/state/"):
                key = path.rsplit("/", 1)[-1]
                put_state(self.db_path, key, body.get("value"))
                return self._json(200, {"ok": True, "key": key})
            return self._json(404, {"ok": False, "error": "not_found"})
        except Exception as e:
            return self._json(500, {"ok": False, "error": type(e).__name__})

    def do_PATCH(self):  # noqa: N802
        path = urlparse(self.path).path
        if not self._authorized(path):
            return self._deny()
        try:
            body = self._body()
            if path.startswith("/api/tasks/"):
                task_id = path.rsplit("/", 1)[-1]
                task = update_task(self.db_path, task_id, body.get("status"),
                                    body.get("result"), body.get("cost"))
                return self._json(200, {"ok": True, "task": task})
            return self._json(404, {"ok": False, "error": "not_found"})
        except KeyError:
            return self._json(404, {"ok": False, "error": "task not found"})
        except Exception as e:
            return self._json(500, {"ok": False, "error": type(e).__name__})

    def do_DELETE(self):  # noqa: N802
        path = urlparse(self.path).path
        if not self._authorized(path):
            return self._deny()
        if path.startswith("/api/assets/"):
            asset_id = path.rsplit("/", 1)[-1]
            delete_asset(self.db_path, asset_id)
            return self._json(200, {"ok": True, "deleted": asset_id})
        return self._json(404, {"ok": False, "error": "not_found"})

    def _serve_file(self, file: Path, content_type: str):
        size = file.stat().st_size
        start, end, status = 0, size - 1, 200
        match = re.match(r"bytes=(\d*)-(\d*)", self.headers.get("Range", ""))
        if match and size:
            first, last = match.group(1), match.group(2)
            if not first and last:
                start = max(0, size - int(last))
            elif first:
                start = int(first)
            if first and last:
                end = int(last)
            end = min(end, size - 1)
            if start > end or start >= size:
                self.send_response(416)
                self.send_header("Content-Range", f"bytes */{size}")
                self.send_header("Content-Length", "0")
                self.end_headers()
                return
            status = 206
        length = max(0, end - start + 1) if size else 0
        self.send_response(status)
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(length))
        if status == 206:
            self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
        self.end_headers()
        if self.command == "HEAD" or not length:
            return
        with file.open("rb") as handle:
            handle.seek(start)
            remaining = length
            while remaining:
                chunk = handle.read(min(64 * 1024, remaining))
                if not chunk:
                    break
                self.wfile.write(chunk)
                remaining -= len(chunk)

    def _serve_static(self, path: str):
        root = self.static_root.resolve()
        candidate = (root / path.lstrip("/")).resolve()
        if candidate.is_dir():
            candidate = candidate / "index.html"
        elif path == "/" or not Path(path).suffix:
            candidate = root / "index.html"
        if not candidate.is_relative_to(root) or not candidate.is_file():
            self.send_error(404)
            return
        types = {".html": "text/html; charset=utf-8", ".js": "text/javascript; charset=utf-8",
                 ".css": "text/css; charset=utf-8", ".json": "application/json; charset=utf-8",
                 ".svg": "image/svg+xml", ".png": "image/png", ".jpg": "image/jpeg",
                 ".webp": "image/webp", ".mp4": "video/mp4"}
        return self._serve_file(candidate, types.get(candidate.suffix.lower(), "application/octet-stream"))


def create_server(host: str = "127.0.0.1", port: int = 8787,
                  static_root: Path = DEFAULT_STATIC, db_path: Path = DEFAULT_DB) -> ThreadingHTTPServer:
    init_db(db_path)
    handler = type("StudioHandlerBound", (StudioHandler,), {"static_root": static_root, "db_path": db_path})
    return ThreadingHTTPServer((host, port), handler)


def main():
    port = int(os.environ.get("PORT", "8787"))
    host = os.environ.get("HOST", "127.0.0.1")
    if host not in {"127.0.0.1", "localhost", "::1"} and not studio_token():
        raise SystemExit("Refusing to listen on a non-loopback address without STUDIO_TOKEN. "
                         "Set STUDIO_TOKEN to a long random string.")
    server = create_server(host, port)
    print(f"LibTV local studio: http://{host}:{port}", flush=True)
    server.serve_forever()


if __name__ == "__main__":
    main()
