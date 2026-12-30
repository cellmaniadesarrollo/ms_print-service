from datetime import datetime
from typing import List, Literal, Optional

from pydantic import BaseModel


class ItemPedido(BaseModel):
    cantidad: int
    descripcion: str
    total: float


class AbonoPedido(BaseModel):
    numero: int = 0
    monto: float
    forma: str
    fecha: datetime
    referencia: Optional[str] = None
    cobrado_por: Optional[str] = None


class PedidoPrintRequest(BaseModel):
    tipo: Literal["PEDIDO", "ABONO"]
    numero: int
    cliente: str
    fecha: datetime
    precio_confirmado: bool = False
    items: List[ItemPedido] = []
    total: float
    abonado: float
    saldo: float
    abonos: List[AbonoPedido] = []
    notas: Optional[str] = None
    es_copia: bool = False