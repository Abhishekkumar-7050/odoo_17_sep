# -*- coding: utf-8 -*-
from odoo import models, fields, api, _
from geopy.distance import geodesic

class SalesVisit(models.Model):
    _name = 'sales.visit'
    _description = 'Salesperson Visit'
    _order = 'create_date desc'

    name = fields.Char(
        string='Visit Reference',
        required=True,
        copy=False,
        readonly=True,
        default=lambda self: _('New')
    )

    customer_id = fields.Many2one('res.partner', string='Customer')
    salesperson_id = fields.Many2one('res.users', string='Salesperson')
    
    # Visit Type and Notes
    visit_type_id = fields.Many2one('visit.type', string='Visit Type')
    description = fields.Text(string='Notes')

    # Check-in Fields
    checkin_datetime = fields.Datetime(string='Check-in Time', readonly=True)
    checkin_lat = fields.Float(string='Check-in Latitude', digits=(10, 7), readonly=True)
    checkin_lon = fields.Float(string='Check-in Longitude', digits=(10, 7), readonly=True)

    # Check-out Fields
    checkout_datetime = fields.Datetime(string='Check-out Time', readonly=True)
    checkout_lat = fields.Float(string='Check-out Latitude', digits=(10, 7), readonly=True)
    checkout_lon = fields.Float(string='Check-out Longitude', digits=(10, 7), readonly=True)

    distance_on_checkin = fields.Float(string='Distance (KM)', readonly=True, help="Distance from customer on check-in")
    is_compliant = fields.Boolean(string="Compliant", readonly=True, help="Was the salesperson within the allowed range?")





    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', _('New')) == _('New'):
                vals['name'] = self.env['ir.sequence'].next_by_code('sales.visit') or _('New')
        return super().create(vals_list)

    # State Field
    state = fields.Selection([
        ('open', 'Open'),
        ('closed', 'Closed'),
    ], string='Status', default='open', readonly=True, copy=False)

    # Computed URL Fields
    checkin_url = fields.Char(string='Check-in Location', compute='_compute_location_urls')
    checkout_url = fields.Char(string='Check-out Location', compute='_compute_location_urls')
    
    # Logic to create sequence number for the visit name
    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', _('New')) == _('New'):
                vals['name'] = self.env['ir.sequence'].next_by_code('sales.visit') or _('New')
        return super().create(vals_list)

 # Replaces the old _compute_location_urls method
    def _compute_location_urls(self):
        for visit in self:
            # Use the correct Google Maps URL format
            if visit.checkin_lat and visit.checkin_lon:
                visit.checkin_url = f"https://www.google.com/maps/search/?api=1&query={visit.checkin_lat},{visit.checkin_lon}"
            else:
                visit.checkin_url = False

            if visit.checkout_lat and visit.checkout_lon:
                visit.checkout_url = f"https://www.google.com/maps/search/?api=1&query={visit.checkout_lat},{visit.checkout_lon}"
            else:
                visit.checkout_url = False


    # Method called by JavaScript to perform check-out
    def action_check_out(self, latitude, longitude):
        self.ensure_one()
        self.write({
            'checkout_datetime': fields.Datetime.now(),
            'checkout_lat': latitude,
            'checkout_lon': longitude,
            'state': 'closed',
        })
        return True # Return success to the JS

    # Your existing check-in method
    @api.model
    def create_check_in(self, customer_id, latitude, longitude):
        customer = self.env['res.partner'].browse(customer_id)
        
        # Get the 'max_allowed_distance' value from Odoo's settings
        # Use a default of 1.0 KM if the setting is not found
        max_dist_str = self.env['ir.config_parameter'].sudo().get_param('client_visits.maximum_allowed_distance_miles', '1.0')
        max_allowed_distance = float(max_dist_str)

        distance = 0
        is_compliant = False

        # Calculate the distance if the customer's location is available
        if customer.partner_latitude and customer.partner_longitude:
            salesperson_loc = (latitude, longitude)
            customer_loc = (customer.partner_latitude, customer.partner_longitude)
            
            # Calculate the distance in kilometers using the geopy library
            distance = geodesic(salesperson_loc, customer_loc).km
            
            if distance <= max_allowed_distance:
                is_compliant = True

        # Create the new visit record
        visit = self.create({
            'customer_id': customer_id,
            'salesperson_id': self.env.user.id,
            'checkin_datetime': fields.Datetime.now(),
            'checkin_lat': latitude,
            'checkin_lon': longitude,
            'state': 'open',
            'distance_on_checkin': distance, # Save the new value
            'is_compliant': is_compliant,   # Save the new value
        })
        
        return {
            'type': 'ir.actions.act_window',
            'res_model': 'sales.visit',
            'res_id': visit.id,
            'view_mode': 'form',
            'views': [[False, 'form']],
            'target': 'current',
        }


    @api.model
    def get_open_visit_for_customer(self, customer_id):
        """
        Current user ke liye diye gaye customer par koi open visit hai ya nahi,
        yeh check karta hai aur uski ID return karta hai.
        """
        visit = self.search([
            ('customer_id', '=', customer_id),
            ('salesperson_id', '=', self.env.user.id),
            ('state', '=', 'open')
        ], limit=1)
        return visit.id or False