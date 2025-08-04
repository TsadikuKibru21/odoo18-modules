/** @odoo-module **/

import { _t } from "@web/core/l10n/translation";
import { usePos } from "@point_of_sale/app/store/pos_hook";
import { ControlButtons } from "@point_of_sale/app/screens/product_screen/control_buttons/control_buttons";
import { patch } from "@web/core/utils/patch";
import { FeedbackPopup } from "./fs_popup";
import { useService } from "@web/core/utils/hooks";

patch(ControlButtons.prototype, {
    setup() {
        super.setup(...arguments);
        this.pos = usePos();
        this.orm = useService("orm");
        this.dialog = useService("dialog");
    },

    async onClick() {
        const order = this.pos.get_order();
        if (!order) {
            console.warn("[FS] No current order found.");
            return;
        }

        const hasPartner = !!order.partner_id;
        const hasLines = order.get_orderlines().length > 0;

        console.log(`[FS] FS button clicked - Order ID: ${order.id || "unsaved"}, Partner: ${hasPartner}, Lines: ${hasLines}`);

        if (!hasPartner || !hasLines) {
            console.warn("[FS] FS Button disabled due to missing partner or empty order lines.");
            return;
        }

        const lastFsNumber = await this._getLastFsNumber();
        const nextFsNumber = this._calculateNextFsNumber(lastFsNumber);

        console.log(`[FS] Last FS Number: ${lastFsNumber}, Next FS Number: ${nextFsNumber}`);

        await this.dialog.add(FeedbackPopup, {
            startingComment: nextFsNumber,
            title: _t("Enter Order FS Number"),
            confirmText: _t("Confirm"),
            cancelText: _t("Cancel"),
            pos: this.pos,
        });

        console.log("[FS] FeedbackPopup opened.");
    },

    async _getLastFsNumber() {
        try {
            console.log(`[FS] Fetching last FS number from server for config_id=${this.pos.config.id}`);
            const fsNumber = await this.orm.call(
                "pos.order",
                "get_last_fs_number_by_config",
                [this.pos.config.id]
            );
            console.log(`[FS] Server responded with last FS number: ${fsNumber}`);
            return fsNumber || null;
        } catch (error) {
            console.error("[FS] Error during _getLastFsNumber:", error);
            return null;
        }
    },

    _calculateNextFsNumber(lastFsNumber) {
        const num = parseInt(lastFsNumber);
        if (!isNaN(num)) {
            return String(num + 1);
        }
        return "1";
    },
});
