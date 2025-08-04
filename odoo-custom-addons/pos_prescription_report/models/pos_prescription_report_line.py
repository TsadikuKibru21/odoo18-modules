from odoo import fields, models

class PosPrescriptionReportLine(models.Model):
    _name = 'pos.prescription.report.line'
    _description = 'POS Prescription Report Line'

    report_id = fields.Many2one('pos.prescription.report', string='Report')
    pos_session = fields.Many2one('pos.session',string='POS Session')
    pos_order = fields.Many2one('pos.order',string='POS Order')
    date = fields.Datetime(string='Date')
    product = fields.Many2one('product.product',string="Product")
    qty = fields.Float(string='Quantity')
    price = fields.Float(string='Price')
    tax = fields.Float(string='Tax')
    total_amount = fields.Float(string='Total Amount')