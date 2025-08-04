from odoo import fields, models,api

class ProductProduct(models.Model):
    _inherit = 'product.product'

    is_prescription_required = fields.Boolean(
        string="Prescription Required",
        help="Indicates if a prescription is required for this product in POS."
    )

    @api.model
    def _load_pos_data_fields(self, config_id):
        """
        Extend the fields loaded in the POS to include `is_prescription_required`.
        """
        fields_list = super(ProductProduct, self)._load_pos_data_fields(config_id)
        if 'is_prescription_required' not in fields_list:
            fields_list.append('is_prescription_required')
        return fields_list