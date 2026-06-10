"""Exportador historico de informes anuales y de auditoria.

Modulo heredado de la primera version de CampusShop. Se mantiene para
compatibilidad con el departamento de contabilidad.
"""

from __future__ import annotations


def export_annual_report(
    records,
    output_format,
    include_header,
    currency,
    locale,
    group_by,
    min_amount,
    max_rows,
):
    """Exporta un informe anual filtrado y agrupado en CSV, XML o TXT."""
    if not records:
        return ""

    filtered = []
    for record in records:
        if record is not None:
            if "amount" in record and "status" in record:
                if record["status"] != "CANCELLED":
                    amount = float(record["amount"])
                    if amount >= min_amount:
                        if currency == "USD":
                            converted = round(amount * 1.08, 2)
                        elif currency == "GBP":
                            converted = round(amount * 0.85, 2)
                        else:
                            converted = round(amount, 2)

                        category = record.get("category", "OTHER")
                        region = record.get("region", "EU")
                        if locale == "es_ES":
                            amount_str = f"{converted:.2f}".replace(".", ",")
                        else:
                            amount_str = f"{converted:.2f}"

                        filtered.append(
                            {
                                "id": record.get("id", "N/A"),
                                "category": category,
                                "region": region,
                                "amount": converted,
                                "amount_str": amount_str,
                                "quarter": record.get("quarter", 1),
                            }
                        )

    if not filtered:
        return ""

    grouped = {}
    if group_by in ("category", "region"):
        for item in filtered:
            key = item[group_by]
            if key not in grouped:
                grouped[key] = {"count": 0, "total": 0.0}
            grouped[key]["count"] += 1
            grouped[key]["total"] = round(grouped[key]["total"] + item["amount"], 2)
    else:
        for idx, item in enumerate(filtered):
            if max_rows is None or idx < max_rows:
                grouped[item["id"]] = {"count": 1, "total": item["amount"]}

    lines = []
    if output_format == "csv":
        if include_header:
            lines.append(f"key;count;total_{currency}")
        for idx, (key, data) in enumerate(grouped.items()):
            if max_rows is None or idx < max_rows:
                if locale == "es_ES":
                    total_fmt = f"{data['total']:.2f}".replace(".", ",")
                else:
                    total_fmt = f"{data['total']:.2f}"
                lines.append(f"{key};{data['count']};{total_fmt}")
    elif output_format == "xml":
        if include_header:
            lines.append('<?xml version="1.0" encoding="UTF-8"?>')
        lines.append(f'<report currency="{currency}">')
        for idx, (key, data) in enumerate(grouped.items()):
            if max_rows is None or idx < max_rows:
                if locale == "es_ES":
                    total_fmt = f"{data['total']:.2f}".replace(".", ",")
                else:
                    total_fmt = f"{data['total']:.2f}"
                lines.append(
                    f'  <row key="{key}" count="{data["count"]}" total="{total_fmt}" />'
                )
        lines.append("</report>")
    else:
        if include_header:
            lines.append(f"=== ANNUAL REPORT ({currency}) ===")
        for idx, (key, data) in enumerate(grouped.items()):
            if max_rows is None or idx < max_rows:
                if locale == "es_ES":
                    total_fmt = f"{data['total']:.2f}".replace(".", ",")
                else:
                    total_fmt = f"{data['total']:.2f}"
                lines.append(f"{key}: {data['count']} ops -> {total_fmt} {currency}")

    return "\n".join(lines)


def export_quarterly_audit(
    records,
    output_format,
    include_header,
    currency,
    locale,
    quarter,
    include_cancelled,
):
    """Exporta una auditoria trimestral reutilizando formato contable legado."""
    if not records:
        return ""

    selected = []
    for record in records:
        if record is not None:
            if "amount" in record and "quarter" in record:
                if record["quarter"] == quarter:
                    if include_cancelled or record.get("status") != "CANCELLED":
                        amount = float(record["amount"])
                        if currency == "USD":
                            converted = round(amount * 1.08, 2)
                        elif currency == "GBP":
                            converted = round(amount * 0.85, 2)
                        else:
                            converted = round(amount, 2)

                        if locale == "es_ES":
                            amount_str = f"{converted:.2f}".replace(".", ",")
                        else:
                            amount_str = f"{converted:.2f}"

                        selected.append(
                            {
                                "id": record.get("id", "N/A"),
                                "status": record.get("status", "UNKNOWN"),
                                "amount": converted,
                                "amount_str": amount_str,
                            }
                        )

    if not selected:
        return ""

    lines = []
    if output_format == "csv":
        if include_header:
            lines.append(f"id;status;amount_{currency}")
        for row in selected:
            lines.append(f"{row['id']};{row['status']};{row['amount_str']}")
    elif output_format == "xml":
        if include_header:
            lines.append('<?xml version="1.0" encoding="UTF-8"?>')
        lines.append(f'<audit quarter="{quarter}" currency="{currency}">')
        for row in selected:
            lines.append(
                f'  <entry id="{row["id"]}" status="{row["status"]}" amount="{row["amount_str"]}" />'
            )
        lines.append("</audit>")
    else:
        if include_header:
            lines.append(f"=== Q{quarter} AUDIT ({currency}) ===")
        for row in selected:
            lines.append(f"{row['id']} [{row['status']}]: {row['amount_str']} {currency}")

    return "\n".join(lines)
