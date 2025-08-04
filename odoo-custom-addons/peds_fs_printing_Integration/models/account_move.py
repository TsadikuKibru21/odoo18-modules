import requests
from odoo import models, fields, api, _
from odoo.exceptions import UserError
import json

class AccountMove(models.Model):
    _inherit = 'account.move'

    # FS Tab Fields
    fs_number = fields.Char(string='FS Number', readonly=True, help='Fiscal Invoice Number from POS')
    fs_timestamp = fields.Datetime(string='Timestamp', readonly=True, help='Timestamp of fiscal printing')
    fs_current_user = fields.Char(string='Current User', readonly=True, help='User who performed the action')
    fs_customer_name = fields.Char(string='Customer Name', readonly=True, help='Customer name from invoice')
    fs_machine_id = fields.Char(string='Machine ID', readonly=True, help='Fiscal printer machine ID')
    fs_ej_number = fields.Char(string='EJ Number', readonly=True, help='Electronic Journal Number')
    fs_transaction_id = fields.Char(string='FS Transaction ID', readonly=True, help='Sequential Transaction ID')

    @api.model
    def _get_transaction_sequence(self):
        """Get or create the transaction sequence."""
        sequence = self.env['ir.sequence'].search([('code', '=', 'account.move.fs.transaction')], limit=1)
        if not sequence:
            sequence = self.env['ir.sequence'].create({
                'name': 'FS Transaction Sequence',
                'code': 'account.move.fs.transaction',
                'prefix': 'FST',
                'padding': 6,
                'company_id': self.env.company.id,
            })
        return sequence

    def _get_pos_host_address(self):
        """Retrieve the POS host address from the employee linked to the current user."""
        employee = self.env['hr.employee'].search([('user_id', '=', self.env.user.id)], limit=1)
        if not employee or not employee.pos_host_address:
            raise UserError(_('No POS host address configured for your employee record. Please set it in HR > Employees.'))
        return employee.pos_host_address.rstrip('/')

    def _prepare_invoice_payload(self):
        """Prepare JSON payload for the Print to POS action."""
        self.ensure_one()
        # Get current sequence number without incrementing
        sequence = self._get_transaction_sequence()
        transaction_id = self.fs_transaction_id or sequence.get_next_char(sequence.number_next_actual)
        
        return {
            "TenantId": "LH Investment 1",
            "ThirdPartyID": "Odoo",
            "TransactionID": str(transaction_id),
            "ReferenceNumber": self.name,
            "PaidVia": "Credit",
            "PaymentType": "Credit",
            "PaymentReferenceNumber": self.name,
            "BuyerName": self.partner_id.name or "Unknown",
            "BuyerTaxIdNumber": self.partner_id.vat or "",
            "AddOnType": False,
            "AddOnValue": 0,
            "DiscountType": "fixed",
            "DiscountValue": 0,
            "UserName": self.env.user.name,
            "HeaderMemo": "",
            "FooterMemo": "",
            "TimeStamp": str(self.create_date.strftime('%Y-%m-%d %H:%M:%S')),
            "LineItem": [
                {
                    "ItemTransactionId": str(line.id),
                    "LineIndex": str(index + 1),
                    "ItemID": line.product_id.default_code or f"PROD{line.id}",
                    "ItemShortName": line.product_id.name or line.name,
                    "ItemDescription": line.name,
                    "UnitName": line.product_uom_id.name or "Unit",
                    "Quantity": line.quantity,
                    "UnitPrice": line.price_unit,
                    "TaxRate": line.tax_ids[0].amount if line.tax_ids else 0,
                    "AddOnType": "fixed",
                    "AddOnValue": 0,
                    "DiscountType": "fixed",
                    "DiscountValue": 0
                } for index, line in enumerate(self.invoice_line_ids)
            ]
        }

    def _update_fs_fields(self, response_content, transaction_id):
        """Update FS fields with data from API response."""
        self.ensure_one()
        self.write({
            'fs_number': response_content.get('FSInvoiceNumber', 'N/A'),
            'fs_timestamp': response_content.get('TimeStamp', False),
            'fs_current_user': self.env.user.name,
            'fs_customer_name': self.partner_id.name or "Unknown",
            'fs_machine_id': response_content.get('FPMachineID', 'N/A'),
            'fs_ej_number': response_content.get('EJNumber', 'N/A'),
            'fs_transaction_id': transaction_id,
        })

    def action_print_to_pos(self):
        """Handle the Print to POS button action."""
        self.ensure_one()
        
        # Check if invoice is already printed
        if self.fs_number and self.fs_number != 'N/A':
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': 'Already Printed',
                    'message': f'This invoice has already been printed to POS with FS Number: {self.fs_number}',
                    'type': 'warning',
                }
            }

        host_address = self._get_pos_host_address()
        url = f"{host_address}/pedsfpsrv/api/SalesInvoice/PrintInvoice"
        headers = {'Content-Type': 'application/json', 'ApiKey': 'a00d2fb00aa04fa7a4e9966c6f955b40'}
        payload = self._prepare_invoice_payload()
        transaction_id = payload['TransactionID']

        try:
            response = requests.post(url, json=payload, headers=headers, params={'printCopy': 'false'})
            response.raise_for_status()
            result = response.json()
            
            if result.get('Success') == 'true':
                # Only increment sequence on success
                sequence = self._get_transaction_sequence()
                sequence.next_by_id()  # Increment the sequence
                self._update_fs_fields(result.get('Content', {}), transaction_id)
                message = result.get('ShortMessage', 'Invoice printed to POS successfully!')
                message_type = 'success'
            else:
                # Keep current transaction ID on failure
                self.write({'fs_transaction_id': transaction_id})
                message = result.get('ShortMessage', 'Failed to print invoice to POS.')
                message_type = 'warning'
                
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': 'POS Print Result',
                    'message': message,
                    'type': message_type,
                }
            }
        except requests.RequestException as e:
            # Store the transaction ID even on exception
            self.write({'fs_transaction_id': transaction_id})
            raise UserError(_('Error communicating with POS: %s') % str(e))

    def action_cancel_fiscal(self):
        """Handle the Cancel button action."""
        self.ensure_one()
        host_address = self._get_pos_host_address()
        url = f"{host_address}/pedsfpsrv/api/SalesInvoice/cancelfstransaction"
        headers = {'Content-Type': 'application/json', 'ApiKey': '599d5f777c9b4968aec9594836717bd0'}
        payload = {
            "ThirdPartyID": "Odoo",
            "TenantId": "DefaultTenant",
            "TransactionID": self.fs_transaction_id or self.name,
        }

        try:
            response = requests.get(url, json=payload, headers=headers)
            response.raise_for_status()
            result = response.json()
            message = result.get('Cancelation Result Message', 'Fiscal transaction canceled successfully.')
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': 'Cancellation Result',
                    'message': message,
                    'type': 'info',
                }
            }
        except requests.RequestException as e:
            raise UserError(_('Error canceling fiscal transaction: %s') % str(e))

    def action_get_fs_info(self):
        """Handle the Get FS Info button action."""
        self.ensure_one()
        host_address = self._get_pos_host_address()
        url = f"{host_address}/pedsfpsrv/api/SalesInvoice/getinvoiceprintstatus"
        headers = {'Content-Type': 'application/json', 'ApiKey': '599d5f777c9b4968aec9594836717bd0'}
        payload = {
            "ThirdPartyID": "Odoo",
            "TenantId": "DefaultTenant",
            "TransactionID": self.fs_transaction_id or self.name,
        }
        try:
            response = requests.get(url, json=payload, headers=headers)
            response.raise_for_status()
            result = response.json()
            if result.get('Success') == 'true':
                content = result.get('Content', {})
                self._update_fs_fields(content, self.fs_transaction_id or self.name)
                message = (
                    f"FS Invoice Number: {content.get('FSInvoiceNumber', 'N/A')}\n"
                    f"Machine ID: {content.get('FPMachineID', 'N/A')}\n"
                    f"EJ Number: {content.get('EJNumber', 'N/A')}\n"
                    f"Timestamp: {content.get('TimeStamp', 'N/A')}"
                )
                message_type = 'info'
            else:
                message = result.get('ShortMessage', 'Invoice not found or not printed.')
                message_type = 'warning'
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': 'Fiscal Status Info',
                    'message': message,
                    'type': message_type,
                }
            }
        except requests.RequestException as e:
            raise UserError(_('Error retrieving fiscal status: %s') % str(e))