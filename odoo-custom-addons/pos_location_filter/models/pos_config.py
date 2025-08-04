from odoo import fields, models
from odoo.osv import expression

class PosConfig(models.Model):
    _inherit = 'pos.config'

    stock_location_id = fields.Many2one(
        'stock.location',
        string='Stock Location',
        domain="[('usage', '=', 'internal')]",
        help="Only products available in this stock location will be loaded in the POS session."
    )
    def _get_available_product_domain(self):
        """Extend the POS product loading domain to only include products that:
           - are available in the selected stock_location_id (have qty > 0 there or in its children), or
           - are services (always allowed)
        """
        self.ensure_one()
        domain = super()._get_available_product_domain()
   
        if self.stock_location_id:
            # Get products that actually have stock on the selected location (or its children)
            # You can switch 'available_quantity' to 'quantity' depending on the behavior you want.
            quants = self.env['stock.quant'].read_group(
                [
                    ('location_id', '=', self.stock_location_id.id),
                    ('available_quantity', '>', 0),
                ],
                ['product_id'],
                ['product_id'],
            )
          
            product_ids = [q['product_id'][0] for q in quants]
            # Services should still be loadable even with no stock
            location_domain = [('id', 'in', product_ids)]
            service_domain = [('type', '=', 'service')]
           
            # domain AND ( service OR location_domain )
            domain = expression.AND([
                domain,
                expression.OR([service_domain, location_domain]),
            ])

        return domain


class ResConfigSettings(models.TransientModel):
    _inherit = 'res.config.settings'

    stock_location_id = fields.Many2one(
        'stock.location', string='Stock Location',
        domain=[('usage', '=', 'internal')], related="pos_config_id.stock_location_id",readonly=False)


class pos_order(models.Model):
    _inherit = 'pos.order'

    location_id = fields.Many2one(
        comodel_name='stock.location',
        related='config_id.stock_location_id',
        string="Location", store=True,
        readonly=True,
    )