import base64
import io
from odoo import models, fields, api,_
from odoo.tools.misc import xlsxwriter
from odoo.exceptions import ValidationError

class SortingOrder(models.Model):
    _name = 'sorting.order'
    _description = 'Sorting Order'
    _order = "create_date desc"

    name = fields.Char(string="Sequence Number", required=True, readonly=True, default='New')
    stage = fields.Selection([
        ('draft', 'Draft'),
        ('in_process', 'In Process'),
        ('completed', 'Completed')
    ], default='draft', string="Stage", tracking=True)
    partner_id = fields.Many2one('res.partner', string="Supplier Name")
    is_auto_create = fields.Boolean(string="Auto Created", default=False)
    picking_ids = fields.One2many(
        'stock.picking', 'origin', string='Receipts', compute='_compute_picking_ids', store=False)
    move_ids = fields.One2many('stock.move', 'sorting_order_id', string='Moves')
    gross_product_id = fields.Many2one('product.product', string="Gross Product")
    sorting_order_id = fields.Many2one(
        'sorting.order',
        string='Related Sorting Order'
    )
    lot_no_id = fields.Many2one('stock.lot', string="Lot No.")
    purchase_order_id = fields.Many2one('purchase.order', string="Purchase Order", required=True)
    yield_percent = fields.Float(string="Yield Percentage")
    gross_weight = fields.Float(string="Gross Weight")
    sorted_product_ids = fields.One2many('sorting.product', 'sorting_order_id', string="Sorted Products")
    total_recycled_weight = fields.Float(string="Total Recycled Weight", compute="_compute_recycled_summary", store=True)
    recycled_percentage = fields.Float(string="Recycled Weight Percentage", compute="_compute_recycled_summary", store=True)
    scrap_weight = fields.Float(string="Scrap", compute="_compute_recycled_summary", store=True)
    total_bin_a = fields.Float(string="Total BIN A", compute="_compute_bin_totals", store=True)
    total_bin_b = fields.Float(string="Total BIN B", compute="_compute_bin_totals", store=True)
    total_bin_c = fields.Float(string="Total BIN C", compute="_compute_bin_totals", store=True)
    total_bin_d = fields.Float(string="Total BIN D", compute="_compute_bin_totals", store=True)
    total_bin_e = fields.Float(string="Total BIN E", compute="_compute_bin_totals", store=True)
    total_bin_f = fields.Float(string="Total BIN F", compute="_compute_bin_totals", store=True)
    total_bin_g = fields.Float(string="Total BIN G", compute="_compute_bin_totals", store=True)
    total_bin_h = fields.Float(string="Total BIN H", compute="_compute_bin_totals", store=True)
    total_bin_i = fields.Float(string="Total BIN I", compute="_compute_bin_totals", store=True)
    total_bin_j = fields.Float(string="Total BIN J", compute="_compute_bin_totals", store=True)

    @api.depends('sorted_product_ids.bin_a', 'sorted_product_ids.bin_b', 'sorted_product_ids.bin_c',
                 'sorted_product_ids.bin_d', 'sorted_product_ids.bin_e', 'sorted_product_ids.bin_f',
                 'sorted_product_ids.bin_g', 'sorted_product_ids.bin_h', 'sorted_product_ids.bin_i',
                 'sorted_product_ids.bin_j')
    def _compute_bin_totals(self):
        for record in self:
            lines = record.sorted_product_ids
            record.total_bin_a = sum(line.bin_a for line in lines)
            record.total_bin_b = sum(line.bin_b for line in lines)
            record.total_bin_c = sum(line.bin_c for line in lines)
            record.total_bin_d = sum(line.bin_d for line in lines)
            record.total_bin_e = sum(line.bin_e for line in lines)
            record.total_bin_f = sum(line.bin_f for line in lines)
            record.total_bin_g = sum(line.bin_g for line in lines)
            record.total_bin_h = sum(line.bin_h for line in lines)
            record.total_bin_i = sum(line.bin_i for line in lines)
            record.total_bin_j = sum(line.bin_j for line in lines)

    @api.model
    def create(self, vals):
        if vals.get('name', 'New') == 'New':
            while True:
                new_name = self.env['ir.sequence'].next_by_code('sorting.order') or 'New'
                if not self.search([('name', '=', new_name)]):
                    vals['name'] = new_name
                    break
        return super(SortingOrder, self).create(vals)

    @api.depends('total_bin_a', 'total_bin_b', 'total_bin_c',
             'total_bin_d', 'total_bin_e', 'total_bin_f', 'gross_weight')
    def _compute_recycled_summary(self):
        for record in self:
            total_recycled = (
                record.total_bin_a +
                record.total_bin_b +
                record.total_bin_c +
                record.total_bin_d +
                record.total_bin_e +
                record.total_bin_f
            )
            record.total_recycled_weight = total_recycled
            record.scrap_weight = record.gross_weight - total_recycled if record.gross_weight else 0.0
            record.recycled_percentage = (
                (total_recycled / record.gross_weight) * 100
                if record.gross_weight else 0.0
            )

    @api.onchange('purchase_order_id')
    def _onchange_purchase_order_id(self):
        if self.purchase_order_id:
            self.partner_id = self.purchase_order_id.partner_id
            self.yield_percent = self.purchase_order_id.yield_percent or 0.0
            po_lines = self.purchase_order_id.order_line
            if po_lines:
                first_line = po_lines[0]
                self.gross_product_id = first_line.product_id or ''
                self.gross_weight = first_line.product_id.qty_available or 0.0

                lot_name = False
                for move in first_line.move_ids:
                    if move.move_line_ids:
                        lot_name = move.move_line_ids[0].lot_id
                        if lot_name:
                            break
                self.lot_no_id = lot_name
            else:
                self.gross_product_id = ''
                self.gross_weight = 0.0
                self.lot_no_id = False
        else:
            self.partner_id = False
            self.gross_product_id = False
            self.gross_weight = 0.0
            self.lot_no_id = False

    @api.depends('name')
    def _compute_picking_ids(self):
        for record in self:
            record.picking_ids = self.env['stock.picking'].search([('origin', '=', record.name)])

    def action_completed(self):
        if self.gross_product_id and self.gross_weight > 0:
            quant = self.env['stock.quant'].search([
                ('product_id', '=', self.gross_product_id.id),
                ('lot_id', '=', self.lot_no_id.id),
                ('location_id.usage', '=', 'internal'),
            ], limit=1, order='quantity desc')
            if not quant:
                raise ValidationError(_("No stock found for Gross Product in internal locations."))

            quant.quantity -= self.total_recycled_weight

        picking_type = self.env.ref('stock.picking_type_internal', raise_if_not_found=False)
        if not picking_type:
            raise ValidationError(_("No Internal Picking Type found."))

        virtual_sorting_loc = self.env['stock.location'].search([
            ('usage', '=', 'internal'), ('name', 'ilike', 'Virtual Sorting Order')
        ], limit=1)
        if not virtual_sorting_loc:
            raise ValidationError(_("Virtual Sorting Order location not found."))

        stock_loc = self.env['stock.location'].search([
            ('usage', '=', 'internal'), ('name', 'ilike', 'Stock')
        ], limit=1)
        if not stock_loc:
            raise ValidationError(_("WH/Stock location not found."))

        bin_fields = ['bin_a', 'bin_b', 'bin_c', 'bin_d', 'bin_e', 'bin_f',
                    'bin_g', 'bin_h', 'bin_i', 'bin_j']

        for line in self.sorted_product_ids:
            for bin_field in bin_fields:
                qty = getattr(line, bin_field)
                if qty and qty > 0:
                    self.env['stock.quant']._update_available_quantity(
                        product_id=line.product_id,
                        location_id=virtual_sorting_loc,
                        quantity=qty,
                    )

        picking = self.env['stock.picking'].create({
            'partner_id': self.partner_id.id,
            'picking_type_id': picking_type.id,
            'origin': self.name,
            'location_id': virtual_sorting_loc.id,
            'location_dest_id': stock_loc.id,
        })

        move_obj = self.env['stock.move']
        move_line_obj = self.env['stock.move.line']

        for line in self.sorted_product_ids:
            for bin_field in bin_fields:
                qty = getattr(line, bin_field)
                if qty and qty > 0:
                    move = move_obj.create({
                        'name': line.product_id.display_name,
                        'product_id': line.product_id.id,
                        'product_uom_qty': qty,
                        'product_uom': line.product_id.uom_id.id,
                        'picking_id': picking.id,
                        'location_id': virtual_sorting_loc.id,
                        'location_dest_id': stock_loc.id,
                    })

                    move_line_obj.create({
                        'move_id': move.id,
                        'product_id': line.product_id.id,
                        'product_uom_id': line.product_id.uom_id.id,
                        'qty_done': qty,
                        'location_id': virtual_sorting_loc.id,
                        'location_dest_id': stock_loc.id,
                        'picking_id': picking.id,
                    })

        picking.action_confirm()
        picking.button_validate()

        self.write({'stage': 'completed'})

        if self.total_recycled_weight < self.gross_weight:
            self.env['sorting.order'].create({
                'name': 'New',
                'is_auto_create': True,
                'partner_id': self.partner_id.id,
                'purchase_order_id': self.purchase_order_id.id if self.purchase_order_id else False,
                'gross_product_id': self.gross_product_id.id,
                'gross_weight': self.purchase_order_id.order_line[0].product_id.qty_available or 0.0,
                'lot_no_id': self.lot_no_id.id,
                'sorting_order_id': self.id,
            })

        return {}

    def action_show_sorting_order_receipts(self):
        self.ensure_one()
        action = self.env.ref("stock.action_picking_tree_all").read()[0]
        action['domain'] = [('origin', '=', self.name)]
        action['context'] = {'search_default_internal_picking': 1}
        return action

    @api.constrains('total_recycled_weight', 'gross_weight')
    def _check_recycled_vs_gross_weight(self):
        for record in self:
            if record.gross_weight <= 0:
                raise ValidationError(_("Gross weight must be greater than zero."))
            if record.total_recycled_weight > record.gross_weight:
                raise ValidationError(_("Total recycled weight cannot exceed gross weight"))

    def action_in_consume(self):
        for record in self:
            if not record.sorted_product_ids:
                    raise ValidationError(_("No product is selected in bins."))
            if not record.gross_product_id or record.gross_weight <= 0:
                raise ValidationError(_("Gross product and gross weight must be specified before consuming."))

            if not record.lot_no_id:
                raise ValidationError(_("Lot number is required to consume the gross product."))

            location_src = self.env.ref('stock.stock_location_stock')
            location_dest = self.env.ref('recycle_management.location_sorting_virtual')
            picking_type = self.env.ref('stock.picking_type_internal')

            picking = self.env['stock.picking'].create({
                'partner_id': record.partner_id.id,
                'picking_type_id': picking_type.id,
                'origin': record.name,
                'location_id': location_src.id,
                'location_dest_id': location_dest.id,
            })

            move = self.env['stock.move'].create({
                'name': record.name,
                'product_id': record.gross_product_id.id,
                'product_uom_qty': record.gross_weight,
                'product_uom': record.gross_product_id.uom_id.id,
                'picking_id': picking.id,
                'location_id': location_src.id,
                'location_dest_id': location_dest.id,
                'origin': record.name,
            })

            picking.action_confirm()
            picking.action_assign()

            for move_line in move.move_line_ids:
                move_line.lot_id = record.lot_no_id.id
                move_line.qty_done = record.gross_weight

            picking.button_validate()
            record.stage = 'in_process'

            return {
                'type': 'ir.actions.act_window',
                'res_model': 'sorting.order',
                'view_mode': 'form',
                'res_id': record.id,
                'target': 'current',
            }

    def action_view_stock_moves(self):
        return {
            'type': 'ir.actions.act_window',
            'name': 'Stock Moves',
            'res_model': 'stock.move',
            'view_mode': 'list,form',
            'domain': [('origin', '=', self.name)],
            'context': {'search_default_done': 1},
        }

    @api.model
    def action_download_excel(self):
        output = io.BytesIO()
        workbook = xlsxwriter.Workbook(output)
        active_ids = self.env.context.get('active_ids', [])
        records = self.browse(active_ids)

        self._create_detailed_report_sheet(workbook, records)

        workbook.close()
        output.seek(0)

        file_data = base64.b64encode(output.read())
        output.close()

        attachment = self.env['ir.attachment'].create({
            'name': "Sorting Order Report.xlsx",
            'type': 'binary',
            'datas': file_data,
            'store_fname': 'Sorting Order Report.xlsx',
            'res_model': 'sorting.order',
            'res_id': False,
        })

        return {
            'type': 'ir.actions.act_url',
            'url': f'/web/content/{attachment.id}?download=true',
            'target': 'self',
        }

    def _create_detailed_report_sheet(self, workbook, records):
        worksheet1 = workbook.add_worksheet('Detailed Report')
        worksheet1.set_column(0, 0, 20)
        worksheet1.set_column(1, 1, 20)
        worksheet1.set_column(2, 2, 30)
        worksheet1.set_column(3, 3, 15)
        worksheet1.set_column(4, 4, 10)
        worksheet1.set_column(5, 5, 20)
        worksheet1.set_column(6, 6, 25)
        worksheet1.set_column(7, 7, 20)

        headers = [
            'Vendor Name',
            'Sorting order No.',
            'Trash Product',
            'Trash Qty',
            'UOM',
            'Recycle waste',
            'Recycle waste Percentage',
            'Non Useable Waste',
        ]

        header_format = workbook.add_format({
            'font_color': 'black',
            'bold': True,
            'border': 1,
        })
        for col_num, header in enumerate(headers):
            worksheet1.write(0, col_num, header, header_format)

        data_format = workbook.add_format({'border': 1})
        percentage_format = workbook.add_format({'num_format': '0.00%',
                                                 'border': 1})

        current_row = 1
        for record in records:
            vendor_name = record.partner_id.name or ''
            sorting_order_no = record.name or ''
            worksheet1.write(current_row, 0, vendor_name, data_format)
            worksheet1.write(current_row, 1, sorting_order_no, data_format)
            worksheet1.write(current_row, 2, record.gross_product_id.display_name or '', data_format)
            worksheet1.write(current_row, 3, record.gross_weight, data_format)
            worksheet1.write(current_row, 4, record.gross_product_id.uom_id.name or '', data_format)
            worksheet1.write(current_row, 5, record.total_recycled_weight or '', data_format)
            worksheet1.write(current_row, 6, f'{record.recycled_percentage}%', percentage_format)
            worksheet1.write(current_row, 7, record.scrap_weight, data_format)
            current_row += 1

