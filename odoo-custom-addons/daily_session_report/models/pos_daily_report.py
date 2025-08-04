# -*- coding: utf-8 -*-
from odoo import models

class PosDailyReport(models.TransientModel):
    _inherit = 'pos.daily.sales.reports.wizard'

    def generate_report(self):
        data = {
            'date_start': False,
            'date_stop': False,
            'config_ids': self.pos_session_id.config_id.ids,
            'session_ids': self.pos_session_id.ids
        }
        return self.env.ref('custom_pos_daily_report.custom_sale_details_report').report_action([], data=data)