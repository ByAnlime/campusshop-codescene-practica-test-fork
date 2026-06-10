# CampusShop Core

Motor de procesamiento de pedidos, catalogo de productos y exportacion de informes para **CampusShop**.

## Estructura del proyecto

```text
src/
├── catalog.py                 # Catalogo de productos y control de stock
├── discount_config.py         # Configuracion de cupones, descuentos, envios e impuestos
├── order_processor.py         # Procesamiento de pedidos y presupuestos
└── legacy_report_exporter.py  # Exportador historico de informes anuales y auditorias
tests/
├── test_catalog.py
├── test_order_processor.py
└── test_legacy_report_exporter.py
```

## Requisitos

- Python 3.9 o superior (no requiere dependencias externas).

## Ejecutar los tests

```bash
python3 -m unittest discover -s tests -v
```
