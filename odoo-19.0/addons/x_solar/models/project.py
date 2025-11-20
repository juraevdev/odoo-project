from odoo import models, fields, api
from odoo.exceptions import ValidationError


class ProjectProject(models.Model):
    _name = 'x_solar.project'
    _description = 'X-Solar Loyiha'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'create_date desc'

    name = fields.Char(
        string='Loyiha nomi',
        required=True,
        tracking=True
    )
    
    partner_id = fields.Many2one(
        'res.partner',
        string='Mijoz',
        required=True,
        tracking=True
    )
    
    user_id = fields.Many2one(
        'res.users',
        string='Mas\'ul',
        default=lambda self: self.env.user,
        tracking=True
    )
    
    date = fields.Date(
        string='Boshlanish sanasi',
        default=fields.Date.context_today,
        tracking=True
    )
    
    active = fields.Boolean(string='Faol', default=True)
    
    contract_amount = fields.Monetary(
        string='Kontrakt summasi',
        currency_field='currency_id',
        help='Mijoz bilan tuzilgan to\'liq kontrakt summasi',
        tracking=True
    )
    
    sale_order_id = fields.Many2one(
        'sale.order',
        string='Savdo buyurtmasi',
        help='Ushbu loyiha bilan bog\'liq savdo buyurtmasi'
    )
    
    currency_id = fields.Many2one(
        'res.currency',
        string='Valyuta',
        default=lambda self: self.env.company.currency_id
    )
    
    total_product_cost = fields.Monetary(
        string='Mahsulotlar xarajati',
        compute='_compute_costs',
        store=True,
        currency_field='currency_id'
    )
    
    total_expense = fields.Monetary(
        string='Boshqa xarajatlar',
        compute='_compute_costs',
        store=True,
        currency_field='currency_id'
    )
    
    total_cost = fields.Monetary(
        string='Jami xarajat',
        compute='_compute_costs',
        store=True,
        currency_field='currency_id'
    )
    
    profit_amount = fields.Monetary(
        string='Foyda',
        compute='_compute_profit',
        store=True,
        currency_field='currency_id'
    )
    
    profit_percentage = fields.Float(
        string='Foyda foizi',
        compute='_compute_profit',
        store=True
    )
    
    state = fields.Selection([
        ('draft', 'Qoralama'),
        ('confirm', 'Tasdiqlangan'),
        ('in_progress', 'Jarayonda'),
        ('done', 'Tugallangan'),
        ('cancel', 'Bekor qilingan'),
    ], string='Holat', default='draft', tracking=True)
    
    task_ids = fields.One2many(
        'x_solar.task',
        'project_id',
        string='Vazifalar'
    )
    
    task_count = fields.Integer(
        string='Vazifalar soni',
        compute='_compute_task_count'
    )
    
    description = fields.Html(string='Tavsif')
    
    company_id = fields.Many2one(
        'res.company',
        string='Kompaniya',
        default=lambda self: self.env.company
    )
    
    @api.depends('task_ids')
    def _compute_task_count(self):
        for project in self:
            project.task_count = len(project.task_ids)
    
    @api.depends('sale_order_id', 'sale_order_id.order_line', 'sale_order_id.order_line.purchase_price')
    def _compute_costs(self):
        for project in self:
            product_cost = 0.0
            if project.sale_order_id:
                for line in project.sale_order_id.order_line:
                    product_cost += line.purchase_price * line.product_uom_qty
            
            project.total_product_cost = product_cost
            
            expenses = self.env['hr.expense'].search([
                ('x_project_id', '=', project.id),
                ('state', '=', 'done')
            ])
            project.total_expense = sum(expenses.mapped('total_amount'))
            
            project.total_cost = project.total_product_cost + project.total_expense
    
    @api.depends('contract_amount', 'total_cost')
    def _compute_profit(self):
        for project in self:
            project.profit_amount = project.contract_amount - project.total_cost
            
            if project.contract_amount > 0:
                project.profit_percentage = (project.profit_amount / project.contract_amount) * 100
            else:
                project.profit_percentage = 0.0
    
    @api.constrains('contract_amount')
    def _check_contract_amount(self):
        for project in self:
            if project.contract_amount < 0:
                raise ValidationError('Kontrakt summasi manfiy bo\'lishi mumkin emas!')
    
    def action_view_expenses(self):
        self.ensure_one()
        return {
            'name': 'Loyiha xarajatlari',
            'type': 'ir.actions.act_window',
            'res_model': 'hr.expense',
            'view_mode': 'tree,form',
            'domain': [('x_project_id', '=', self.id)],
            'context': {'default_x_project_id': self.id}
        }
    
    def action_view_tasks(self):
        self.ensure_one()
        return {
            'name': 'Loyiha vazifalari',
            'type': 'ir.actions.act_window',
            'res_model': 'x_solar.task',
            'view_mode': 'tree,form',
            'domain': [('project_id', '=', self.id)],
            'context': {'default_project_id': self.id}
        }
    
    def action_confirm(self):
        self.write({'state': 'confirm'})
    
    def action_start(self):
        self.write({'state': 'in_progress'})
    
    def action_done(self):
        self.write({'state': 'done'})
    
    def action_cancel(self):
        self.write({'state': 'cancel'})
    
    def action_draft(self):
        self.write({'state': 'draft'})


class ProjectTask(models.Model):
    _name = 'x_solar.task'
    _description = 'X-Solar Vazifa'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'date_deadline, priority desc'
    
    name = fields.Char(
        string='Vazifa nomi',
        required=True,
        tracking=True
    )
    
    project_id = fields.Many2one(
        'x_solar.project',
        string='Loyiha',
        required=True,
        ondelete='cascade'
    )
    
    user_id = fields.Many2one(
        'res.users',
        string='Mas\'ul',
        default=lambda self: self.env.user,
        tracking=True
    )
    
    date_deadline = fields.Date(
        string='Muddat',
        tracking=True
    )
    
    description = fields.Html(string='Tavsif')
    
    priority = fields.Selection([
        ('0', 'Past'),
        ('1', 'Normal'),
        ('2', 'Yuqori'),
        ('3', 'Juda yuqori'),
    ], string='Prioritet', default='1')
    
    state = fields.Selection([
        ('todo', 'Bajarilishi kerak'),
        ('in_progress', 'Jarayonda'),
        ('done', 'Bajarildi'),
        ('cancel', 'Bekor qilingan'),
    ], string='Holat', default='todo', tracking=True)
    
    active = fields.Boolean(string='Faol', default=True)
    
    attachment_count = fields.Integer(
        string='Fayllar soni',
        compute='_compute_attachment_count'
    )
    
    company_id = fields.Many2one(
        'res.company',
        string='Kompaniya',
        default=lambda self: self.env.company
    )
    
    def _compute_attachment_count(self):
        for task in self:
            task.attachment_count = self.env['ir.attachment'].search_count([
                ('res_model', '=', 'x_solar.task'),
                ('res_id', '=', task.id)
            ])
    
    def action_view_attachments(self):
        self.ensure_one()
        return {
            'name': 'Fayllar va fotolar',
            'type': 'ir.actions.act_window',
            'res_model': 'ir.attachment',
            'view_mode': 'kanban,tree,form',
            'domain': [('res_model', '=', 'x_solar.task'), ('res_id', '=', self.id)],
            'context': {
                'default_res_model': 'x_solar.task',
                'default_res_id': self.id
            }
        }
    
    def action_start(self):
        self.write({'state': 'in_progress'})
    
    def action_done(self):
        self.write({'state': 'done'})
    
    def action_cancel(self):
        self.write({'state': 'cancel'})