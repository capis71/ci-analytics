#!/usr/bin/env python3
"""
Clínica Inteligente — Analytics de Newsletter
Servidor de tracking de aperturas, clics, feedback y temas.
"""

import os
import sqlite3
import base64
import urllib.parse
from datetime import datetime
from contextlib import contextmanager
from typing import Optional

from fastapi import FastAPI, Request, Response, Query
from fastapi.responses import HTMLResponse, RedirectResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

# ── Configuración ──────────────────────────────────────────────────────────────
DB_PATH = os.environ.get("DB_PATH", "/data/analytics.db")
SECRET_KEY = os.environ.get("SECRET_KEY", "ci-analytics-2026")

app = FastAPI(title="Clínica Inteligente Analytics", docs_url=None, redoc_url=None)
templates = Jinja2Templates(directory="templates")

# Pixel transparente 1x1 GIF
PIXEL_GIF = base64.b64decode(
    "R0lGODlhAQABAIAAAAAAAP///yH5BAEAAAAALAAAAAABAAEAAAIBRAA7"
)

# ── Base de datos ──────────────────────────────────────────────────────────────
def init_db():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    with sqlite3.connect(DB_PATH) as conn:
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS eventos (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                tipo        TEXT NOT NULL,
                contact_id  TEXT,
                email       TEXT,
                edicion     TEXT,
                valor       TEXT,
                ip          TEXT,
                user_agent  TEXT,
                created_at  TEXT DEFAULT (datetime('now'))
            );

            CREATE TABLE IF NOT EXISTS envios (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                edicion     TEXT NOT NULL,
                fecha       TEXT NOT NULL,
                asunto      TEXT,
                total       INTEGER DEFAULT 0,
                created_at  TEXT DEFAULT (datetime('now'))
            );

            CREATE INDEX IF NOT EXISTS idx_eventos_contact ON eventos(contact_id);
            CREATE INDEX IF NOT EXISTS idx_eventos_edicion ON eventos(edicion);
            CREATE INDEX IF NOT EXISTS idx_eventos_tipo    ON eventos(tipo);
        """)

@contextmanager
def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()

def registrar_evento(tipo, contact_id, email, edicion, valor, ip, ua):
    with get_db() as conn:
        conn.execute(
            "INSERT INTO eventos (tipo, contact_id, email, edicion, valor, ip, user_agent) VALUES (?,?,?,?,?,?,?)",
            (tipo, contact_id, email, edicion, valor, ip, ua)
        )

# ── Endpoints de tracking ──────────────────────────────────────────────────────

@app.get("/track/open")
async def track_open(
    request: Request,
    cid: str = Query(""),
    eid: str = Query(""),
    email: str = Query(""),
):
    """Pixel de seguimiento de apertura."""
    ip = request.client.host
    ua = request.headers.get("user-agent", "")
    registrar_evento("open", cid, email, eid, None, ip, ua)
    return Response(content=PIXEL_GIF, media_type="image/gif")


@app.get("/track/click")
async def track_click(
    request: Request,
    cid: str = Query(""),
    eid: str = Query(""),
    email: str = Query(""),
    dest: str = Query(""),
    btn: str = Query(""),
):
    """Redirección con tracking de clic."""
    ip = request.client.host
    ua = request.headers.get("user-agent", "")
    registrar_evento("click", cid, email, eid, btn or dest, ip, ua)
    if dest:
        return RedirectResponse(url=dest, status_code=302)
    return Response(content="OK")


@app.get("/feedback")
async def track_feedback(
    request: Request,
    cid: str = Query(""),
    eid: str = Query(""),
    email: str = Query(""),
    v: Optional[str] = Query(None),
    tema: Optional[str] = Query(None),
    n: Optional[str] = Query(None),
):
    """Captura valoraciones y temas de interés."""
    ip = request.client.host
    ua = request.headers.get("user-agent", "")
    edicion = eid or n or ""

    if v:
        registrar_evento("feedback", cid, email, edicion, v, ip, ua)
        emoji = {"encanto": "🔥", "bien": "👍", "mejorar": "💡"}.get(v, "✓")
        label = {"encanto": "¡Me alegra mucho!", "bien": "¡Gracias!", "mejorar": "Anotado, mejoraré."}.get(v, "Gracias")
        return HTMLResponse(content=_pagina_confirmacion(emoji, label, "Tu valoración ha quedado registrada."))

    if tema:
        registrar_evento("tema", cid, email, edicion, tema, ip, ua)
        return HTMLResponse(content=_pagina_confirmacion("💡", "¡Anotado!", f"Tema registrado: {tema}"))

    return Response(content="OK")


@app.get("/track/whatsapp")
async def track_whatsapp(
    request: Request,
    cid: str = Query(""),
    eid: str = Query(""),
    email: str = Query(""),
):
    """Tracking del clic en compartir por WhatsApp."""
    ip = request.client.host
    ua = request.headers.get("user-agent", "")
    registrar_evento("whatsapp", cid, email, eid, None, ip, ua)
    wa_url = "https://wa.me/?text=Te%20recomiendo%20la%20newsletter%20Cl%C3%ADnica%20Inteligente%20de%20C%C3%A9sar%20Aguilar%20sobre%20IA%20en%20salud.%20Suscr%C3%ADbete%20gratis%3A%20https%3A%2F%2Fclinicainteligente.es"
    return RedirectResponse(url=wa_url, status_code=302)


def _pagina_confirmacion(emoji, titulo, mensaje):
    return f"""<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8"/>
  <meta name="viewport" content="width=device-width,initial-scale=1"/>
  <title>Clínica Inteligente</title>
  <style>
    body{{margin:0;padding:0;background:#0A0F1E;font-family:Arial,sans-serif;display:flex;align-items:center;justify-content:center;min-height:100vh;}}
    .card{{background:#111827;border:1px solid rgba(0,194,203,0.3);border-radius:12px;padding:40px 32px;text-align:center;max-width:380px;}}
    .emoji{{font-size:48px;margin-bottom:16px;}}
    h1{{color:#fff;font-size:20px;margin:0 0 8px;}}
    p{{color:#9ca3af;font-size:14px;margin:0;}}
    .brand{{margin-top:24px;font-size:12px;color:#00C2CB;font-weight:700;letter-spacing:1px;}}
  </style>
</head>
<body>
  <div class="card">
    <div class="emoji">{emoji}</div>
    <h1>{titulo}</h1>
    <p>{mensaje}</p>
    <p class="brand">CLÍNICA INTELIGENTE</p>
  </div>
</body>
</html>"""


# ── API de datos para el panel ─────────────────────────────────────────────────

@app.get("/api/stats")
async def api_stats():
    """Estadísticas globales."""
    with get_db() as conn:
        ediciones = conn.execute("""
            SELECT e.edicion, e.fecha, e.asunto, e.total,
                COUNT(DISTINCT CASE WHEN ev.tipo='open' THEN ev.contact_id END) as abiertos,
                COUNT(DISTINCT CASE WHEN ev.tipo='click' THEN ev.contact_id END) as clics,
                COUNT(DISTINCT CASE WHEN ev.tipo='feedback' THEN ev.contact_id END) as valoraciones,
                COUNT(DISTINCT CASE WHEN ev.tipo='tema' THEN ev.contact_id END) as temas,
                COUNT(DISTINCT CASE WHEN ev.tipo='whatsapp' THEN ev.contact_id END) as whatsapp
            FROM envios e
            LEFT JOIN eventos ev ON ev.edicion = e.edicion
            GROUP BY e.edicion, e.fecha, e.asunto, e.total
            ORDER BY e.fecha DESC
        """).fetchall()

        total_enviados = conn.execute("SELECT COALESCE(SUM(total),0) FROM envios").fetchone()[0]
        total_abiertos = conn.execute("SELECT COUNT(DISTINCT contact_id) FROM eventos WHERE tipo='open'").fetchone()[0]
        total_clics = conn.execute("SELECT COUNT(DISTINCT contact_id) FROM eventos WHERE tipo='click'").fetchone()[0]
        total_valoraciones = conn.execute("SELECT COUNT(*) FROM eventos WHERE tipo='feedback'").fetchone()[0]

    return {
        "resumen": {
            "total_enviados": total_enviados,
            "total_abiertos": total_abiertos,
            "total_clics": total_clics,
            "total_valoraciones": total_valoraciones,
        },
        "ediciones": [dict(e) for e in ediciones]
    }


@app.get("/api/edicion/{edicion}")
async def api_edicion(edicion: str):
    """Detalle de una edición: qué hizo cada contacto."""
    with get_db() as conn:
        info = conn.execute(
            "SELECT * FROM envios WHERE edicion=?", (edicion,)
        ).fetchone()

        eventos = conn.execute("""
            SELECT contact_id, email, tipo, valor, created_at
            FROM eventos WHERE edicion=?
            ORDER BY created_at ASC
        """, (edicion,)).fetchall()

    # Agrupar por contacto
    contactos = {}
    for ev in eventos:
        cid = ev["contact_id"] or ev["email"] or "desconocido"
        if cid not in contactos:
            contactos[cid] = {
                "contact_id": cid,
                "email": ev["email"],
                "abrio": False,
                "hora_apertura": None,
                "clics": [],
                "feedback": None,
                "temas": [],
                "whatsapp": False,
            }
        if ev["tipo"] == "open" and not contactos[cid]["abrio"]:
            contactos[cid]["abrio"] = True
            contactos[cid]["hora_apertura"] = ev["created_at"]
        elif ev["tipo"] == "click":
            contactos[cid]["clics"].append(ev["valor"])
        elif ev["tipo"] == "feedback":
            contactos[cid]["feedback"] = ev["valor"]
        elif ev["tipo"] == "tema":
            contactos[cid]["temas"].append(ev["valor"])
        elif ev["tipo"] == "whatsapp":
            contactos[cid]["whatsapp"] = True

    return {
        "edicion": dict(info) if info else {"edicion": edicion},
        "contactos": list(contactos.values())
    }


@app.get("/api/contacto/{contact_id}")
async def api_contacto(contact_id: str):
    """Historial completo de un suscriptor."""
    with get_db() as conn:
        eventos = conn.execute("""
            SELECT edicion, tipo, valor, created_at
            FROM eventos WHERE contact_id=?
            ORDER BY created_at DESC
        """, (contact_id,)).fetchall()

        temas = conn.execute("""
            SELECT valor, COUNT(*) as veces
            FROM eventos WHERE contact_id=? AND tipo='tema'
            GROUP BY valor ORDER BY veces DESC
        """, (contact_id,)).fetchall()

        feedback = conn.execute("""
            SELECT valor, COUNT(*) as veces
            FROM eventos WHERE contact_id=? AND tipo='feedback'
            GROUP BY valor ORDER BY veces DESC
        """, (contact_id,)).fetchall()

    return {
        "contact_id": contact_id,
        "eventos": [dict(e) for e in eventos],
        "temas_interes": [dict(t) for t in temas],
        "feedback_resumen": [dict(f) for f in feedback],
    }


@app.get("/api/export/csv")
async def export_csv():
    """Exporta todos los eventos a CSV."""
    with get_db() as conn:
        rows = conn.execute(
            "SELECT * FROM eventos ORDER BY created_at DESC"
        ).fetchall()

    lines = ["id,tipo,contact_id,email,edicion,valor,ip,created_at"]
    for r in rows:
        lines.append(f'{r["id"]},{r["tipo"]},{r["contact_id"] or ""},{r["email"] or ""},{r["edicion"] or ""},{r["valor"] or ""},{r["ip"] or ""},{r["created_at"]}')

    return Response(
        content="\n".join(lines),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=analytics_clinica_inteligente.csv"}
    )


# ── Endpoint para registrar envíos desde el script ────────────────────────────

@app.post("/api/registrar_envio")
async def registrar_envio(request: Request):
    """El script de envío llama a este endpoint para registrar cada edición enviada."""
    body = await request.json()
    with get_db() as conn:
        conn.execute(
            "INSERT OR REPLACE INTO envios (edicion, fecha, asunto, total) VALUES (?,?,?,?)",
            (body.get("edicion"), body.get("fecha"), body.get("asunto"), body.get("total", 0))
        )
    return {"ok": True}


# ── Panel web ──────────────────────────────────────────────────────────────────

@app.get("/", response_class=HTMLResponse)
async def panel(request: Request):
    return templates.TemplateResponse("panel.html", {"request": request})


# ── Arranque ───────────────────────────────────────────────────────────────────

@app.on_event("startup")
async def startup():
    init_db()


if __name__ == "__main__":
    import uvicorn
    port = int(os.environ.get("PORT", 8080))
    uvicorn.run("main:app", host="0.0.0.0", port=port, reload=False)
