# app/printer/warranty_ticket.py
import textwrap
from datetime import datetime

from escpos.printer import Dummy

BRAND = "TEAMCELLMANIA"
CONTACT = ["Tel: 07-2243506", "Azogues, Luis Cordero 4-17 y Sucre"]

# ─────────────────────────────────────────────────────────────────────────────
# Garantía OPEN BOX / ORIGINAL OPEN BOX (equipos de segunda, 6 meses)
# ─────────────────────────────────────────────────────────────────────────────
COVERAGE = [
    "Defectos de fabrica en componentes internos.",
    "Fallos del sistema operativo que no sean por uso inadecuado.",
    "Problemas de rendimiento o encendido que no deriven de golpes, caidas o liquidos.",
]
EXCLUSIONS = [
    "Danos por golpes, caidas, presion excesiva o mal uso.",
    "Contacto con liquidos, humedad, corrosion u oxidacion.",
    "Danos en pantalla, carcasa, accesorios o partes esteticas.",
    "Manipulacion de software (root, jailbreak, flasheo de ROMs).",
    "Reparacion por terceros ajenos a TeamCellMania.",
    "Uso de cargadores o accesorios no originales.",
]
PROCEDURE = [
    "Presentar este certificado junto con el recibo o factura.",
    "El dispositivo sera evaluado por el servicio tecnico.",
    "Si el dano esta cubierto, se repara o reemplaza sin costo.",
    "Si no esta cubierto, se entrega presupuesto sin obligacion de aceptarlo.",
]
NOTES = [
    "El dispositivo Open Box fue revisado y funciona perfectamente.",
    "La garantia no es transferible.",
    "Guarda tu recibo o factura: es necesario para validar la garantia.",
]

# ─────────────────────────────────────────────────────────────────────────────
# Garantía ORIGINAL CELL (celulares nuevos, 12 meses)
# ─────────────────────────────────────────────────────────────────────────────
CELL_COVERAGE = [
    "Falla de componentes internos o del sistema.",
    "Problemas de pantalla o tactil sin impacto externo.",
    "Bateria defectuosa desde origen.",
    "Fallas en cargadores, cables o accesorios originales sin danos fisicos.",
]
CELL_EXCLUSIONS = [
    "Danos fisicos: golpes, pantallas rotas, carcasa rajada.",
    "Humedad o liquidos.",
    "Manipulacion por terceros o tecnicos no autorizados.",
    "Uso de accesorios genericos o no compatibles.",
    "Alteracion del software o desbloqueo no autorizado.",
    "IMEI o numero de serie alterado o ilegible.",
]
CELL_PROCEDURE = [
    "Escribenos al 0983775790.",
    "Indica numero de factura, fecha de compra y descripcion del problema.",
    "Adjunta fotos o video si es posible.",
    "Nuestro equipo evaluara el caso y te indicara los pasos a seguir.",
]
CELL_NOTES = [
    "Todos los productos vendidos por TeamCellMania son nuevos y 100% originales.",
    "Guarda tu factura: es necesario para validar la garantia.",
]


def _fmt_date(v) -> str:
    try:
        return datetime.fromisoformat(str(v).replace("Z", "+00:00")).strftime("%d/%m/%Y")
    except Exception:
        return str(v or "N/A")


def _cond_label(c) -> str:
    return {
        "ORIGINAL_OPEN_BOX": "ORIGINAL OPEN BOX",
        "ORIGINAL_CELL": "ORIGINAL CELL",
    }.get(c, "OPEN BOX")


def _wrap(p, text: str, ancho: int, prefix: str = "") -> None:
    sub = " " * len(prefix)
    for line in textwrap.wrap(text, ancho, initial_indent=prefix, subsequent_indent=sub) or [""]:
        p.text(line + "\n")


def _section(p, title: str, items: list, ancho: int, numbered: bool = False) -> None:
    p.text("\n")
    p.set(align="left", bold=True)
    p.text(title + "\n")
    p.set(align="left", bold=False)
    for i, it in enumerate(items, 1):
        _wrap(p, it, ancho, f"{i}. " if numbered else "- ")


