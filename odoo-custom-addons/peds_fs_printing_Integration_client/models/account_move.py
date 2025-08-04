from odoo import models, fields, api, _

import logging

_logger = logging.getLogger(__name__)


class AccountMove(models.Model):
    _inherit = 'account.move'

    # Fiscal Fields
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

    def _prepare_invoice_payload(self):
        """Prepare JSON payload for the Print to POS action."""
        self.ensure_one()
        sequence = self._get_transaction_sequence()
        transaction_id = self.fs_transaction_id or sequence.get_next_char(sequence.number_next_actual)
        
        # Determine if it's a cash or credit sale
        paid_via = "Credit"  # Default to credit
        payment_type = "Credit"  # Default to credit

        if self.invoice_payment_term_id:  # Updated to use invoice_payment_term_id
            payment_term_lines = self.invoice_payment_term_id.line_ids
            payment_term_name = self.invoice_payment_term_id.name or ""
            # Log payment term details for debugging
            line_days = [line.days for line in payment_term_lines]
            # Check for custom 'months' field if it exists
            line_months = [getattr(line, 'months', 0) for line in payment_term_lines] if payment_term_lines and hasattr(payment_term_lines[0], 'months') else [0] * len(payment_term_lines)
            _logger.info("Payment term analysis for %s: Name: %s, Days: %s, Months: %s", 
                        self.name, payment_term_name, line_days, line_months)

            # If any line has days > 0 or months > 0, it's a credit sale
            if any(line.days > 0 for line in payment_term_lines) or any(getattr(line, 'months', 0) > 0 for line in payment_term_lines):
                paid_via = "Credit"
                payment_type = "Credit"
            else:
                # All lines have 0 days and 0 months, assume cash
                paid_via = "Cash"
                payment_type = "Cash"
                # Override if name implies credit (e.g., "2 Month Cash")
                if "month" in payment_term_name.lower() or "credit" in payment_term_name.lower():
                    paid_via = "Credit"
                    payment_type = "Credit"
        else:
            # No payment term; analyze due date
            if not self.invoice_date_due or self.invoice_date_due == self.invoice_date:
                paid_via = "Cash"
                payment_type = "Cash"
            else:
                paid_via = "Credit"
                payment_type = "Credit"

        _logger.info("Final payment analysis for invoice %s: Payment Term: %s, Due Date: %s, PaidVia: %s, PaymentType: %s",
                    self.name, self.invoice_payment_term_id.name if self.invoice_payment_term_id else "None",
                    self.invoice_date_due, paid_via, payment_type)

        return {
            "TenantId": "LH Investment 1",
            "ThirdPartyID": "Odoo",
            "TransactionID": str(transaction_id),
            "ReferenceNumber": self.name,  
            "PaymentType": payment_type,
            "PaidVia": paid_via,
            "PaymentReferenceNumber": self.payment_reference,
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
        """Update fiscal fields with data from the API response."""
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
        """Trigger client-side POS print action."""
        self.ensure_one()
        if self.fs_number and self.fs_number != 'N/A':
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': _('Already Printed'),
                    'message': _(f'This invoice has already been printed to POS with FS Number: {self.fs_number}'),
                    'type': 'warning',
                }
            }
        _logger.info("Triggering fiscal_printer_print for invoice %s (ID: %s)", self.name, self.id)
        return {
            'type': 'ir.actions.client',
            'tag': 'fiscal_printer_print',
            'params': {'invoice_id': self.id}
        }

    def action_cancel_fiscal(self):
        """Trigger client-side cancel action."""
        self.ensure_one()
        return {
            'type': 'ir.actions.client',
            'tag': 'fiscal_printer_cancel',
            'params': {'invoice_id': self.id, 'transaction_id': self.fs_transaction_id or self.name}
        }

    def action_get_fs_info(self):
        """Trigger client-side get info action."""
        self.ensure_one()
        return {
            'type': 'ir.actions.client',
            'tag': 'fiscal_printer_info',
            'params': {'invoice_id': self.id, 'transaction_id': self.fs_transaction_id or self.name}
        }