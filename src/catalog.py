"""Catalogo de productos de CampusShop."""

from __future__ import annotations

from dataclasses import dataclass, replace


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
    """Gestiona el inventario y consultas de productos."""

    def __init__(self) -> None:
        self._products: dict[str, Product] = {}

    def add_product(self, product: Product) -> None:
        if product.unit_price < 0:
            raise ValueError("El precio unitario no puede ser negativo.")
        if product.stock < 0:
            raise ValueError("El stock inicial no puede ser negativo.")
        self._products[product.sku] = product

    def get_product(self, sku: str) -> Product | None:
        return self._products.get(sku)

    def list_active_by_category(self, category: str) -> list[Product]:
        return [
            product
            for product in self._products.values()
            if product.active and product.category == category
        ]

    def has_sufficient_stock(self, sku: str, quantity: int) -> bool:
        product = self.get_product(sku)
        if product is None or not product.active or quantity <= 0:
            return False
        return product.stock >= quantity

    def reserve_stock(self, sku: str, quantity: int) -> Product:
        if not self.has_sufficient_stock(sku, quantity):
            raise ValueError(f"Stock insuficiente para {sku}.")
        current = self._products[sku]
        updated = replace(current, stock=current.stock - quantity)
        self._products[sku] = updated
        return updated


def build_default_catalog() -> Catalog:
    """Crea un catalogo de ejemplo para pruebas locales."""
    catalog = Catalog()
    default_items = [
        Product("BOOK-001", "Ingenieria del Software", "books", 35.0, 0.8, 25),
        Product("BOOK-002", "Refactoring", "books", 45.0, 0.9, 15),
        Product("TECH-101", "Teclado Mecanico", "electronics", 89.0, 1.1, 12),
        Product("APP-201", "Sudadera Universidad", "apparel", 29.0, 0.5, 40),
    ]
    for item in default_items:
        catalog.add_product(item)
    return catalog
