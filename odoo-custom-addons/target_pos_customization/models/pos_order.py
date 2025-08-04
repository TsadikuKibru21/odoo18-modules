from odoo import api, fields, models


class PosOrder(models.Model):
    """To add fs fields and store its value in pos order"""
    _inherit = "pos.order"


    fs_number = fields.Integer(string='FS Number',  required=True  ,readonly=True)
    @api.model
    def get_last_fs_number_by_config(self, config_id):
        last_order = self.search(
            [('config_id', '=', config_id), ('fs_number', '!=', False)],
            order='id desc',
            limit=1
        )
        return last_order.fs_number or ""


