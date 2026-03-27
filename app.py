from __future__ import annotations

from datetime import date, datetime, timedelta
from decimal import Decimal, InvalidOperation
from io import BytesIO
from uuid import uuid4

from flask import Flask, redirect, render_template, request, send_file, url_for

from data_store import InMemoryStore
from pdf_generator import build_quote_pdf


app = Flask(__name__)
app.config["SECRET_KEY"] = "orcamento-pdf-mvp"
store = InMemoryStore()


COMPANY_PROFILE = {
    "name": "Sua Empresa Serviços e Soluções",
    "document": "CNPJ 12.345.678/0001-99",
    "phone": "(11) 99999-0000",
    "email": "contato@suaempresa.com.br",
    "website": "www.suaempresa.com.br",
    "address": "Av. Modelo, 1500 - Centro - São Paulo/SP",
}


def _form_value(name: str, default: str = "") -> str:
    return request.form.get(name, default).strip()


def _decimal_value(name: str, default: str = "0") -> Decimal:
    raw = request.form.get(name, default).strip().replace(".", "").replace(",", ".")
    if not raw:
        raw = default
    try:
        return Decimal(raw)
    except InvalidOperation:
        return Decimal(default)


def _build_client_payload() -> dict:
    return {
        "client_type": _form_value("client_type", "Pessoa jurídica"),
        "name": _form_value("name"),
        "trade_name": _form_value("trade_name"),
        "document": _form_value("document"),
        "state_registration": _form_value("state_registration"),
        "email": _form_value("email"),
        "phone": _form_value("phone"),
        "contact_name": _form_value("contact_name"),
        "contact_role": _form_value("contact_role"),
        "whatsapp": _form_value("whatsapp"),
        "postal_code": _form_value("postal_code"),
        "street": _form_value("street"),
        "number": _form_value("number"),
        "complement": _form_value("complement"),
        "district": _form_value("district"),
        "city": _form_value("city"),
        "state": _form_value("state"),
        "notes": _form_value("notes"),
        "contact_preference": _form_value("contact_preference", "WhatsApp"),
        "status": _form_value("status", "Ativo"),
    }


def _build_quote_items() -> list[dict]:
    descriptions = request.form.getlist("item_description")
    quantities = request.form.getlist("item_quantity")
    units = request.form.getlist("item_unit")
    unit_prices = request.form.getlist("item_unit_price")
    discounts = request.form.getlist("item_discount")

    items = []
    for index, description in enumerate(descriptions):
        description = description.strip()
        if not description:
            continue

        quantity_raw = (quantities[index] if index < len(quantities) else "1").strip()
        unit_price_raw = (unit_prices[index] if index < len(unit_prices) else "0").strip()
        discount_raw = (discounts[index] if index < len(discounts) else "0").strip()

        try:
            quantity = Decimal(quantity_raw.replace(",", "."))
        except InvalidOperation:
            quantity = Decimal("1")

        try:
            unit_price = Decimal(unit_price_raw.replace(".", "").replace(",", "."))
        except InvalidOperation:
            unit_price = Decimal("0")

        try:
            discount = Decimal(discount_raw.replace(".", "").replace(",", "."))
        except InvalidOperation:
            discount = Decimal("0")

        items.append(
            {
                "description": description,
                "quantity": quantity,
                "unit": (units[index] if index < len(units) else "un").strip() or "un",
                "unit_price": unit_price,
                "discount": discount,
            }
        )
    return items


@app.template_filter("currency_br")
def currency_br(value: Decimal | int | float | str) -> str:
    amount = Decimal(str(value))
    formatted = f"{amount:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return f"R$ {formatted}"


@app.template_filter("date_br")
def date_br(value: date | datetime | str) -> str:
    if isinstance(value, str):
        if not value:
            return ""
        value = datetime.fromisoformat(value).date()
    elif isinstance(value, datetime):
        value = value.date()
    return value.strftime("%d/%m/%Y")


@app.route("/")
def dashboard():
    return render_template(
        "dashboard.html",
        company=COMPANY_PROFILE,
        stats=store.get_stats(),
        clients=store.list_clients(limit=5),
        quotes=store.list_quotes(limit=5),
    )


