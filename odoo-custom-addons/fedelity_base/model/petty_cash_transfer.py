from odoo import models, fields, api, _
from odoo.exceptions import ValidationError, UserError

class PettyCashTransfer(models.Model):
    _name = 'petty.cash.transfer'
    _description = 'Petty Cash Transfer'
    _inherit = ['mail.thread', 'mail.activity.mixin']  # 💬 Enables chatter + activities
    _order = 'id desc'

    name = fields.Char(string="Reference")
    sender_id = fields.Many2one('res.partner', string="Sender", required=True, domain="[('is_petty_cash_holder', '=', True)]", default=lambda self: self.env.user.partner_id.id)
    receiver_id = fields.Many2one('res.partner', string="Receiver", required=True, domain="[('is_petty_cash_holder', '=', True)]")
    amount = fields.Monetary(string="Amount", required=True)
    currency_id = fields.Many2one('res.currency', default=lambda self: self.env.company.currency_id.id)
    state = fields.Selection([
        ('draft', 'Draft'),
        ('requested', 'Requested'),
        ('done', 'Done')
    ], default='draft')
    journal_id = fields.Many2one('account.journal', string='Journal', required=False, domain=[('type', '=', 'cash')])
    move_id = fields.Many2one('account.move', string='Journal Item')
    date = fields.Date(
        string='Date', default=fields.Date.context_today
    )


    def action_request_transfer(self):
        self.write({'state': 'requested'})
        jorunal_id = self.env['account.journal'].search([("is_cash_transfer", "=", True)], limit=1)
        if not jorunal_id:
            raise ValidationError(_('Please set journal for cash transfer.'))
        self.journal_id = jorunal_id.id

    def action_reset_draft(self):
        self.write({'state': 'draft'})

    def action_receive_transfer(self):
        for rec in self:
            sender_account = rec.sender_id.petty_cash_account_ids
            receiver_account = rec.receiver_id.petty_cash_account_ids

            if not sender_account or not receiver_account:
                raise UserError("Both sender and receiver must have a petty cash account.")
            if not self.env.user.partner_id.id == self.receiver_id.id:
                raise UserError(_("Only %s can accept the cash.",str(self.receiver_id.user_id.name)))
            move = self.env['account.move'].sudo().create({
                'ref': f"Petty Cash Transfer: {rec.name}",
                'journal_id': rec.journal_id.id,
                'date': fields.Date.today(),
                'line_ids': [
                    (0, 0, {
                        'account_id': receiver_account.id,
                        'partner_id': rec.receiver_id.id,
                        'name': 'Petty Cash Received',
                        'debit': rec.amount,
                        'credit': 0.0,
                    }),
                    (0, 0, {
                        'account_id': sender_account.id,
                        'partner_id': rec.sender_id.id,
                        'name': 'Petty Cash Sent',
                        'debit': 0.0,
                        'credit': rec.amount,
                    }),
                ]
            })
            move.sudo().action_post()
            rec.move_id = move.id
            rec.write({'state': 'done'})
