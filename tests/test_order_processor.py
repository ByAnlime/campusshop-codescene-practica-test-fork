import unittest

from src.order_processor import (
    calculate_quote_preview,
    format_order_status,
    process_order,
)


class TestOrderProcessor(unittest.TestCase):
    def test_empty_items_rejected(self):
        result = process_order([], {"id": "C1"}, {"country": "ES"})
        self.assertEqual(result["status"], "REJECTED")
        self.assertEqual(result["priority"], "LOW")
        self.assertEqual(result["status_label"], "Pedido rechazado")

    def test_missing_customer_rejected(self):
        items = [{"sku": "B1", "category": "books", "unit_price": 20.0, "quantity": 1}]
        result = process_order(items, {}, {"country": "ES"})
        self.assertEqual(result["status"], "REJECTED")
        self.assertIn("Falta identificador de cliente.", result["errors"])

    def test_inactive_and_stock_errors_rejected(self):
        items = [
            {"sku": "B1", "category": "books", "unit_price": 20.0, "quantity": 1, "active": False},
            {"sku": "B2", "category": "books", "unit_price": 20.0, "quantity": 5, "stock": 2},
        ]
        result = process_order(items, {"id": "C1"}, {"country": "ES"})
        self.assertEqual(result["status"], "REJECTED")
        self.assertEqual(len(result["errors"]), 2)

    def test_regular_customer_spain_standard_order(self):
        items = [
            {"sku": "B1", "category": "books", "unit_price": 20.0, "quantity": 2, "weight_kg": 0.5}
        ]
        result = process_order(items, {"id": "C1", "tier": "regular"}, {"country": "ES"})
        self.assertEqual(result["status"], "CONFIRMED")
        self.assertEqual(result["subtotal"], 40.0)
        self.assertEqual(result["discount"], 0.0)
        self.assertEqual(result["shipping_cost"], 4.99)
        self.assertEqual(result["tax"], 8.4)
        self.assertEqual(result["total"], 53.39)
        self.assertEqual(result["priority"], "LOW")

    def test_bulk_books_discount_and_free_shipping(self):
        items = [
            {"sku": "B1", "category": "books", "unit_price": 16.0, "quantity": 10, "weight_kg": 0.4}
        ]
        result = process_order(items, {"id": "C2", "tier": "regular"}, {"country": "ES"})
        # 160.0 subtotal, 15% bulk books discount (>= 10 qty) = 24.0 -> 136.0 >= 100 EU free shipping
        self.assertEqual(result["subtotal"], 160.0)
        self.assertEqual(result["discount"], 24.0)
        self.assertEqual(result["shipping_cost"], 0.0)
        self.assertEqual(result["tax"], 28.56)
        self.assertEqual(result["total"], 164.56)
        self.assertEqual(result["priority"], "STANDARD")

    def test_verified_student_with_electronics_and_coupon(self):
        items = [
            {"sku": "T1", "category": "electronics", "unit_price": 100.0, "quantity": 2, "weight_kg": 1.0}
        ]
        customer = {
            "id": "S1",
            "tier": "student",
            "verified_student": True,
            "coupon_code": "WELCOME10",
        }
        result = process_order(items, customer, {"country": "ES"})
        # subtotal=200; electronics bulk 5%=10 -> 190
        # student + electronics>=150 => 10% of 190 = 19 -> 171
        # WELCOME10 => 10% of 171 = 17.1 -> total_discount=46.1 -> discounted=153.9
        self.assertEqual(result["subtotal"], 200.0)
        self.assertEqual(result["discount"], 46.1)
        self.assertEqual(result["shipping_cost"], 0.0)
        self.assertEqual(result["tax"], 32.32)
        self.assertEqual(result["total"], 186.22)

    def test_unverified_student_gets_no_loyalty_discount(self):
        items = [{"sku": "B1", "category": "books", "unit_price": 30.0, "quantity": 2}]
        customer = {"id": "S2", "tier": "student", "verified_student": False}
        result = process_order(items, customer, {"country": "ES"})
        self.assertEqual(result["discount"], 0.0)

    def test_vip_blackfriday_cap_express_urgent_fragile_gift(self):
        items = [
            {
                "sku": "T2",
                "category": "electronics",
                "unit_price": 150.0,
                "quantity": 2,
                "weight_kg": 1.5,
                "fragile": True,
            }
        ]
        customer = {
            "id": "V1",
            "tier": "vip",
            "years_active": 4,
            "coupon_code": "BLACKFRIDAY",
        }
        shipping = {"country": "FR", "express": True, "is_gift": True}
        result = process_order(items, customer, shipping)
        # subtotal=300; electronics 5%=15 -> 285
        # vip>=200 => 18% of 285 = 51.3 -> 233.7
        # vip+BLACKFRIDAY capped at 10% => 23.37 -> total_discount=89.67 -> discounted=210.33
        # free shipping (EU & >=100), express FR = 14.99, gift 2*2.50=5.0, fragile=4.0 => 23.99
        # FR tax 20% of 210.33 = 42.07
        self.assertEqual(result["discount"], 89.67)
        self.assertEqual(result["shipping_cost"], 23.99)
        self.assertEqual(result["tax"], 42.07)
        self.assertEqual(result["total"], 276.39)
        self.assertEqual(result["priority"], "URGENT")

    def test_international_shipping_us_heavy_and_flat_coupon(self):
        items = [
            {"sku": "A1", "category": "apparel", "unit_price": 15.0, "quantity": 4, "weight_kg": 1.5}
        ]
        customer = {"id": "C9", "tier": "regular", "coupon_code": "CAMPUS5"}
        result = process_order(items, customer, {"country": "US", "express": False})
        # subtotal=60; apparel bulk 12%=7.2 -> 52.8; CAMPUS5 flat=5.0 -> discount=12.2 -> 47.8
        # US weight=6.0 (>5kg) => 39.99; US tax 8% of 47.8 = 3.82
        self.assertEqual(result["discount"], 12.2)
        self.assertEqual(result["shipping_cost"], 39.99)
        self.assertEqual(result["tax"], 3.82)
        self.assertEqual(result["total"], 91.61)

    def test_freeship_coupon_applies(self):
        items = [{"sku": "B1", "category": "books", "unit_price": 20.0, "quantity": 2}]
        customer = {"id": "C4", "tier": "regular", "coupon_code": "FREESHIP"}
        result = process_order(items, customer, {"country": "ES"})
        self.assertEqual(result["shipping_cost"], 0.0)

    def test_quote_preview_matches_discount_logic(self):
        items = [
            {"sku": "B1", "category": "books", "unit_price": 15.0, "quantity": 10}
        ]
        quote = calculate_quote_preview(items, {"id": "C2", "tier": "regular"}, {"country": "ES"})
        self.assertEqual(quote["estimated_subtotal"], 150.0)
        self.assertEqual(quote["estimated_discount"], 22.5)
        self.assertEqual(quote["estimated_total_before_shipping"], 127.5)
        self.assertTrue(quote["eligible_for_free_shipping"])

    def test_format_order_status(self):
        self.assertEqual(format_order_status("CONFIRMED"), "Pedido confirmado")
        self.assertEqual(format_order_status("OTHER"), "Estado desconocido")


if __name__ == "__main__":
    unittest.main()
