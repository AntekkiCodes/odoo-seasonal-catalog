from odoo import api, models


class SeasonalCatalogDemo(models.AbstractModel):
    _name = 'seasonal.catalog.demo'
    _description = 'Seasonal catalog demo stock'

    @api.model
    def _load_stock(self):
        """Stock lives in quants, so set it like an inventory count."""
        location = self.env.ref('stock.stock_location_stock')
        quantities = {'demo_apples': 120, 'demo_pumpkins': 6, 'demo_cider': 40}
        for xmlid, quantity in quantities.items():
            template = self.env.ref(f'seasonal_catalog.{xmlid}')
            self.env['stock.quant'].with_context(inventory_mode=True).create({
                'product_id': template.product_variant_id.id,
                'location_id': location.id,
                'inventory_quantity': quantity,
            }).action_apply_inventory()
