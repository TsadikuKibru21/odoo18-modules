from itertools import product

from odoo import fields, models, api, _


class SaleOrder(models.Model):
    _inherit = 'sale.order'

    include_service_charge = fields.Boolean(string='Include Service Charge',default=True)
    service_charge = fields.Monetary(
        string='Service Charge',
        compute='_compute_sevices_charge_total',
        store=False
    )
    custom_margin = fields.Float(string="Margin")

    @api.depends('order_line')
    def _compute_sevices_charge_total(self):
        for order in self:
            total_amount = 0
            total_custom_margin = 0
            if order.include_service_charge and order.state == 'draft':
                for line in order.order_line:
                    print("line.custom_margin", line.custom_margin)
                    if not line.product_id.is_services_charge:
                        total_amount += line.price_subtotal
                        total_custom_margin += line.custom_margin * line.price_unit

                # Add new service charge line if applicable
                product_id = self.env['product.product'].search([("is_services_charge", "=", True)], limit=1)
                if product_id and order.id:
                    service_lines = order.order_line.filtered(lambda l: l.product_id.is_services_charge)
                    if not service_lines:
                        self.env['sale.order.line'].create({
                            "order_id": order.id,
                            "product_id": product_id.id,
                            "product_uom_qty": 1,
                            "price_unit": total_amount * (product_id.service_charger_percentage / 100),
                        })
                    else:
                        for line in service_lines:
                            line.price_unit = total_amount * (product_id.service_charger_percentage / 100)

                total_amount = total_amount * (product_id.service_charger_percentage / 100) if product_id else 0

            order.service_charge = total_amount
            order.custom_margin = total_custom_margin

    @api.onchange('include_service_charge')
    def _onchange_sevices_charge_total(self):
        self._compute_sevices_charge_total()


class SaleOrderLine(models.Model):
    _inherit = "sale.order.line"

    custom_margin = fields.Float(string="Margin")

    @api.onchange('product_id')
    def _onchange_product_id_set_margin(self):
        for line in self:
            if line.product_id and line.product_id.product_tmpl_id:
                line.custom_margin = line.product_id.product_tmpl_id.custom_margin

    @api.model
    def create(self, vals):
        if vals.get('product_id'):
            product = self.env['product.product'].browse(vals['product_id'])
            if product.product_tmpl_id:
                vals['custom_margin'] = product.product_tmpl_id.custom_margin
            print('custom_margin', vals['custom_margin'])
        return super(SaleOrderLine, self).create(vals)










