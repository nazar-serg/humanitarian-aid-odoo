from odoo import models, fields, api
from odoo.exceptions import ValidationError


class AidProduct(models.Model):
    _name = 'humanitarian.product'
    _description = 'Товар на складі'

    name = fields.Char(string='Назва', required=True)
    stock_qty = fields.Float(string='Залишок на складі', default=0)
    _sql_constraints = [
        ('name_unique', 'unique(name)', 'Товар з такою назвою вже існує.'),
    ]

    @api.constrains('stock_qty')
    def _check_stock_qty(self):
        for product in self:
            if product.stock_qty < 0:
                raise ValidationError('Залишок на складі не може бути від’ємним.')
