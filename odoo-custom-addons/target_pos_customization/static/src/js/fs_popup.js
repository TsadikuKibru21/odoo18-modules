/** @odoo-module **/
import { _t } from "@web/core/l10n/translation";
import { Dialog } from "@web/core/dialog/dialog";
import  { Component, onMounted, useRef, useState } from "@odoo/owl";

/* Extending Component and creating FeedbackPopup */
export class FeedbackPopup extends Component {
    static template = "point_of_sale.FeedbackPopup";
    static components = { Dialog };
    static defaultProps = {
        confirmText: _t('Ok'),
        cancelText: _t('Cancel'),
        title: '',
        body: '',
    };

    setup() {
        super.setup();
        this.state = useState({
            commentValue: this.props.startingComment
        });
        this.CommentRef = useRef('comment');
        onMounted(this.onMounted);
    }
    onMounted() {
        this.CommentRef.el.focus();
    }


    getPayload() {
        this.props.pos.get_order().fs_number = this.state.commentValue;
    }

    confirm() {
        this.props.close(this.getPayload());
    }

    cancel() {
        this.props.close();
    }
}