class SortedProduct(models.Model):
    _name = 'sorting.product'
    _description = 'Sorting Product'

    sorting_order_id = fields.Many2one('sorting.order', string="Sorting Order", ondelete="cascade")
    product_id = fields.Many2one('product.product', string="Product",  domain=[('is_from_so', '=', True)], required=True)
    bin_a = fields.Integer(string="BIN A")
    bin_b = fields.Integer(string="BIN B")
    bin_c = fields.Integer(string="BIN C")
    bin_d = fields.Integer(string="BIN D")
    bin_e = fields.Integer(string="BIN E")
    bin_f = fields.Integer(string="BIN F")
    bin_g = fields.Integer(string="BIN G")
    bin_h = fields.Integer(string="BIN H")
    bin_i = fields.Integer(string="BIN I")
    bin_j = fields.Integer(string="BIN J")


    @api.onchange('bin_a', 'bin_b', 'bin_c', 'bin_d', 'bin_e', 'bin_f', 'bin_g', 'bin_h', 'bin_i', 'bin_j')
    def _check_only_one_bin_filled(self):
        for record in self:
            bins = [
                record.bin_a, record.bin_b, record.bin_c, record.bin_d, record.bin_e,
                record.bin_f, record.bin_g, record.bin_h, record.bin_i, record.bin_j
            ]

            if any(val is not None and val < 0 for val in bins):
                raise ValidationError(_("BIN values cannot be negative."))

            filled_bins_count = sum(1 for val in bins if val and val > 0)
            if filled_bins_count > 1:
                raise ValidationError(_("You can only enter a value in one BIN field for each product."))

            gross_weight = record.sorting_order_id.gross_weight or 0.0
            if any(val and val > gross_weight for val in bins):
                raise ValidationError(_("BIN value cannot be greater than the Gross Weight."))

    @api.constrains('bin_a', 'bin_b', 'bin_c', 'bin_d', 'bin_e', 'bin_f', 'bin_g', 'bin_h', 'bin_i', 'bin_j')
    def _check_bins(self):
        for record in self:
            bins = [
                record.bin_a, record.bin_b, record.bin_c, record.bin_d, record.bin_e,
                record.bin_f, record.bin_g, record.bin_h, record.bin_i, record.bin_j
            ]

            filled_bins_count = sum(1 for val in bins if val and val > 0)
            if filled_bins_count == 0:
                raise ValidationError(_("At least one BIN field must be filled for the product you selected."))