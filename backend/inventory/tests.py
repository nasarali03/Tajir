from decimal import Decimal

from django.test import TestCase

from inventory.models import Product


class ProductUnitTypeTests(TestCase):
    def test_only_pack_and_carton_unit_types_are_supported(self):
        choices = dict(Product.UNIT_CHOICES)

        self.assertEqual(set(choices.keys()), {'pack', 'carton'})
        self.assertEqual(Product._meta.get_field('unit_type').default, 'pack')


class ProductStockSemanticsTests(TestCase):
    def test_stock_and_low_stock_threshold_are_defined_in_cartons(self):
        stock_field = Product._meta.get_field('stock_quantity')
        threshold_field = Product._meta.get_field('low_stock_threshold')

        self.assertIn('carton', stock_field.help_text.lower())
        self.assertIn('carton', threshold_field.help_text.lower())

    def test_pack_sales_are_converted_to_whole_cartons_for_stock_deduction(self):
        product = Product(
            name='Sample Product',
            units_per_pack=1,
            packs_per_carton=10,
            buy_price=Decimal('5.00'),
            sell_price=Decimal('6.00'),
            stock_quantity=3,
        )

        self.assertEqual(product.get_cartons_needed_for_sale(1, 'pack'), 1)
        self.assertEqual(product.get_cartons_needed_for_sale(10, 'pack'), 1)
        self.assertEqual(product.get_cartons_needed_for_sale(11, 'pack'), 2)
        self.assertEqual(product.get_cartons_needed_for_sale(20, 'pack'), 2)
        self.assertEqual(product.get_cartons_needed_for_sale(2, 'carton'), 2)
        self.assertEqual(product.get_cartons_needed_for_sale(3, 'single'), 1)
