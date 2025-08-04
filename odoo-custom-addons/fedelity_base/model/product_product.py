from odoo import models, fields, api
from odoo.exceptions import ValidationError


class ProductTemplate(models.Model):
    _inherit = 'product.template'

    custom_buying_price = fields.Float(string="Buying Price")
    custom_margin = fields.Float(string="Margin")

class ProductProduct(models.Model):
    _inherit = 'product.product'

    service_charger_percentage = fields.Float(
        default=0.0,
    )

    is_services_charge = fields.Boolean()
    custom_buying_price = fields.Float(related='product_tmpl_id.custom_buying_price', store=True)




class StockPickingType(models.Model):
    _inherit = 'stock.picking.type'

    cashier_location = fields.Many2one(
        'cashier.location',
        string='Cashier Location'
    )

class StockPicking(models.Model):
    _inherit = 'stock.picking'

    @api.model
    def create(self, vals):
        stock_picking = super(StockPicking, self).create(vals)
        user = self.env.context.get('uid')
        real_user = self.env['res.users'].browse(user)
        cashier_loc = real_user.partner_id.cashier_location
        if stock_picking.picking_type_id:
            new_picking_type = self.env['stock.picking.type'].search([
                            ('cashier_location', '=', cashier_loc.id),('code','=',stock_picking.picking_type_id.code)
                        ], limit=1)
            if new_picking_type:
                stock_picking.picking_type_id = new_picking_type.id
                stock_picking.location_dest_id = stock_picking.picking_type_id.default_location_dest_id.id

        return stock_picking

class StockMoveLine(models.Model):
    _inherit = 'stock.move.line'

    @api.model
    def create(self, vals):
        stock_line = super(StockMoveLine, self).create(vals)
        print("stock_line", stock_line.picking_id)
        if stock_line.picking_id.picking_type_id.code == 'incoming':
            stock_line.location_dest_id = stock_line.picking_id.picking_type_id.default_location_dest_id.id
            stock_line.move_id.location_dest_id = stock_line.picking_id.picking_type_id.default_location_dest_id.id
        if stock_line.picking_id.picking_type_id.code == 'outgoing':
            stock_line.location_id = stock_line.picking_id.picking_type_id.default_location_src_id.id
            stock_line.move_id.location_id = stock_line.picking_id.picking_type_id.default_location_src_id.id

        return stock_line


class AccountJournal(models.Model):
    _inherit = 'account.journal'

    is_cash_transfer = fields.Boolean("Cash Transfer Journal")