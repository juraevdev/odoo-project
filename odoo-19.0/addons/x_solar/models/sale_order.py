from odoo import models, fields, api


class SaleOrder(models.Model):
    _inherit = 'sale.order'
    
    project_id = fields.Many2one(
        'project.project',
        string='Loyiha',
        help='Ushbu savdo buyurtmasiga tegishli loyiha'
    )
    
    total_profit = fields.Monetary(
        string='Kutilayotgan foyda',
        compute='_compute_total_profit',
        store=True,
        currency_field='currency_id'
    )
    
    profit_percentage = fields.Float(
        string='Foyda foizi',
        compute='_compute_total_profit',
        store=True
    )
    
    @api.depends('order_line.price_subtotal', 'order_line.purchase_price', 'order_line.product_uom_qty')
    def _compute_total_profit(self):
        for order in self:
            total_cost = 0.0
            total_price = 0.0
            
            for line in order.order_line:
                total_cost += line.purchase_price * line.product_uom_qty
                total_price += line.price_subtotal
            
            order.total_profit = total_price - total_cost
            
            if total_price > 0:
                order.profit_percentage = (order.total_profit / total_price) * 100
            else:
                order.profit_percentage = 0.0
    
    def action_create_project(self):
        self.ensure_one()
        
        if self.project_id:
            return {
                'type': 'ir.actions.act_window',
                'res_model': 'project.project',
                'res_id': self.project_id.id,
                'view_mode': 'form',
                'target': 'current',
            }
        
        project = self.env['project.project'].create({
            'name': f"{self.partner_id.name} - {self.name}",
            'partner_id': self.partner_id.id,
            'sale_order_id': self.id,
            'contract_amount': self.amount_total,
            'user_id': self.user_id.id,
        })
        
        self.project_id = project.id
        
        return {
            'type': 'ir.actions.act_window',
            'res_model': 'project.project',
            'res_id': project.id,
            'view_mode': 'form',
            'target': 'current',
        }


class SaleOrderLine(models.Model):
    _inherit = 'sale.order.line'
    
    purchase_price = fields.Float(
        string='Xarajat narxi',
        digits='Product Price',
        help='Mahsulotning xarajat narxi'
    )
    
    line_profit = fields.Monetary(
        string='Qator foydasi',
        compute='_compute_line_profit',
        store=True,
        currency_field='currency_id'
    )
    
    line_profit_percentage = fields.Float(
        string='Foyda foizi',
        compute='_compute_line_profit',
        store=True
    )
    
    @api.depends('price_subtotal', 'purchase_price', 'product_uom_qty')
    def _compute_line_profit(self):
        for line in self:
            total_cost = line.purchase_price * line.product_uom_qty
            line.line_profit = line.price_subtotal - total_cost
            
            if line.price_subtotal > 0:
                line.line_profit_percentage = (line.line_profit / line.price_subtotal) * 100
            else:
                line.line_profit_percentage = 0.0
    
    @api.onchange('product_id')
    def _onchange_product_id_set_purchase_price(self):
        if self.product_id:
            self.purchase_price = self.product_id.standard_price