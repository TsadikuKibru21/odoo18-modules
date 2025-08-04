# -*- coding: utf-8 -*-
from odoo import fields, models

class ResConfigSettings(models.TransientModel):
    _inherit = 'res.config.settings'

    fiscal_printer_api_key = fields.Char(
        string="Fiscal Printer API Key",
        help="API Key for the fiscal printer service",
        config_parameter='fiscal_printer.api_key'
    )
    fiscal_printer_machine_id = fields.Char(
        string="Fiscal Printer Machine ID",
        help="Machine ID of the fiscal printer",
        config_parameter='fiscal_printer.machine_id'
    )
    fiscal_printer_host_address = fields.Char(
        string="Fiscal Printer Host Address",
        help="Host address of the POS fiscal printer (e.g., http://localhost:8080)",
        config_parameter='fiscal_printer.host_address'
    )