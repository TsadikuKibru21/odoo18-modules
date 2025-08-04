
from odoo import api, models, _
import logging

_logger = logging.getLogger(__name__)

class ReportSaleDetails(models.AbstractModel):
    _inherit = 'report.point_of_sale.report_saledetails'

    def _get_products_and_taxes_dict_custom(self, line, products, taxes, currency, key1):
        """Custom method to handle fs_number grouping without interfering with parent method."""
        key2 = (line.product_id, line.price_unit, line.discount)
        products.setdefault(key1, {})
        products[key1].setdefault(key2, [0.0, 0.0, 0.0])
        products[key1][key2][0] += line.qty
        products[key1][key2][1] += line.currency_id.round(line.price_unit * line.qty * (100 - line.discount) / 100.0)
        products[key1][key2][2] += line.price_subtotal

        # Convert taxes list to dictionary if needed
        taxes_dict = {tax['id']: tax for tax in taxes if 'id' in tax}
        if line.tax_ids_after_fiscal_position:
            line_taxes = line.tax_ids_after_fiscal_position.sudo().compute_all(
                line.price_unit * (1 - (line.discount or 0.0) / 100.0), currency, line.qty,
                product=line.product_id, partner=line.order_id.partner_id or False)
            base_amounts = {}
            for tax in line_taxes['taxes']:
                tax_id = tax['id']
                taxes_dict.setdefault(tax_id, {'id': tax_id, 'name': tax['name'], 'tax_amount': 0.0, 'base_amount': 0.0})
                taxes_dict[tax_id]['tax_amount'] += tax['amount']
                base_amounts[tax_id] = tax['base']
            for tax_id, base_amount in base_amounts.items():
                taxes_dict[tax_id]['base_amount'] += base_amount
        else:
            taxes_dict.setdefault(0, {'id': 0, 'name': _('No Taxes'), 'tax_amount': 0.0, 'base_amount': 0.0})
            taxes_dict[0]['base_amount'] += line.price_subtotal_incl

        # Convert back to list format to match parent method's expectation
        taxes = list(taxes_dict.values())
        return products, taxes

    @api.model
    def get_sale_details(self, date_start=False, date_stop=False, config_ids=False, session_ids=False, **kwargs):
        _logger.info("Starting get_sale_details with session_ids=%s", session_ids)
        result = super(ReportSaleDetails, self).get_sale_details(date_start, date_stop, config_ids, session_ids, **kwargs)
        
        # Reprocess orders for fs_number grouping without affecting parent method
        orders = self.env['pos.order'].search([('id', 'in', [order['id'] for order in self.env['pos.order'].search_read([('session_id', 'in', session_ids)], ['id'])])])
        products_sold = {}
        refund_done = {}
        taxes = result.get('taxes', [])
        refund_taxes = result.get('refund_taxes', [])
        currency = result.get('currency', {})

        for order in orders:
            _logger.info("Processing order ID: %s, FS Number: %s", order.id, order.fs_number or 'N/A')
            fs_number = order.fs_number or 'N/A'
            for line in order.lines:
                _logger.info("Processing line for product: %s, FS Number: %s, Quantity: %s", 
                           line.product_id.name, fs_number, line.qty)
                key1 = (fs_number, line.product_id.product_tmpl_id.pos_categ_ids[0].name if line.product_id.product_tmpl_id.pos_categ_ids else _('Not Categorized'))
                if line.qty >= 0:
                    products_sold, taxes = self._get_products_and_taxes_dict_custom(line, products_sold, taxes, order.session_id.currency_id, key1)
                else:
                    refund_done, refund_taxes = self._get_products_and_taxes_dict_custom(line, refund_done, refund_taxes, order.session_id.currency_id, key1)

        grouped_products = {}
        grouped_refunds = {}
        for category_dict in products_sold.items():
            fs_number, category_name = category_dict[0]
            grouped_products.setdefault(fs_number, []).append({
                'fs_number': fs_number,
                'name': category_name,
                'products': sorted([{
                    'product_id': product.id,
                    'product_name': product.name,
                    'code': product.default_code,
                    'quantity': qty,
                    'price_unit': price_unit,
                    'discount': discount,
                    'uom': product.uom_id.name,
                    'total_paid': product_total,
                    'base_amount': base_amount,
                } for (product, price_unit, discount), (qty, product_total, base_amount) in category_dict[1].items()], key=lambda l: l['product_name']),
            })

        for category_dict in refund_done.items():
            fs_number, category_name = category_dict[0]
            grouped_refunds.setdefault(fs_number, []).append({
                'fs_number': fs_number,
                'name': category_name,
                'products': sorted([{
                    'product_id': product.id,
                    'product_name': product.name,
                    'code': product.default_code,
                    'quantity': qty,
                    'price_unit': price_unit,
                    'discount': discount,
                    'uom': product.uom_id.name,
                    'total_paid': product_total,
                    'base_amount': base_amount,
                } for (product, price_unit, discount), (qty, product_total, base_amount) in category_dict[1].items()], key=lambda l: l['product_name']),
            })

        products = [item for fs_num in sorted(grouped_products.keys()) for item in sorted(grouped_products[fs_num], key=lambda l: str(l['name']))]
        refund_products = [item for fs_num in sorted(grouped_refunds.keys()) for item in sorted(grouped_refunds[fs_num], key=lambda l: str(l['name']))]
        products, products_info = self._get_total_and_qty_per_category(products)
        refund_products, refund_info = self._get_total_and_qty_per_category(refund_products)

        result.update({
            'products': products,
            'products_info': products_info,
            'refund_products': refund_products,
            'refund_info': refund_info,
            'taxes': list(taxes),
            'refund_taxes': list(refund_taxes),
        })

        _logger.info("Completed processing: %d products, %d refunds", len(products), len(refund_products))
        return result