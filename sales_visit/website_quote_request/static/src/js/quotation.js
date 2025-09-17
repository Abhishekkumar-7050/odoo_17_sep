/** @odoo-module **/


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




// 2. Extend the existing PaymentForm widget
// PaymentForm.include({

//     /**
//      * @override
//      * We replace the original _submitForm method to add our custom logic.
//      */
//     async _submitForm(ev) {
//         // First, get the provider code, just like in the original method
//         const checkedRadio = this.el.querySelector('input[name="o_payment_radio"]:checked');
//         const providerCode = this._getProviderCode(checkedRadio);

        
//         if (providerCode === 'rqt') {
//             ev.stopPropagation();
//             ev.preventDefault();
//             this._disableButton(true); // Block the UI to prevent double clicks

//             try {
//                 // Call your custom Python controller via RPC
//                 const result = await rpc('/shop/create_quotation', {});

//                 if (result.success) {
//                     // If the controller returns success, redirect the user
//                     window.location.href = result.redirect_url;
//                 } else {
//                     // Optional: Handle errors returned from your controller
//                     console.error("Failed to create quotation:", result.error);
//                     this._enableButton(true); // Unblock the UI
//                 }
//             } catch (error) {
//                 console.error("RPC Error:", error);
//                 this._enableButton(true); // Unblock the UI on error
//             }
//         // --- END OF CUSTOM LOGIC ---

//         } else {
//             // For ALL OTHER payment providers, call the original _submitForm method
//             return this._super.apply(this, arguments);
//         }
//     },
// });

// export default PaymentForm;