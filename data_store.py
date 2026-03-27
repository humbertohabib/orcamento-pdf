from __future__ import annotations

from copy import deepcopy
from datetime import date
from decimal import Decimal
from uuid import uuid4


class InMemoryStore:
    def __init__(self) -> None:
        self.clients: list[dict] = []
        self.quotes: list[dict] = []
        self._seed_data()

    def _seed_data(self) -> None:
        client = self.create_client(
            {
                "client_type": "Pessoa jurídica",
                "name": "Construtora Horizonte Ltda.",
                "trade_name": "Horizonte Obras",
                "document": "48.123.456/0001-90",
                "state_registration": "123.456.789.000",
                "email": "compras@horizonte.com.br",
                "phone": "(11) 3333-4444",
                "contact_name": "Mariana Alves",
                "contact_role": "Coordenadora de Compras",
                "whatsapp": "(11) 98888-7777",
                "postal_code": "01000-000",
                "street": "Rua das Palmeiras",
                "number": "250",
                "complement": "Sala 12",
                "district": "Centro",
                "city": "São Paulo",
                "state": "SP",
                "notes": "Cliente com histórico de aprovações rápidas.",
                "contact_preference": "WhatsApp",
                "status": "Ativo",
            }
        )

        self.create_quote(
            {
                "client_id": client["id"],
                "quote_number": "ORC-2026-0001",
                "title": "Adequação elétrica do escritório",
                "description": "Serviço de revisão elétrica e troca de pontos de iluminação.",
                "status": "Enviado",
                "issue_date": date.today().isoformat(),
                "valid_until": date.today().isoformat(),
                "seller_name": "Equipe Comercial",
                "payment_terms": "50% na aprovação e 50% na entrega.",
                "delivery_time": "Execução em até 7 dias úteis após aprovação.",
                "warranty": "Garantia de 90 dias para mão de obra.",
                "scope": "Inclui visita técnica, materiais básicos e mão de obra.",
                "notes": "Valores sujeitos a confirmação de estoque.",
                "discount_amount": Decimal("150.00"),
                "shipping_amount": Decimal("0"),
                "tax_amount": Decimal("0"),
                "items": [
                    {
                        "description": "Troca de 12 luminárias LED",
                        "quantity": Decimal("12"),
                        "unit": "un",
                        "unit_price": Decimal("89.90"),
                        "discount": Decimal("0"),
                    },
                    {
                        "description": "Mão de obra para adequação do circuito",
                        "quantity": Decimal("1"),
                        "unit": "serviço",
                        "unit_price": Decimal("980.00"),
                        "discount": Decimal("120.00"),
                    },
                ],
            }
        )

    def get_stats(self) -> dict:
        return {
            "clients": len(self.clients),
            "quotes": len(self.quotes),
            "sent_quotes": len([quote for quote in self.quotes if quote["status"] == "Enviado"]),
            "approved_quotes": len(
                [quote for quote in self.quotes if quote["status"] == "Aprovado"]
            ),
        }

    def next_quote_number(self) -> str:
        return f"ORC-{date.today().year}-{len(self.quotes) + 1:04d}"

    def create_client(self, payload: dict) -> dict:
        client = deepcopy(payload)
        client["id"] = uuid4().hex[:12]
        client["created_at"] = date.today().isoformat()
        self.clients.append(client)
        return deepcopy(client)

    def list_clients(self, search: str = "", limit: int | None = None) -> list[dict]:
        clients = self.clients
        if search:
            term = search.lower()
            clients = [
                client
                for client in clients
                if term in client["name"].lower()
                or term in client.get("trade_name", "").lower()
                or term in client.get("document", "").lower()
            ]
        ordered = sorted(clients, key=lambda client: client["name"].lower())
        if limit is not None:
            ordered = ordered[:limit]
        return deepcopy(ordered)

    def get_client(self, client_id: str) -> dict | None:
        for client in self.clients:
            if client["id"] == client_id:
                return deepcopy(client)
        return None

    def create_quote(self, payload: dict) -> dict:
        quote = deepcopy(payload)
        quote["id"] = uuid4().hex[:12]
        self._calculate_totals(quote)
        self.quotes.append(quote)
        return deepcopy(quote)

    def _calculate_totals(self, quote: dict) -> None:
        subtotal = Decimal("0")
        items = []
        for item in quote["items"]:
            quantity = Decimal(str(item["quantity"]))
            unit_price = Decimal(str(item["unit_price"]))
            discount = Decimal(str(item.get("discount", 0)))
            line_total = (quantity * unit_price) - discount
            normalized = {
                **item,
                "quantity": quantity,
                "unit_price": unit_price,
                "discount": discount,
                "line_total": line_total,
            }
            items.append(normalized)
            subtotal += line_total

        quote["items"] = items
        quote["subtotal"] = subtotal
        quote["discount_amount"] = Decimal(str(quote.get("discount_amount", 0)))
        quote["shipping_amount"] = Decimal(str(quote.get("shipping_amount", 0)))
        quote["tax_amount"] = Decimal(str(quote.get("tax_amount", 0)))
        quote["total"] = (
            subtotal
            - quote["discount_amount"]
            + quote["shipping_amount"]
            + quote["tax_amount"]
        )

    def list_quotes(self, limit: int | None = None) -> list[dict]:
        ordered = sorted(self.quotes, key=lambda quote: quote["quote_number"], reverse=True)
        if limit is not None:
            ordered = ordered[:limit]
        return deepcopy(ordered)

    def list_quotes_for_client(self, client_id: str) -> list[dict]:
        quotes = [quote for quote in self.quotes if quote["client_id"] == client_id]
        return deepcopy(sorted(quotes, key=lambda quote: quote["quote_number"], reverse=True))

    def get_quote(self, quote_id: str) -> dict | None:
        for quote in self.quotes:
            if quote["id"] == quote_id:
                return deepcopy(quote)
        return None
