/** @odoo-module **/
import paymentForm from '@payment/js/payment_form';
import { rpc } from '@web/core/network/rpc';


console.log("js load");


paymentForm.include({
    async _processRedirectFlow(providerCode, paymentOptionId, paymentMethodCode, processingValues) {
        if (providerCode !== 'tap') {
            return this._super(...arguments);
        }

        const result = await rpc(
            '/payment/tap/init',{
            'reference': processingValues.reference ,
        });
        if(result && result.tap_redirect_url){
        window.location.href = result.tap_redirect_url;
        }
        
    },
});

