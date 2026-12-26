from odoo import models, fields


class StockMove(models.Model):
    _name = 'humanitarian.stock.move'
    _description = 'Рух товару на складі'
    _order = 'id desc'

    product_id = fields.Many2one('humanitarian.product', string='Товар', required=True)
    request_id = fields.Many2one('humanitarian.request', string='Заявка')
    quantity = fields.Float(string='Кількість', required=True)
    move_type = fields.Selection(
        [('out', 'Видача'), ('in', 'Повернення')],
        string='Тип', required=True,
    )
    user_id = fields.Many2one('res.users', string='Хто', default=lambda self: self.env.user)
    date = fields.Datetime(string='Коли', default=fields.Datetime.now)