def build_open_box_warranty_bytes(g: dict, ancho: int = 48, doc_label: str = "Recibo") -> bytes:
    """Genera los bytes ESC/POS del certificado de garantía OPEN BOX / ORIGINAL OPEN BOX."""
    p = Dummy()
    sep = "-" * ancho + "\n"

    p.set(align="center", bold=True, width=2, height=2)
    p.text(BRAND + "\n")
    p.set(align="center", bold=True, width=1, height=1)
    p.text("CERTIFICADO DE GARANTIA\n")
    p.set(align="left", bold=False, width=1, height=1)
    p.text(sep)

    _wrap(
        p,
        "TeamCellMania garantiza el correcto funcionamiento del dispositivo "
        "Open Box adquirido, por 6 meses a partir de la fecha de compra.",
        ancho,
    )

    _section(p, "COBERTURA", COVERAGE, ancho)
    _section(p, "EXCLUSIONES (NO CUBRE)", EXCLUSIONS, ancho)
    _section(p, "COMO HACER VALIDA LA GARANTIA", PROCEDURE, ancho, numbered=True)
    _section(p, "OBSERVACIONES", NOTES, ancho)

    p.text("\n" + sep)
    p.set(align="left", bold=True)
    p.text("PRODUCTO\n")
    p.set(align="left", bold=False)
    for it in g.get("items", []):
        _wrap(p, f"{it.get('descripcion', '')} ({_cond_label(it.get('condicion'))})", ancho)
        p.set(align="right", bold=True)
        p.text(f"${float(it.get('total', 0)):,.2f}\n")
        p.set(align="left", bold=False)
    p.text(sep)

    p.text(f"{doc_label} No: {g.get('numero') or 'N/A'}\n")
    p.text(f"Fecha de compra: {_fmt_date(g.get('fecha'))}\n")
    p.text(f"Cliente: {g.get('cliente_nombre') or 'N/A'}\n")
    p.text(f"Cedula: {g.get('cliente_identificacion') or 'N/A'}\n")

    p.set(align="center", bold=True)
    p.text("\nFIRMA ACEPTANDO LAS CONDICIONES\n\n\n")
    p.set(align="center", bold=False)
    p.text("_" * (ancho - 12) + "\n")
    p.text("Firma Cliente\n\n\n")
    p.text("_" * (ancho - 12) + "\n")
    p.text(f"Vendedor: {g.get('vendedor_nombre') or 'N/A'}\n")
    p.text(f"CI: {g.get('vendedor_identificacion') or '____________'}\n\n")

    p.text(sep)
    p.set(align="center", bold=True)
    p.text(BRAND + "\n")
    p.set(align="center", bold=False)
    for c in CONTACT:
        p.text(c + "\n")

    p.text("\n\n")
    p.cut()
    return p.output


def build_original_cell_warranty_bytes(g: dict, ancho: int = 48, doc_label: str = "Factura") -> bytes:
    """Genera los bytes ESC/POS del certificado de garantía ORIGINAL CELL (12 meses)."""
    p = Dummy()
    sep = "-" * ancho + "\n"

    p.set(align="center", bold=True, width=2, height=2)
    p.text(BRAND + "\n")
    p.set(align="center", bold=True, width=1, height=1)
    p.text("CERTIFICADO DE GARANTIA\n")
    p.set(align="left", bold=False, width=1, height=1)
    p.text(sep)

    _wrap(
        p,
        "Gracias por confiar en TeamCellMania. Tu celular nuevo cuenta con garantia "
        "oficial por 12 meses a partir de la fecha de compra.",
        ancho,
    )

    _section(p, "COBERTURA", CELL_COVERAGE, ancho)
    _section(p, "EXCLUSIONES (NO CUBRE)", CELL_EXCLUSIONS, ancho)
    _section(p, "COMO SOLICITAR SOPORTE", CELL_PROCEDURE, ancho, numbered=True)
    _section(p, "IMPORTANTE", CELL_NOTES, ancho)

    p.text("\n" + sep)
    p.set(align="left", bold=True)
    p.text("PRODUCTO\n")
    p.set(align="left", bold=False)
    for it in g.get("items", []):
        _wrap(p, f"{it.get('descripcion', '')} (ORIGINAL CELL)", ancho)
        p.set(align="right", bold=True)
        p.text(f"${float(it.get('total', 0)):,.2f}\n")
        p.set(align="left", bold=False)
    p.text(sep)

    p.text(f"{doc_label} No: {g.get('numero') or 'N/A'}\n")
    p.text(f"Fecha de compra: {_fmt_date(g.get('fecha'))}\n")
    p.text(f"Cliente: {g.get('cliente_nombre') or 'N/A'}\n")
    p.text(f"Cedula: {g.get('cliente_identificacion') or 'N/A'}\n")

    p.set(align="center", bold=True)
    p.text("\nFIRMA ACEPTANDO LAS CONDICIONES\n\n\n")
    p.set(align="center", bold=False)
    p.text("_" * (ancho - 12) + "\n")
    p.text("Firma Cliente\n\n\n")
    p.text("_" * (ancho - 12) + "\n")
    p.text(f"Vendedor: {g.get('vendedor_nombre') or 'N/A'}\n")
    p.text(f"CI: {g.get('vendedor_identificacion') or '____________'}\n\n")

    p.text(sep)
    p.set(align="center", bold=True)
    p.text(BRAND + "\n")
    p.set(align="center", bold=False)
    for c in CONTACT:
        p.text(c + "\n")

    p.text("\n\n")
    p.cut()
    return p.output


def build_warranty_bytes(g: dict, ancho: int = 48, doc_label: str = "Recibo") -> bytes:
    """
    Enrutador: separa los ítems por condición e imprime un certificado por tipo.
      - OPEN_BOX / ORIGINAL_OPEN_BOX -> garantía de segunda (6 meses)
      - ORIGINAL_CELL                -> garantía de celular nuevo (12 meses)
    """
    items = g.get("items", [])
    cell = [i for i in items if i.get("condicion") == "ORIGINAL_CELL"]
    box = [i for i in items if i.get("condicion") != "ORIGINAL_CELL"]

    out = b""
    if box:
        out += build_open_box_warranty_bytes({**g, "items": box}, ancho, doc_label)
    if cell:
        out += build_original_cell_warranty_bytes({**g, "items": cell}, ancho, doc_label)
    return out