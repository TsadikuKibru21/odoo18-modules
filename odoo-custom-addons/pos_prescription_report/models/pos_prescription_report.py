from odoo import fields, models, api

class PosPrescriptionReport(models.Model):
    _name = 'pos.prescription.report'
    _description = 'POS Prescription Report'

    start_date = fields.Date(string='Start Date')
    end_date = fields.Date(string='End Date')
    pos_session_ids = fields.Many2many('pos.session', string='POS Sessions')
    pos_order_ids = fields.Many2many('pos.order', string='POS Orders')
    product_ids = fields.Many2many('product.product', string='Products',domain="[('is_prescription_required','=',True)]")
    report_line_ids = fields.One2many('pos.prescription.report.line', 'report_id', string='Report Lines')
    report_line_count = fields.Integer(string='Report Lines Count', compute='_compute_report_line_count')

    @api.depends('report_line_ids')
    def _compute_report_line_count(self):
        for report in self:
            report.report_line_count = len(report.report_line_ids)
    def action_view_report_lines(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Generated Report',
            'res_model': 'pos.prescription.report.line',
            'view_mode': 'list',
            'views': [(self.env.ref('pos_prescription_report.view_pos_prescription_report_line_list').id, 'list')],
            'domain': [('report_id', '=', self.id)],
            'context': {'search_default_by_pos_session': 1}
        }

    def get_report_data(self):
        self.report_line_ids.unlink() 
        domain = [('product_id.is_prescription_required', '=', True)]
        
        if self.start_date and self.end_date:
            domain += [('order_id.date_order', '>=', self.start_date),
                       ('order_id.date_order', '<=', self.end_date)]
        if self.pos_session_ids:
            domain += [('order_id.session_id', 'in', self.pos_session_ids.ids)]
        if self.pos_order_ids:
            domain += [('order_id', 'in', self.pos_order_ids.ids)]
        if self.product_ids:
            domain += [('product_id', 'in', self.product_ids.ids)]

        order_lines = self.env['pos.order.line'].search(domain)
        for line in order_lines:
            order = line.order_id
            session = order.session_id
            tax_amount = sum(t.amount for t in line.tax_ids_after_fiscal_position) * line.qty if line.tax_ids_after_fiscal_position else 0

            self.env['pos.prescription.report.line'].create({
                'report_id':self.id,
                'pos_session': session.id,
                'pos_order': order.id,
                'date': order.date_order,
                'product': line.product_id.id,
                'qty': line.qty,
                'price': line.price_unit,
                'tax': tax_amount,
                'total_amount': line.price_subtotal_incl,
            })
        return {
            'type': 'ir.actions.act_window',
            'res_model': 'pos.prescription.report.line',
            'view_mode': 'list',
            'views': [(self.env.ref('pos_prescription_report.view_pos_prescription_report_line_list').id, 'list')],
            'domain': [('report_id', '=', self.id)],
            'context': {'search_default_by_pos_session': 1}
        }

