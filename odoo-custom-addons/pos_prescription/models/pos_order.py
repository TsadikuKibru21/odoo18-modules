from odoo import models,fields,api,_
from odoo.exceptions import UserError, ValidationError

# -*- coding: utf-8 -*-

import logging

_logger=logging.getLogger(__name__)

class IrAttachment(models.Model):
    _inherit="ir.attachment"
    pos_ref=fields.Char()

class PosOrder(models.Model):
    _inherit = 'pos.order'

    @api.model
    def create(self, vals):
     
        order = super(PosOrder, self).create(vals)

        pos_ref = vals.get("pos_reference") or order.pos_reference

        # Find buffered prescriptions for this pos_reference
        buffers = self.env['ir.attachment'].sudo().search([
            ('pos_ref', '=', pos_ref)
        ])
        if buffers:
            for buf in buffers:
                buf.res_id=order.id
        return order

    @api.model
    def attach_prescription_from_pos(self, pos_reference, product_id, filename, base64_data, order_backend_id=False):
     
       
        attachment = self.env["ir.attachment"].sudo().create({
            "name": filename,
            "datas": base64_data,
            "res_model": "pos.order",
            'pos_ref':pos_reference,
        })
        
        
        return True  

    


class PosOrderLine(models.Model):
    _inherit = 'pos.order.line'

   
    prescription_required = fields.Boolean(
        string="Prescription Required",
        related="product_id.is_prescription_required",
        store=True,
        readonly=True,
        
    )
