import unittest

from src.legacy_report_exporter import export_annual_report, export_quarterly_audit


class TestLegacyReportExporter(unittest.TestCase):
    def setUp(self):
        self.sample_records = [
            {"id": "O1", "category": "books", "region": "EU", "amount": 50.0, "status": "PAID", "quarter": 1},
            {"id": "O2", "category": "books", "region": "EU", "amount": 100.0, "status": "PAID", "quarter": 1},
            {"id": "O3", "category": "tech", "region": "US", "amount": 200.0, "status": "CANCELLED", "quarter": 1},
            {"id": "O4", "category": "tech", "region": "US", "amount": 150.0, "status": "PAID", "quarter": 2},
        ]

    def test_export_annual_csv_grouped_by_category(self):
        output = export_annual_report(
            self.sample_records, "csv", True, "EUR", "en_US", "category", 10.0, 10
        )
        lines = output.splitlines()
        self.assertEqual(lines[0], "key;count;total_EUR")
        self.assertIn("books;2;150.00", lines)
        self.assertIn("tech;1;150.00", lines)

    def test_export_annual_xml_es_locale(self):
        output = export_annual_report(
            self.sample_records, "xml", False, "EUR", "es_ES", "region", 10.0, 10
        )
        self.assertIn('<report currency="EUR">', output)
        self.assertIn('key="EU" count="2" total="150,00"', output)

    def test_export_quarterly_audit_excludes_cancelled(self):
        output = export_quarterly_audit(
            self.sample_records, "csv", True, "EUR", "en_US", 1, False
        )
        self.assertIn("O1;PAID;50.00", output)
        self.assertNotIn("O3;CANCELLED", output)


if __name__ == "__main__":
    unittest.main()