@app.route("/clientes")
def clients():
    search = request.args.get("q", "").strip()
    return render_template(
        "clients.html",
        company=COMPANY_PROFILE,
        search=search,
        clients=store.list_clients(search=search),
    )


@app.route("/clientes/novo", methods=["GET", "POST"])
def client_create():
    errors = []
    form_data = {}
    if request.method == "POST":
        form_data = _build_client_payload()
        if not form_data["name"]:
            errors.append("Informe o nome do cliente ou razão social.")
        if not form_data["document"]:
            errors.append("Informe o CPF ou CNPJ.")
        if not form_data["phone"] and not form_data["whatsapp"]:
            errors.append("Informe ao menos um telefone ou WhatsApp.")

        if not errors:
            client = store.create_client(form_data)
            return redirect(url_for("client_detail", client_id=client["id"]))

    return render_template(
        "client_form.html",
        company=COMPANY_PROFILE,
        errors=errors,
        form_data=form_data,
    )


@app.route("/clientes/<client_id>")
def client_detail(client_id: str):
    client = store.get_client(client_id)
    if not client:
        return redirect(url_for("clients"))
    client_quotes = store.list_quotes_for_client(client_id)
    return render_template(
        "client_detail.html",
        company=COMPANY_PROFILE,
        client=client,
        quotes=client_quotes,
    )


@app.route("/orcamentos")
def quotes():
    return render_template(
        "quotes.html",
        company=COMPANY_PROFILE,
        quotes=store.list_quotes(),
    )


@app.route("/orcamentos/novo", methods=["GET", "POST"])
def quote_create():
    errors = []
    clients = store.list_clients()
    if request.method == "POST":
        client_id = _form_value("client_id")
        items = _build_quote_items()
        if not client_id:
            errors.append("Selecione um cliente para o orçamento.")
        if not items:
            errors.append("Adicione pelo menos um item ao orçamento.")

        if not errors:
            quote = store.create_quote(
                {
                    "client_id": client_id,
                    "quote_number": _form_value("quote_number", store.next_quote_number()),
                    "title": _form_value("title", "Proposta comercial"),
                    "description": _form_value("description"),
                    "status": _form_value("status", "Em elaboração"),
                    "issue_date": _form_value("issue_date", date.today().isoformat()),
                    "valid_until": _form_value(
                        "valid_until", (date.today() + timedelta(days=7)).isoformat()
                    ),
                    "seller_name": _form_value("seller_name", "Equipe Comercial"),
                    "payment_terms": _form_value("payment_terms"),
                    "delivery_time": _form_value("delivery_time"),
                    "warranty": _form_value("warranty"),
                    "scope": _form_value("scope"),
                    "notes": _form_value("notes"),
                    "items": items,
                    "discount_amount": _decimal_value("discount_amount"),
                    "shipping_amount": _decimal_value("shipping_amount"),
                    "tax_amount": _decimal_value("tax_amount"),
                }
            )
            return redirect(url_for("quote_detail", quote_id=quote["id"]))

    return render_template(
        "quote_form.html",
        company=COMPANY_PROFILE,
        clients=clients,
        errors=errors,
        default_issue_date=date.today().isoformat(),
        default_valid_until=(date.today() + timedelta(days=7)).isoformat(),
        default_quote_number=store.next_quote_number(),
    )


@app.route("/orcamentos/<quote_id>")
def quote_detail(quote_id: str):
    quote = store.get_quote(quote_id)
    if not quote:
        return redirect(url_for("quotes"))

    client = store.get_client(quote["client_id"])
    return render_template(
        "quote_detail.html",
        company=COMPANY_PROFILE,
        quote=quote,
        client=client,
    )


@app.route("/orcamentos/<quote_id>/pdf")
def quote_pdf(quote_id: str):
    quote = store.get_quote(quote_id)
    if not quote:
        return redirect(url_for("quotes"))

    client = store.get_client(quote["client_id"])
    pdf_bytes = build_quote_pdf(company=COMPANY_PROFILE, client=client, quote=quote)
    filename = f"orcamento-{quote['quote_number']}-{uuid4().hex[:8]}.pdf"
    return send_file(
        BytesIO(pdf_bytes),
        mimetype="application/pdf",
        as_attachment=True,
        download_name=filename,
    )


if __name__ == "__main__":
    app.run(debug=True)
