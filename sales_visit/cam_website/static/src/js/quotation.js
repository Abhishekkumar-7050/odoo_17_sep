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
            let sessionInfo = null;
            try {
                sessionInfo = await rpc('/web/session/get_session_info', {});
            } catch (rpcError) {
                console.warn("Session expired or not logged in:", rpcError);
            }

            if (!sessionInfo || !sessionInfo.uid) {

                window.location.href = `/shop/quote_request/page`;
                return;
            }

            const result = await rpc('/shop/create_lead', {});
            if (result.success) {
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
