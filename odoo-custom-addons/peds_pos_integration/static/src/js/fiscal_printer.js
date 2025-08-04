/** @odoo-module **/

import { patch } from "@web/core/utils/patch";
import { PaymentScreen } from "@point_of_sale/app/screens/payment_screen/payment_screen";
import { useService } from "@web/core/utils/hooks";
import { _t } from "@web/core/l10n/translation";
import { usePos } from "@point_of_sale/app/store/pos_hook";

patch(PaymentScreen.prototype, {
    setup() {
        super.setup(...arguments);
        this.orm = useService("orm");
        this.report = useService("report");
        this.pos = usePos();

   
        console.log("################################# Testing")
      
    },

   

    async afterOrderValidation() {

        const order = this.pos.get_order();
        if (!order) {
            return super._finalizeValidation(...arguments);
        }
        console.log("this",this)

        const orderName = order.name;
        const invoiceNo = orderName || "UNKNOWN_INV";
        const customer = order.get_partner() || {};
        const cashier = this.pos.get_cashier();
        const posId = this.pos.config.name;
        const date = new Date().toISOString().slice(0, 19).replace("T", " ");
        const salesperson = order.get_salesperson_name() || cashier.name || "Unknown";
        const orderlines = order.get_orderlines();

        // Build HoldSalesItems
        const items = orderlines.map((line, index) => {
            const product = line.product;
            return {
                HoldSalesItemIdentifierId: `${orderName}-I0${index + 1}`,
                CategoryIdentifierId: `cat${product.pos_categ_id[0] || "00"}`,
                CategoryName: product.pos_categ_id[1] || "Uncategorized",
                ItemIdentifierId: `i${product.id}`,
                ItemDescription: product.display_name,
                ItemCode: product.default_code || `code-${product.id}`,
                UomIdentifierId: `uom${product.uom_id[0]}`,
                UomName: product.uom_id[1],
                Quantity: line.quantity,
                SalesUnitPrice: line.get_unit_display_price(),
                TaxType: 1,  // You can improve this by mapping your tax logic
            };
        });

        // Prepare final payload
        const payload = {
            HoldSalesIdentifierId: orderName,
            TransactionType: "0",
            InvoiceNo: invoiceNo,
            PaymentType: "1",  // Map this dynamically if needed
            TableNumber: "",  // Add from order if you use tables
            SalesPerson: salesperson,
            HoldMemo: "",
            Date: date,
            CustomerName: customer.name || "Guest",
            CustomerTIN: customer.vat || "",
            CustomerVAT: "",
            CashierUpdated: cashier.name,
            POSId: posId,
            HoldSalesItems: items,
        };

        // Send to external API
        try {
            const response = await fetch("http://localhost:2010/PEDS/API/HoldSalesService/Add", {
                method: "POST",
                headers: {
                    "Authorization": "Basic UEVEU0FQSTo2MjUxMTM=",
                    "Content-Type": "application/json",
                },
                body: JSON.stringify(payload),
            });

            const result = await response.json();
            console.log("✅ API Response:", result);
        } catch (error) {
            console.error("❌ API Error:", error);
        }
        
        return super.afterOrderValidation(...arguments);
    },

   
});
