from odoo import fields, models

from ..models.product_template import MONTHS


class SetSeason(models.TransientModel):
    _name = 'seasonal.set.season'
    _description = 'Set season on products'

    in_season_start = fields.Selection(MONTHS, string='In Season Start', required=True)
    in_season_end = fields.Selection(MONTHS, string='In Season End', required=True)

    def action_apply(self):
        products = self.env['product.template'].browse(
            self.env.context.get('active_ids'))
        products.write({
            'in_season_start': self.in_season_start,
            'in_season_end': self.in_season_end,
        })
        return {'type': 'ir.actions.act_window_close'}
