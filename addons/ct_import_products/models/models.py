from odoo import models, fields, api


class ProductTemplate(models.Model):
    _inherit = 'product.template'

    brand_id = fields.Many2one('product.brand', string="Brand")
    property_cost_method = fields.Selection([
        ('special_batch', 'Special - Batch')], string="Costing Method")
    length = fields.Float(string='Length')
    width = fields.Float(string='Width')
    height = fields.Float(string='Height')
    carton_length = fields.Float(string='CartonLength')
    carton_width = fields.Float(string='CartonWidth')
    carton_height = fields.Float(string='CartonHeight')
    carton_inner_quantity = fields.Float(string='CartonInnerQuantity')
    carton_quantity = fields.Float(string='CartonQuantity')
    carton_volume = fields.Float(string='CartonVolume')
    price_tier1 = fields.Float(string='PriceTier1')
    price_tier2 = fields.Float(string='PriceTier2')
    price_tier3 = fields.Float(string='PriceTier3')
    price_ier4 = fields.Float(string='PriceTier4')
    is_accounting_dimension_enabled = fields.Boolean('IsAccountingDimensionEnabled')
    quantity_to_produce = fields.Integer('QuantityToProduce')
    make_to_order_bom = fields.Selection([('yes', 'Yes'), ('no', 'No')], string='MakeToOrderBom')
    production_bom = fields.Selection([('yes', 'Yes'), ('no', 'No')], string='ProductionBOM')
    always_show_quantity = fields.Integer('AlwaysShowQuantity')
    sellable = fields.Selection([('yes', 'Yes'), ('no', 'No')], string='Sellable')
    short_description = fields.Html(string='ShortDescription')
    additional_attribute1 = fields.One2many('product.additional.attribute1', 'product_templ_id', string="AdditionalAttribute1")
    additional_attribute2 = fields.One2many('product.additional.attribute2', 'product_templ_id', string="AdditionalAttribute2")
    # average_cost = fields.Float('Average Cost')
    inventory_account = fields.Many2one('account.account', string="InventoryAccount")
    COGSA_account = fields.Many2one('account.account', string="COGSAccount")

class ProductBrand(models.Model):
    _name = 'product.brand'

    name = fields.Char("Brand Name", required=True)


class AdditionalAttribute1(models.Model):
    _name = 'product.additional.attribute1'

    name = fields.Char("Additional Attribute1")
    product_templ_id = fields.Many2one('product.template')


class AdditionalAttribute2(models.Model):
    _name = 'product.additional.attribute2'

    name = fields.Char("Additional Attribute2")
    product_templ_id = fields.Many2one('product.template')

