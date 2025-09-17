/** @odoo-module **/

// import PaymentForm from '@payment/js/payment_form';
// import { rpc } from "@web/core/network/rpc";


// PaymentForm.include({

//     async _submitForm(ev) {
//         const checkedRadio = this.el.querySelector('input[name="o_payment_radio"]:checked');
//         const providerCode = this._getProviderCode(checkedRadio);

//         if (providerCode === 'rqt') {
//             ev.stopPropagation();
//             ev.preventDefault();
//             this._disableButton(true);

//             try {
//                 const result = await rpc('/shop/create_lead', {});

//                 if (result.success) {
//                     window.location.href = result.redirect_url;
//                 } else {
//                     console.error("Failed to create lead:", result.error);
//                     this._enableButton(true); 
//                 }
//             } catch (error) {
//                 console.error("RPC Error:", error);
//                 this._enableButton(true);
//             }

//         } else {
//             return this._super.apply(this, arguments);
//         }
//     },
// });

// export default PaymentForm;





import { rpc } from "@web/core/network/rpc";
import publicWidget from "@web/legacy/js/public/public_widget";

publicWidget.registry.RequestQuote = publicWidget.Widget.extend({
    selector: '.oe_website_sale',
    events: {
        'click #request_quote_button': '_onClickRequestQuote',
    },

async _onClickRequestQuote(ev) {
    ev.preventDefault();
    console.log("Request Quote button clicked");

    this.el.classList.add('o_processing');

    try {
        debugger
        let sessionInfo = null;
        try {
            sessionInfo = await rpc('/web/session/get_session_info', {});
        } catch (rpcError) {
            console.warn("Session expired or not logged in:", rpcError);
        }

        if (!sessionInfo || !sessionInfo.uid) {
            // User not logged in → redirect to login with return URL
            window.location.href = `/web/login?redirect=${encodeURIComponent(window.location.pathname)}`;
            return;
        }

        // Logged in → create lead
        const result = await rpc('/shop/create_lead', {});
        if (result.success) {
            console.log(result.redirect_url,"d------------------");
            
            window.location.href = result.redirect_url;
        } else {
            console.error("Failed to create lead:", result.error);
            this.el.classList.remove('o_processing');
        }
    } catch (error) {
        console.error("Unexpected Error:", error);
        this.el.classList.remove('o_processing');
    }
},
});

export default publicWidget.registry.RequestQuote;
