from odoo import models, fields, api
from odoo.exceptions import UserError, ValidationError


class AidRequestLine(models.Model):
    _name = 'humanitarian.request.line'
    _description = 'Рядок заявки'

    request_id = fields.Many2one('humanitarian.request', string='Заявка', required=True, ondelete='cascade')
    product_id = fields.Many2one('humanitarian.product', string='Товар')
    product_name = fields.Char(string='Найменування')
    quantity = fields.Float(string='Кількість', default=1)

    def write(self, vals):
        for line in self:
            if line.request_id.state != 'draft':
                raise UserError('Рядки можна змінювати лише в заявці зі статусом «Чернетка».')
        return super().write(vals)

    def unlink(self):
        for line in self:
            if line.request_id.state != 'draft':
                raise UserError('Рядки можна видаляти лише в заявці зі статусом «Чернетка».')
        return super().unlink()

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            request = self.env['humanitarian.request'].browse(vals.get('request_id'))
            if request and request.state != 'draft':
                raise UserError('Рядки можна додавати лише в заявці зі статусом «Чернетка».')
        return super().create(vals_list)

    @api.constrains('quantity')
    def _check_quantity(self):
        for line in self:
            if line.quantity <= 0:
                raise ValidationError('Кількість у рядку має бути більшою за нуль.')
