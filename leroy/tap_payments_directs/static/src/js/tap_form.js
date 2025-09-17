/** @odoo-module **/

import { _t } from '@web/core/l10n/translation';
import { loadJS } from '@web/core/assets';
import paymentForm from '@payment/js/payment_form';
import { rpc } from "@web/core/network/rpc_service"; // RPC service import karna zaroori hai

paymentForm.include({
    // ... (Your _prepareInlineForm method to set flow to 'direct')

    async _processDirectFlow(providerCode, paymentOptionId, paymentMethodCode, processingValues) {
        if (providerCode !== 'tap') {
            return this._super(...arguments);
        }

        // 1. Tap ki JS library load karo
        await loadJS("https://secure.gosell.io/js/sdk/tap.min.js");

        // 2. Tap ko initialize karo (public key backend se aayegi)
        const tap = Tapjsli(processingValues.tap_public_key);
        const elements = tap.elements({});
        const card = elements.create('card', {style: { /* your style */ }});
        card.mount('#element-container'); // Element ko form mein fit karo

        // 3. Error handling
        card.addEventListener('change', function(event) {
            const displayError = document.getElementById('error-handler');
            if (event.error) {
                displayError.textContent = event.error.message;
            } else {
                displayError.textContent = '';
            }
        });

        // 4. Submit button ka event listener
        const payButton = document.getElementById('tap-btn');
        payButton.addEventListener('click', async (ev) => {
            ev.preventDefault();
            this._setProcessing(true); // Disable buttons
            
            // 5. Token banao
            const result = await tap.createToken(card);
            
            if (result.error) {
                // User ko error dikhao
                this._displayErrorDialog(_t("Payment Error"), result.error.message);
                this._setProcessing(false); // Enable buttons
            } else {
                // 6. Token server ko bhejo
                // YEH SABSE IMPORTANT STEP HAI ODOO KE LIYE
                rpc.post('/payment/tap/process_token', {
                    'payment_option_id': paymentOptionId,
                    'reference': processingValues.reference,
                    'token_id': result.id,
                }).then(() => {
                    // Success ke baad status page par redirect karo
                    window.location = '/payment/status';
                }).catch(() => {
                    this._setProcessing(false);
                    this._displayErrorDialog(_t("Server Error"), _t("Could not contact server to process payment."));
                });
            }
        });
    },
});