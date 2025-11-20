from odoo import models, fields, api
from dateutil.relativedelta import relativedelta


class CompanyFinancialStatus(models.Model):
    _name = 'x_solar.company.financial'
    _description = 'Kompaniya Moliyaviy Holati'
    _order = 'date desc'
    
    name = fields.Char(string='Nomi', compute='_compute_name', store=True)
    date = fields.Date(string='Sana', required=True, default=fields.Date.context_today)
    period_type = fields.Selection([
        ('monthly', 'Oylik'),
        ('yearly', 'Yillik'),
    ], string='Davr turi', required=True, default='monthly')
    
    total_income = fields.Monetary(
        string='Umumiy tushum',
        compute='_compute_financial_status',
        store=True,
        currency_field='currency_id'
    )
    
    total_expense = fields.Monetary(
        string='Umumiy xarajat',
        compute='_compute_financial_status',
        store=True,
        currency_field='currency_id'
    )
    
    total_debt = fields.Monetary(
        string='Kompaniya qarzlari',
        help='Kompaniya to\'lashi kerak bo\'lgan qarzlar'
    )
    
    total_receivable = fields.Monetary(
        string='Qarzdorlar',
        compute='_compute_financial_status',
        store=True,
        currency_field='currency_id',
        help='Kompaniyaga to\'lanishi kerak bo\'lgan pullar'
    )
    
    current_status = fields.Monetary(
        string='Joriy oy holati',
        compute='_compute_financial_status',
        store=True,
        currency_field='currency_id',
        help='Tushum - Xarajat'
    )
    
    overall_status = fields.Monetary(
        string='Umumiy holat',
        compute='_compute_financial_status',
        store=True,
        currency_field='currency_id',
        help='Tushum - Xarajat - Qarzlar + Qarzdorlar'
    )
    
    currency_id = fields.Many2one(
        'res.currency',
        string='Valyuta',
        default=lambda self: self.env.company.currency_id
    )
    
    company_id = fields.Many2one(
        'res.company',
        string='Kompaniya',
        default=lambda self: self.env.company
    )
    
    @api.depends('date', 'period_type')
    def _compute_name(self):
        for record in self:
            if record.date:
                if record.period_type == 'monthly':
                    record.name = record.date.strftime('%B %Y')
                else:
                    record.name = record.date.strftime('%Y') + ' yil'
            else:
                record.name = 'Yangi'
    
    @api.depends('date', 'period_type', 'total_debt')
    def _compute_financial_status(self):
        for record in self:
            if record.period_type == 'monthly':
                date_from = record.date.replace(day=1)
                date_to = date_from + relativedelta(months=1, days=-1)
            else:   
                date_from = record.date.replace(month=1, day=1)
                date_to = record.date.replace(month=12, day=31)
            
            sale_orders = self.env['sale.order'].search([
                ('state', 'in', ['sale', 'done']),
                ('date_order', '>=', date_from),
                ('date_order', '<=', date_to),
                ('company_id', '=', record.company_id.id)
            ])
            record.total_income = sum(sale_orders.mapped('amount_total'))
            
            expenses = self.env['hr.expense'].search([
                ('state', '=', 'done'),
                ('date', '>=', date_from),
                ('date', '<=', date_to),
                ('company_id', '=', record.company_id.id)
            ])
            record.total_expense = sum(expenses.mapped('total_amount'))
            
            partners = self.env['res.partner'].search([
                ('company_id', '=', record.company_id.id)
            ])
            record.total_receivable = sum(partners.mapped('credit'))
            
            record.current_status = record.total_income - record.total_expense
            
            record.overall_status = (
                record.total_income - 
                record.total_expense - 
                record.total_debt + 
                record.total_receivable
            )
    
    def action_view_sale_orders(self):
        self.ensure_one()
        
        if self.period_type == 'monthly':
            date_from = self.date.replace(day=1)
            date_to = date_from + relativedelta(months=1, days=-1)
        else:
            date_from = self.date.replace(month=1, day=1)
            date_to = self.date.replace(month=12, day=31)
        
        return {
            'name': f'{self.name} - Savdo buyurtmalari',
            'type': 'ir.actions.act_window',
            'res_model': 'sale.order',
            'view_mode': 'tree,form',
            'domain': [
                ('date_order', '>=', date_from),
                ('date_order', '<=', date_to),
                ('state', 'in', ['sale', 'done'])
            ]
        }
    
    def action_view_expenses(self):
        self.ensure_one()
        
        if self.period_type == 'monthly':
            date_from = self.date.replace(day=1)
            date_to = date_from + relativedelta(months=1, days=-1)
        else:
            date_from = self.date.replace(month=1, day=1)
            date_to = self.date.replace(month=12, day=31)
        
        return {
            'name': f'{self.name} - Xarajatlar',
            'type': 'ir.actions.act_window',
            'res_model': 'hr.expense',
            'view_mode': 'tree,form',
            'domain': [
                ('date', '>=', date_from),
                ('date', '<=', date_to),
                ('state', '=', 'done')
            ]
        }