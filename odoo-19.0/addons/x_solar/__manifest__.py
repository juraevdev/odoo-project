{
    'name': 'X-Solar Management',
    'version': '19.0.1.0.0',
    'category': 'Sales/CRM',
    'summary': 'X-Solar kompaniyasi uchun maxsus boshqaruv tizimi',
    'description': """
        X-Solar Management System
        =========================
        * Loyiha foydasini avtomatik hisoblash
        * Kontrakt va xarajatlarni boshqarish
        * Kompaniya moliyaviy holatini kuzatish
        * Maxsus dashboard va hisobotlar
        * Oylik va yillik statistika
    """,
    'author': 'X-Solar',
    'website': 'https://x-solar.uz',
    'license': 'LGPL-3',
    'depends': [
        'base',
        'sale_management',
        'account',
        'hr_expense',
        'crm',
    ],
    'data': [
        'security/ir.model.access.csv',
        'views/project_views.xml',
        'views/sale_order_views.xml',
        'views/expense_category_views.xml',
        'views/company_financial_views.xml',
        'views/dashboard_views.xml',
        'views/menu_views.xml',
        'reports/project_profit_report.xml',
    ],
    'demo': [],
    'installable': True,
    'application': True,
    'auto_install': False,
}