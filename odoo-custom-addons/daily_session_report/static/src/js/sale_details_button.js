/** @odoo-module **/

import { SaleDetailsButton } from "@point_of_sale/app/navbar/sale_details_button/sale_details_button";
import { patch } from "@web/core/utils/patch";

patch(SaleDetailsButton.prototype, {
    async onClick() {
        await this.report.doAction("custom_pos_daily_report.custom_sale_details_report", [this.pos.session.id]);
    }
});