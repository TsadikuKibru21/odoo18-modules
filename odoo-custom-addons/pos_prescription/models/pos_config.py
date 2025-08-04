from odoo import models

class PosConfig(models.Model):
    _inherit = 'pos.config'

    def _get_available_fields(self):
        """Extend to include is_prescription_required in POS product data."""
        fields = super()._get_available_fields()
        fields.append('is_prescription_required')
        return fields