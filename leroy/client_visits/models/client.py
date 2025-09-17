import logging
from odoo import models, fields, api

_logger = logging.getLogger(__name__)

class ClientVisit(models.Model):
    _name = 'client.visit'
    _description = 'Client Visit'
    _rec_name = 'name'

    salesperson_id = fields.Many2one('res.users', string="Client", default=lambda self: self.env.user, readonly=True)
    name = fields.Char(string="Visit Name", required=True, readonly=True, copy=False, default='New')
    client_id = fields.Many2one('res.partner', string="Salesperson", readonly=True)
    visit_type = fields.Selection([('meeting', 'Meeting'), ('followup', 'Follow Up')], string="Visit Type")
    points = fields.Integer(string="Points")
    checkin_date = fields.Datetime(string="Check-In Time", readonly=True)
    checkin_message = fields.Text(string="Message In")
    checkin_url = fields.Char(string="In URL", readonly=True)
    checkin_complaint = fields.Selection([
         ('compliant', 'Compliant'),
         ('non_compliant', 'Non Compliant')
        ], string='Check-In Complaint', default='compliant')
    checkout_complaint = fields.Selection([
         ('compliant', 'Compliant'),
         ('non_compliant', 'Non Compliant')
        ], string='Check-In Complaint', default='compliant')
    checkout_date = fields.Datetime(string="Check-Out Time", readonly=True)
    checkout_message = fields.Text(string="Message Out")
    checkout_url = fields.Char(string="Out URL")
    description = fields.Text(string="Notes")
    state = fields.Selection([('open', 'Open'), ('closed', 'Closed')], default='open')

    @api.model
    def create(self, vals):
    
        if not vals.get('name') or vals['name'] == 'New':
            seq = self.env['ir.sequence'].next_by_code('client.visit')
            vals['name'] = seq or 'New'
        if not vals.get('salesperson_id'):
            vals['salesperson_id'] = self.env.user.id
        record = super(ClientVisit, self).create(vals)
       
        return record
