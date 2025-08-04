/** @odoo-module **/

import { patch } from "@web/core/utils/patch";
import { Component, useRef, useState } from "@odoo/owl";
import { usePos } from "@point_of_sale/app/store/pos_hook";
import { OrderWidget } from "@point_of_sale/app/generic_components/order_widget/order_widget";
import { PaymentScreen } from "@point_of_sale/app/screens/payment_screen/payment_screen";
import { useService } from "@web/core/utils/hooks";
import { Dialog } from "@web/core/dialog/dialog";
import { _t } from "@web/core/l10n/translation";



patch(PaymentScreen.prototype, {
    setup() {
        super.setup(...arguments);
        this.orm = useService("orm");
        this.dialog = useService("dialog");
    },

    async _finalizeValidation() {
        const order = this.pos.get_order();
        if (!order) {
            return super._finalizeValidation(...arguments);
        }
        const lines = order.get_orderlines();
        let buffer = JSON.parse(localStorage.getItem("pos_prescription_buffer") || "[]");
       
        let missingPrescriptions = [];
        for (let line of lines) {
           
            const product = line.product_id;
            if (product && product?.is_prescription_required) {
                const hasPrescription = buffer.some(p => p.product_id === product.id);
                if (!hasPrescription) {
                    missingPrescriptions.push(product.display_name);
                }
            }
        }
        if (missingPrescriptions.length > 0) {
            const message = _t(
                "Please attach prescriptions for the following products before validating:\n- %s",
                missingPrescriptions.join("\n- ")
            );
            alert(message);
            return;
        }

        if (buffer.length > 0) {
            try {
                await Promise.all(buffer.map(prescription => 
                    this.orm.call("pos.order", "attach_prescription_from_pos", [
                        order.name,
                        prescription.product_id,
                        prescription.filename,
                        prescription.base64_data,
                    ])
                ));
                localStorage.removeItem("pos_prescription_buffer");
            } catch (e) {
                console.error("Error uploading buffered prescriptions", e);
            }
        }

        return super._finalizeValidation(...arguments);
    },
});



export class PrescriptionAttachmentPopup extends Component {
    static template = "pos_prescription.PrescriptionAttachmentPopup";
    static components = { Dialog };

    setup() {
        this.fileInput = useRef("fileInput");
        this.state = useState({ selectedFile: null });
        this.pos = usePos();
        this.orm = useService("orm");
    }

    cancel() {
        this.props.close()
    }

    async save() {
        const files = this.fileInput.el.files;
        if (files.length === 0) {
            alert("Please select a file to upload");
            return;
        }

        const file = files[0];
        const base64Data = await new Promise((resolve, reject) => {
            const reader = new FileReader();
            reader.onload = () => resolve(reader.result.split(',')[1]);
            reader.onerror = reject;
            reader.readAsDataURL(file);
        });

        const prescription = {
            product_id: this.props.selectedProduct.id,
            filename: file.name,
            base64_data: base64Data,
        };

        let buffer = JSON.parse(localStorage.getItem("pos_prescription_buffer") || "[]");
        buffer = buffer.filter(p => p.product_id !== prescription.product_id);
        buffer.push(prescription);
        localStorage.setItem("pos_prescription_buffer", JSON.stringify(buffer));

        if (this.props.onAttached) {
            this.props.onAttached(this.props.selectedProduct.id);
        }
        this.props.close()
    }
}



const originalSetup = OrderWidget.prototype.setup;
patch(OrderWidget.prototype, {
    setup() {
        if (originalSetup) {
            originalSetup.call(this);
        }
        const buffer = JSON.parse(localStorage.getItem("pos_prescription_buffer") || "[]");
        const attachedSet = new Set(buffer.map(item => item.product_id));

        this.state = useState({
            showPrescriptionPopup: false,
            selectedProduct: null,
            attachedProducts: attachedSet,
        });
        this.pos = usePos();
        this.orm = useService("orm");
        this.dialog = useService("dialog");
    },

    isPrescriptionAttached(productId) {
        return this.state.attachedProducts.has(productId);
    },

    onClickRemovePrescription(productId) {
        this.state.attachedProducts.delete(productId);
        let buffer = JSON.parse(localStorage.getItem("pos_prescription_buffer") || "[]");
        buffer = buffer.filter(p => p.product_id !== productId);
        localStorage.setItem("pos_prescription_buffer", JSON.stringify(buffer));

    },

    async onClickAttachPrescription(product) {
        this.state.selectedProduct = product;
        try {
            await this.dialog.add(PrescriptionAttachmentPopup, {
                selectedProduct: product,
                
                onAttached: (productId) => {
                    this.state.attachedProducts.add(productId);
                },
            });
        } catch {
            console.log("Popup cancelled");
        }
    },
});
