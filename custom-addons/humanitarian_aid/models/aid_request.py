from odoo import models, fields, api
from odoo.exceptions import AccessError, UserError


class AidRequest(models.Model):
    _name = 'humanitarian.request'
    _description = 'Заявка на допомогу'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    name = fields.Char(string='Назва заявки', required=True)
    description = fields.Text(string='Опис, що потрібно')
    request_date = fields.Date(string='Дата заявки', default=fields.Date.today)
    beneficiary_id = fields.Many2one(comodel_name='res.partner', string='Отримувач')
    state = fields.Selection(
        [('draft', 'Чернетка'), ('approved', 'Схвалено'), ('delivered', 'Видано')],
        string='Статус',
        default='draft',
        tracking=True
    )
    line_ids = fields.One2many('humanitarian.request.line', 'request_id', string='Рядки заявки')
    total_quantity = fields.Float(string='Загальна кількість', compute='_compute_total_quantity')
    lines_count = fields.Integer(string='Кількість рядків', compute='_compute_lines_count')
    number = fields.Char(string='Номер', readonly=True, copy=False, default='Новий')
    delivered_by = fields.Many2one('res.users', string='Видав', readonly=True, copy=False)
    delivered_date = fields.Datetime(string='Дата видачі', readonly=True, copy=False)

    @api.depends('line_ids')
    def _compute_lines_count(self):
        for rec in self:
            rec.lines_count = len(rec.line_ids)

    @api.depends('line_ids.quantity')
    def _compute_total_quantity(self):
        for rec in self:
            rec.total_quantity = sum(line.quantity for line in rec.line_ids)

    def action_approve(self):
        if not self.env.user.has_group('humanitarian_aid.group_humanitarian_coordinator'):
            raise AccessError('Тільки координатор може схвалювати заявки.')

        for rec in self:
            rec.state = 'approved'

    def action_deliver(self):
        if not self.env.user.has_group('humanitarian_aid.group_humanitarian_issuer'):
            raise AccessError('Тільки співробітник групи «Видача» може видавати допомогу.')

        for rec in self:
            totals = {}

            for line in rec.line_ids:
                if not line.product_id:
                    raise UserError('У рядку не вибрано товар зі складу.')
                totals[line.product_id] = totals.get(line.product_id, 0) + line.quantity

            for product, needed in totals.items():
                if product.stock_qty < needed:
                    raise UserError(
                        f'Недостатньо товару «{product.name}»: '
                        f'на складі {product.stock_qty}, потрібно {needed}.'
                    )

            for product, needed in totals.items():
                product.stock_qty -= needed
                self.env['humanitarian.stock.move'].create({
                    'product_id': product.id,
                    'request_id': rec.id,
                    'quantity': needed,
                    'move_type': 'out',
                })

            rec.state = 'delivered'

            rec.delivered_by = self.env.user
            rec.delivered_date = fields.Datetime.now()

    def action_reset(self):
        if not self.env.user.has_group('humanitarian_aid.group_humanitarian_issuer') and not self.env.user.has_group(
                'humanitarian_aid.group_humanitarian_coordinator'):
            raise AccessError('Повертати заявку в чернетку можуть лише «Видача» та «Координатор».')

        for rec in self:
            if rec.state == 'delivered':
                totals = {}
                for line in rec.line_ids:
                    totals[line.product_id] = totals.get(line.product_id, 0) + line.quantity
                for product, qty in totals.items():
                    product.stock_qty += qty
                    self.env['humanitarian.stock.move'].create({
                        'product_id': product.id,
                        'request_id': rec.id,
                        'quantity': qty,
                        'move_type': 'in',
                    })

            rec.state = 'draft'

            rec.delivered_by = False
            rec.delivered_date = False

    def unlink(self):
        for rec in self:
            if rec.state != 'draft':
                raise UserError('Видалити можна лише заявку в статусі “Чернетка”')
        return super().unlink()

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if not vals.get('number') or vals['number'] == 'Новий':
                vals['number'] = self.env['ir.sequence'].next_by_code('humanitarian.request') or 'Новий'
        return super().create(vals_list)
