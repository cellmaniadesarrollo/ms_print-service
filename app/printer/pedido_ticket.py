import os
import textwrap
from datetime import timedelta, timezone

from app.printer.formatters.factura_formatter import _ascii, _preparar_logo
from app.printer.models.pedido import PedidoPrintRequest

TZ_EC = timezone(timedelta(hours=-5))
WIDTH = 42
SEP = "-" * WIDTH

# Mismo logo que usan las facturas y recibos (raíz del PrintService)
LOGO_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "image.png"
)


def _money(value: float) -> str:
    return f"${value:,.2f}"


def _date(value) -> str:
    return value.astimezone(TZ_EC).strftime("%d/%m/%Y %H:%M")


def _row(left: str, right: str) -> str:
    space = WIDTH - len(right)
    return _ascii(left)[: space - 1].ljust(space) + right + "\n"


def _wrap(text: str) -> str:
    return "".join(line + "\n" for line in textwrap.wrap(_ascii(text), WIDTH))


def _title(printer, text: str) -> None:
    printer.set(align="center", bold=True, font="a", width=2, height=2)
    printer.text(text + "\n")


def _body(printer, align: str = "left", bold: bool = False) -> None:
    printer.set(align=align, bold=bold, font="b", width=1, height=1)


def _logo(printer) -> None:
    if not os.path.exists(LOGO_PATH):
        return
    try:
        _body(printer, "center")
        printer.image(_preparar_logo(LOGO_PATH, 380), impl="bitImageRaster", center=True)
        printer.text("\n")
    except Exception as e:
        print(f"[WARN] No se pudo imprimir logo: {e}")


def _items(printer, req: PedidoPrintRequest) -> None:
    for item in req.items:
        printer.text(_wrap(f"{item.cantidad} x {item.descripcion}"))
        printer.text(_row("", _money(item.total)))
    printer.text(SEP + "\n")


def _totals(printer, req: PedidoPrintRequest) -> None:
    _body(printer, bold=True)
    label = "TOTAL" if req.precio_confirmado else "PRECIO ESTIMADO"
    printer.text(_row(label, _money(req.total)))
    printer.text(_row("ABONADO", _money(req.abonado)))
    printer.text(_row("SALDO PENDIENTE", _money(req.saldo)))
    if not req.precio_confirmado:
        _body(printer, "center")
        printer.text("\nEl precio es estimado y puede cambiar.\n")


def _print_order(printer, req: PedidoPrintRequest) -> None:
    _logo(printer)
    _title(printer, "PEDIDO")
    _body(printer, "center", True)
    printer.text(f"No. {req.numero}\n")
    if req.es_copia:
        printer.text("*** COPIA ***\n")

    _body(printer)
    printer.text(_wrap(f"Cliente: {req.cliente}"))
    printer.text(f"Fecha: {_date(req.fecha)}\n")
    printer.text(SEP + "\n")
    _items(printer, req)

    if req.abonos:
        _body(printer)
        for abono in req.abonos:
            printer.text(f"P{req.numero}-{abono.numero}  {_date(abono.fecha)}\n")
            printer.text(_row(abono.forma, _money(abono.monto)))
        printer.text(SEP + "\n")

    _totals(printer, req)

    if req.notas:
        _body(printer)
        printer.text(_wrap(f"Nota: {req.notas}"))


def _print_payment(printer, req: PedidoPrintRequest) -> None:
    for abono in req.abonos:
        _title(printer, f"P{req.numero}-{abono.numero}")
        _body(printer, "center", True)
        printer.text(f"ABONO - Pedido {req.numero}, pago {abono.numero}\n")
        if req.es_copia:
            printer.text("*** COPIA ***\n")

        _body(printer)
        printer.text(_wrap(f"Cliente: {req.cliente}"))
        printer.text(f"Fecha pago: {_date(abono.fecha)}\n")
        printer.text(SEP + "\n")

        _title(printer, _money(abono.monto))
        _body(printer, "center")
        printer.text(_ascii(abono.forma) + "\n")
        if abono.referencia:
            printer.text(_wrap(f"Ref. {abono.referencia}"))
        if abono.cobrado_por:
            printer.text(_wrap(f"Cobrado por: {abono.cobrado_por}"))
        _body(printer)
        printer.text(SEP + "\n")

    for item in req.items:
        printer.text(_wrap(f"{item.cantidad} x {item.descripcion}"))


def print_order_ticket(printer, req: PedidoPrintRequest, config=None) -> None:
    if req.tipo == "ABONO":
        _print_payment(printer, req)
    else:
        _print_order(printer, req)

    _body(printer, "center")
    printer.text("\nEste documento no es una factura.\n")
    printer.cut()