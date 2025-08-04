from odoo import fields, models

class HrEmployee(models.Model):
    _inherit = 'hr.employee'

    pos_host_address = fields.Char(
        string='POS Host Address',
        help='Host address of the POS system (e.g.http://localhost:8545) for fiscal printing.'
    )