from odoo import models, fields

class ResPartner(models.Model):
    _inherit = 'res.partner'

    is_petty_cash_holder = fields.Boolean("Is a Petty Cash Holder")
    petty_cash_account_ids = fields.Many2one(
        'account.account',
        string='Petty Cash Accounts',
        domain=[('account_type', 'in', ['asset_cash', 'asset_bank'])]
    )
    cashier_location =fields.Many2one('cashier.location')


class CashierLocation(models.Model):
    _name = 'cashier.location'

    name = fields.Char()
