from datetime import timedelta

from odoo import api, fields, models

MONTHS = [
    ('1', 'January'), ('2', 'February'), ('3', 'March'), ('4', 'April'),
    ('5', 'May'), ('6', 'June'), ('7', 'July'), ('8', 'August'),
    ('9', 'September'), ('10', 'October'), ('11', 'November'), ('12', 'December'),
]
NEW_DAYS = 30
LOW_STOCK = 10


class ProductTemplate(models.Model):
    _inherit = 'product.template'

    new_until = fields.Date()
    is_new = fields.Boolean(
        string='New', compute='_compute_is_new', search='_search_is_new')

    in_season_start = fields.Selection(
        MONTHS, string='In Season Start',
        help='First month in which the product is in season.')
    in_season_end = fields.Selection(
        MONTHS, string='In Season End',
        help='Last month in which the product is in season. '
             'It can be earlier than the start, e.g. October to February.')
    is_in_season = fields.Boolean(
        string='In Season', compute='_compute_is_in_season',
        search='_search_is_in_season')

    stock_status = fields.Selection(
        [('in', 'In stock'), ('low', 'Low stock'), ('out', 'Out of stock')],
        compute='_compute_stock_status', compute_sudo=True)

    @api.depends('new_until')
    def _compute_is_new(self):
        today = fields.Date.context_today(self)
        for product in self:
            product.is_new = bool(product.new_until) and product.new_until >= today

    def _search_is_new(self, operator, value):
        today = fields.Date.context_today(self)
        want_new = (operator == '=') == bool(value)
        if want_new:
            return [('new_until', '>=', today)]
        return ['|', ('new_until', '=', False), ('new_until', '<', today)]

    @api.depends('in_season_start', 'in_season_end')
    def _compute_is_in_season(self):
        month = fields.Date.context_today(self).month
        for product in self:
            if not (product.in_season_start and product.in_season_end):
                product.is_in_season = False
                continue
            start = int(product.in_season_start)
            end = int(product.in_season_end)
            if start <= end:
                product.is_in_season = start <= month <= end
            else:  # the season wraps over New Year
                product.is_in_season = month >= start or month <= end

    def _search_is_in_season(self, operator, value):
        # A domain cannot compare two fields, so filter in Python.
        dated = self.search([
            ('in_season_start', '!=', False), ('in_season_end', '!=', False)])
        ids = dated.filtered('is_in_season').ids
        want_in_season = (operator == '=') == bool(value)
        return [('id', 'in' if want_in_season else 'not in', ids)]

    @api.depends('is_storable', 'qty_available')
    def _compute_stock_status(self):
        for product in self:
            if not product.is_storable:
                product.stock_status = False
            elif product.qty_available <= 0:
                product.stock_status = 'out'
            elif product.qty_available <= LOW_STOCK:
                product.stock_status = 'low'
            else:
                product.stock_status = 'in'

    def action_mark_new(self):
        today = fields.Date.context_today(self)
        self.write({'new_until': today + timedelta(days=NEW_DAYS)})

    def action_clear_new(self):
        self.write({'new_until': False})
