from odoo import fields, models, api, _


class AccountInvoiceLine(models.Model):
    _inherit = 'account.invoice.line'

    l10n_hr_kpd_id = fields.Many2one(comodel_name='l10n.hr.kpd', string="KPD Code", compute='_compute_l10n_hr_kpd_id',
                                     store=True, readonly=False, domain=[('type', '=', '6')])
    l10n_hr_kpd_reference_date = fields.Date(
        string="KPD Reference Date", compute='_compute_l10n_hr_kpd_reference_date',
        store=False,
    )
    l10n_hr_kpd_is_valid_on_invoice = fields.Boolean(
        string="KPD Valid on Invoice", compute='_compute_l10n_hr_kpd_validity',
        store=False,
    )
    l10n_hr_kpd_warning = fields.Char(
        string="KPD Warning", compute='_compute_l10n_hr_kpd_validity',
        store=False,
    )

    @api.depends('product_id')
    def _compute_l10n_hr_kpd_id(self):
        for line in self:
            company = line.invoice_id.company_id
            kpd = line.product_id.with_context(force_company=company and company.id or False).l10n_hr_property_kpd_id
            if not kpd:
                kpd = line.product_id.categ_id.l10n_hr_kpd_id
                if not kpd and line.product_id.categ_id:
                    parent_categories = self.env['product.category'].search(
                        [('id', 'parent_of', line.product_id.categ_id.id),
                         ('l10n_hr_kpd_id', '!=', False)],
                        order='parent_id ASC'
                    )
                    kpd = fields.first(parent_categories).l10n_hr_kpd_id
            line.l10n_hr_kpd_id = kpd.id

    @api.depends('invoice_id.date_invoice', 'invoice_id.date')
    def _compute_l10n_hr_kpd_reference_date(self):
        for line in self:
            invoice = line.invoice_id
            line.l10n_hr_kpd_reference_date = (
                (invoice and (invoice.date_invoice or invoice.date))
                or fields.Date.context_today(line)
            )

    def _l10n_hr_kpd_get_warning(self, reference_date=None):
        self.ensure_one()
        kpd = self.l10n_hr_kpd_id
        if not kpd:
            return False
        date = reference_date or self.l10n_hr_kpd_reference_date or fields.Date.context_today(self)
        return kpd._l10n_hr_kpd_validity_warning(date)

    @api.depends('l10n_hr_kpd_id', 'l10n_hr_kpd_id.date_start', 'l10n_hr_kpd_id.date_end',
                 'l10n_hr_kpd_reference_date')
    def _compute_l10n_hr_kpd_validity(self):
        for line in self:
            warning = line._l10n_hr_kpd_get_warning()
            line.l10n_hr_kpd_is_valid_on_invoice = not bool(warning)
            line.l10n_hr_kpd_warning = warning or False

    @api.onchange('l10n_hr_kpd_id')
    def _onchange_l10n_hr_kpd_id_warning(self):
        for line in self:
            warning = line._l10n_hr_kpd_get_warning()
            if warning:
                return {
                    'warning': {
                        'title': _("Invalid KPD code"),
                        'message': warning,
                    }
                }
