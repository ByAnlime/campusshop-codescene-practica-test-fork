import unittest

from src.catalog import Catalog, Product, build_default_catalog


class TestCatalog(unittest.TestCase):
    def test_default_catalog_lists_active_books(self):
        catalog = build_default_catalog()
        books = catalog.list_active_by_category("books")
        self.assertEqual(len(books), 2)

    def test_reserve_stock_reduces_inventory(self):
        catalog = build_default_catalog()
        updated = catalog.reserve_stock("BOOK-001", 5)
        self.assertEqual(updated.stock, 20)

    def test_reserve_stock_fails_when_insufficient(self):
        catalog = Catalog()
        catalog.add_product(Product("SKU-1", "Item", "books", 10.0, 0.2, 2))
        with self.assertRaises(ValueError):
            catalog.reserve_stock("SKU-1", 5)

    def test_negative_price_rejected(self):
        catalog = Catalog()
        with self.assertRaises(ValueError):
            catalog.add_product(Product("BAD", "Invalid", "books", -1.0, 0.1, 1))


if __name__ == "__main__":
    unittest.main()
