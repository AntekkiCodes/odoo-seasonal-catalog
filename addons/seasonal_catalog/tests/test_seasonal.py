from datetime import date, timedelta
from unittest.mock import patch

from odoo import fields
from odoo.exceptions import AccessError
from odoo.tests import TransactionCase, tagged


@tagged('post_install', '-at_install')
class TestSeasonal(TransactionCase):

    def setUp(self):
        super().setUp()
        self.product = self.env['product.template'].create({
            'name': 'Test apple', 'type': 'consu', 'is_storable': True,
        })

    def _in_season_on(self, day):
        with patch.object(fields.Date, 'context_today', return_value=day):
            self.product.invalidate_recordset(['is_in_season'])
            return self.product.is_in_season

    def _set_stock(self, quantity):
        self.env['stock.quant'].with_context(inventory_mode=True).create({
            'product_id': self.product.product_variant_id.id,
            'location_id': self.env.ref('stock.stock_location_stock').id,
            'inventory_quantity': quantity,
        }).action_apply_inventory()
        self.product.invalidate_recordset()

    def test_season_within_one_year(self):
        self.product.write({'in_season_start': '6', 'in_season_end': '7'})
        self.assertTrue(self._in_season_on(date(2027, 6, 1)))
        self.assertFalse(self._in_season_on(date(2027, 8, 1)))

    def test_season_wraps_over_new_year(self):
        self.product.write({'in_season_start': '10', 'in_season_end': '2'})
        self.assertTrue(self._in_season_on(date(2026, 12, 15)))
        self.assertTrue(self._in_season_on(date(2027, 1, 15)))
        self.assertFalse(self._in_season_on(date(2027, 5, 15)))

    def test_new_flag(self):
        today = fields.Date.context_today(self.product)
        self.product.new_until = today - timedelta(days=1)
        self.assertFalse(self.product.is_new)
        self.product.action_mark_new()
        self.assertTrue(self.product.is_new)
        found = self.env['product.template'].search([('is_new', '=', True)])
        self.assertIn(self.product, found)
        self.product.action_clear_new()
        self.assertFalse(self.product.is_new)

    def test_stock_status(self):
        self.assertEqual(self.product.stock_status, 'out')
        self._set_stock(10)
        self.assertEqual(self.product.stock_status, 'low')
        self._set_stock(11)
        self.assertEqual(self.product.stock_status, 'in')

    def test_wizard_sets_season_for_manager_only(self):
        Wizard = self.env['seasonal.set.season'].with_context(
            active_ids=self.product.ids)
        values = {'in_season_start': '9', 'in_season_end': '11'}
        Wizard.with_user(self.env.ref('base.user_admin')).create(values).action_apply()
        self.assertEqual(self.product.in_season_start, '9')

        employee = self.env['res.users'].create({
            'name': 'Plain employee', 'login': 'plain',
            'groups_id': [(6, 0, [self.env.ref('base.group_user').id])],
        })
        with self.assertRaises(AccessError):
            Wizard.with_user(employee).create(values)
