"""Catalogo de productos de CampusShop."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Product:
    sku: str
    name: str
    category: str
    unit_price: float
    weight_kg: float
    stock: int
    active: bool = True


class Catalog:
    """Gestiona el inventario basico de productos."""

    def __init__(self) -> None:
        self._products: dict[str, Product] = {}

    def add_product(self, product: Product) -> None:
        self._products[product.sku] = product

    def get_product(self, sku: str) -> Product | None:
        return self._products.get(sku)
