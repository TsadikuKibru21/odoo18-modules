# -*- coding: utf-8 -*-
from odoo import api, fields, models
from odoo.exceptions import UserError


class PosPrescriptionWizard(models.TransientModel):
    _name = 'pos.prescription.wizard'
    _description = 'POS Prescription Wizard'

    order_id = fields.Many2one('pos.order', string="POS Order", required=True)
    order_line_id = fields.Many2one('pos.order.line', string="Order Line", required=True)
    product_id = fields.Many2one('product.product', string="Product", related="order_line_id.product_id", readonly=True)
    attachment = fields.Binary(string="Prescription Document", required=True)
    attachment_name = fields.Char(string="File Name")

    def action_attach_prescription(self):
        
        return {"type": "ir.actions.act_window_close"}
