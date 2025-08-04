import typing

from odoo import models, fields, api
from odoo.api import ValuesType


class ProductPriceTree(models.Model):
    _name = "product.price.tree"
    _description = "Product Price Tree"

    product_id = fields.Many2one('product.product', string="Product", required=True)
    buying_price = fields.Float(string="Buying Price",  store=True)
    selling_price = fields.Float(string="Selling Price", store=True)
    price_update_date = fields.Datetime(string="Price Update date",default=fields.Datetime.now,store=True)
    qty = fields.Float(string="Qty On Hand", compute="_compute_qty", store=True)
    margin = fields.Float(string="Margin (%)", compute="_compute_margin", store=True)
    last_price = fields.Float(string="Last Buying Price",  store=True)
    gain_loss = fields.Float(string="Product Gain/Loss", store=True)  # You can define logic later
    gain_loss_per = fields.Char(string="Product Gain/Loss percentage", store=True)  # You can define logic later

    @api.depends('product_id')
    def _compute_qty(self):
        for rec in self:
            rec.qty = rec.product_id.qty_available if rec.product_id else 0.0

    @api.depends('selling_price', 'buying_price')
    def _compute_margin(self):
        for rec in self:
            if rec.buying_price:
                rec.margin = (rec.selling_price - rec.buying_price) / rec.buying_price * 100
                rec.gain_loss = rec.buying_price - rec.last_price
                rec.gain_loss_per = str(rec.gain_loss/100)
            else:
                rec.margin = 0.0

    def update_prices(self):
        tree = self.env['product.price.tree'].search([])
        for record in tree:
            tree_2 = self.env['product.price.tree.history'].search(
                [('tree_id', '=', record.id)],
                order='id desc',
                limit=1
            )
            record.product_id.list_price =  record.selling_price
            record.product_id.product_tmpl_id.custom_buying_price =  record.buying_price
            record.product_id.product_tmpl_id.custom_margin =  record.margin
            record.last_price = tree_2.buying_price
            self.env['product.price.tree.history'].create({
                    'tree_id': record.id,
                    'product_id': record.product_id.id,
                    'buying_price': record.buying_price,
                    'selling_price': record.selling_price,
                    'price_update_date': fields.Datetime.now(),
                    'qty': record.qty
                })



    def action_view_history(self):
        self.ensure_one()
        return {
            'name': 'History',
            'type': 'ir.actions.act_window',
            'view_mode': 'list',
            'res_model': 'product.price.tree.history',
            'domain': [('tree_id', '=', self.id)],
            'context': {'default_tree_id': self.id},
            'target': 'current',
        }


class ProductPriceTreeHistory(models.Model):
    _name = "product.price.tree.history"
    _description = "Product Price Tree History"

    tree_id = fields.Many2one('product.price.tree', string="Tree", required=True)
    product_id = fields.Many2one('product.product', string="Tree", required=True)
    price_update_date = fields.Datetime(string="Price Update date", store=True)
    qty = fields.Float(string="Product Created On",  store=True)
    buying_price = fields.Float(string="Buying Price",  store=True)
    selling_price = fields.Float(string="Selling Price", store=True)



