from odoo import http
from odoo.http import request

class FiscalPrinterController(http.Controller):

    @http.route('/fiscal_printer/get_invoice_data', type='json', auth='user')
    def get_invoice_data(self, invoice_id):
        """Return invoice payload and POS host address for client-side use."""
        invoice = request.env['account.move'].browse(int(invoice_id)).sudo()
        if not invoice.exists():
            return {'error': 'Invoice not found'}
        return {
            'payload': invoice._prepare_invoice_payload(),
        }

    @http.route('/fiscal_printer/update_fs_fields', type='json', auth='user')
    def update_fs_fields(self, invoice_id, response_content, transaction_id):
        """Update fiscal fields on the invoice based on client-side response."""
        invoice = request.env['account.move'].browse(int(invoice_id)).sudo()
        if not invoice.exists():
            return {'error': 'Invoice not found'}
        invoice._update_fs_fields(response_content, transaction_id)
        return {'success': True}

    @http.route('/fiscal_printer/set_transaction_id', type='json', auth='user')
    def set_transaction_id(self, invoice_id, transaction_id):
        """Set transaction ID on failure."""
        invoice = request.env['account.move'].browse(int(invoice_id)).sudo()
        if invoice.exists() and transaction_id:
            invoice.write({'fs_transaction_id': transaction_id})
        return {'success': True}

    @http.route('/fiscal_printer/increment_sequence', type='json', auth='user')
    def increment_sequence(self):
        """Increment the FS transaction sequence."""
        sequence = request.env['ir.sequence'].search([('code', '=', 'account.move.fs.transaction')], limit=1)
        if not sequence:
            sequence = request.env['ir.sequence'].create({
                'name': 'FS Transaction Sequence',
                'code': 'account.move.fs.transaction',
                'prefix': 'FST',
                'padding': 6,
                'company_id': request.env.company.id,
            })
        sequence.next_by_id()
        return {'success': True}

    @http.route('/fiscal_printer/get_config', type='json', auth='user')
    def get_config(self):
        get_param = request.env['ir.config_parameter'].sudo().get_param
        print("***********************************8 inside the get config")
        config = {
                'api_key': get_param('fiscal_printer.api_key', default=''),
                'machine_id': get_param('fiscal_printer.machine_id', default=''),
                'host_address': get_param('fiscal_printer.host_address', default=''),
            }
        return config
