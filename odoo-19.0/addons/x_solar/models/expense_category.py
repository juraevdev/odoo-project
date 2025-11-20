# -*- coding: utf-8 -*-

from odoo import models, fields, api


class HrExpense(models.Model):
    _inherit = 'hr.expense'
    
    # Loyiha bilan bog'lash (X-Solar loyihasi)
    x_project_id = fields.Many2one(
        'x_solar.project',
        string='Loyiha',
        help='Ushbu xarajat qaysi loyihaga tegishli'
    )
    
    # Xarajat kategoriyasi (kengaytirilgan)
    expense_type = fields.Selection([
        ('fixed', 'O\'zgarmas kunlik xarajat'),
        ('variable', 'O\'zgaruvchan xarajat'),
        ('manager', 'Boshliq xarajatlari'),
        ('project', 'Loyiha xarajatlari'),
        ('other', 'Boshqa xarajatlar'),
    ], string='Xarajat turi', default='other', required=True)


class ExpenseCategory(models.Model):
    _name = 'x_solar.expense.category'
    _description = 'Xarajat Kategoriyasi'
    _order = 'sequence, name'
    
    name = fields.Char(string='Kategoriya nomi', required=True)
    code = fields.Char(string='Kod', help='Kategoriya kodi')
    sequence = fields.Integer(string='Tartib', default=10)
    
    expense_type = fields.Selection([
        ('fixed', 'O\'zgarmas kunlik'),
        ('variable', 'O\'zgaruvchan'),
        ('manager', 'Boshliq'),
        ('project', 'Loyiha'),
        ('other', 'Boshqa'),
    ], string='Tur', required=True, default='other')
    
    description = fields.Text(string='Tavsif')
    active = fields.Boolean(string='Faol', default=True)
    
    # Statistika
    total_amount = fields.Monetary(
        string='Jami summa',
        compute='_compute_statistics',
        currency_field='currency_id'
    )
    
    expense_count = fields.Integer(
        string='Xarajatlar soni',
        compute='_compute_statistics'
    )
    
    currency_id = fields.Many2one(
        'res.currency',
        string='Valyuta',
        default=lambda self: self.env.company.currency_id
    )
    
    @api.depends('expense_type')
    def _compute_statistics(self):
        """Kategoriya bo'yicha statistika"""
        for category in self:
            expenses = self.env['hr.expense'].search([
                ('expense_type', '=', category.expense_type),
                ('state', '=', 'done')
            ])
            category.total_amount = sum(expenses.mapped('total_amount'))
            category.expense_count = len(expenses)
    
    def action_view_expenses(self):
        """Kategoriya xarajatlarini ko'rish"""
        self.ensure_one()
        return {
            'name': f'{self.name} - Xarajatlar',
            'type': 'ir.actions.act_window',
            'res_model': 'hr.expense',
            'view_mode': 'tree,form',
            'domain': [('expense_type', '=', self.expense_type)],
            'context': {'default_expense_type': self.expense_type}
        }