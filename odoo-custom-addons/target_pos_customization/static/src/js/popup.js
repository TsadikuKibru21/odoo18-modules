/** @odoo-module **/

import { _t } from "@web/core/l10n/translation";
import { patch } from "@web/core/utils/patch";
import { PaymentScreen } from "@point_of_sale/app/screens/payment_screen/payment_screen";
import { FeedbackPopup } from "./fs_popup";
import { useService } from "@web/core/utils/hooks";

patch(PaymentScreen.prototype, {
    setup() {
        super.setup(...arguments);
        this.orm = useService("orm");
        this.dialog = useService("dialog");
    },

    async _finalizeValidation() {
        const order = this.pos.get_order();
        if (!order.fs_number || order.fs_number.trim() === "") {
            console.log(`[FS] FS number missing on order ID: ${order.id || "unsaved"}, prompting input`);

            const lastFsNumber = await this._getLastFsNumber();
            const nextFsNumber = this._calculateNextFsNumber(lastFsNumber);

            await this.dialog.add(FeedbackPopup, {
                startingComment: nextFsNumber,
                title: _t("Enter Order FS Number"),
                confirmText: _t("Confirm"),
                cancelText: _t("Cancel"),
                pos: this.pos,
            });

            return; // Block finalization until FS number is entered
        }

        console.log(`[FS] Proceeding with payment - Order ID: ${order.id}, FS: ${order.fs_number}`);
        await super._finalizeValidation(...arguments);
    },

    async _getLastFsNumber() {
        try {
            console.log(`[FS] Fetching last FS number in PaymentScreen for config_id=${this.pos.config.id}`);
            const fsNumber = await this.orm.call(
                "pos.order",
                "get_last_fs_number_by_config",
                [this.pos.config.id]
            );
            return fsNumber || null;
        } catch (error) {
            console.error("[FS] Error during _getLastFsNumber in PaymentScreen:", error);
            return null;
        }
    },

    _calculateNextFsNumber(lastFsNumber) {
        const num = parseInt(lastFsNumber);
        return !isNaN(num) ? String(num + 1) : "1";
    },
});
