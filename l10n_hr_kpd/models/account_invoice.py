from odoo import fields, models, api, _
from odoo.exceptions import ValidationError


class AccountInvoice(models.Model):
    _inherit = 'account.invoice'

    @api.model
    def invoice_line_move_line_get(self):
        res = super(AccountInvoice, self).invoice_line_move_line_get()
        for line_info in res:
            line_info['l10n_hr_kpd_id'] = self.invoice_line_ids.filtered(
                lambda line: line.id == line_info['invl_id']).l10n_hr_kpd_id.id
        return res

    @api.multi
    def _l10n_hr_kpd_check_validity(self):
        for invoice in self:
            if invoice.type not in ('out_invoice', 'out_refund'):
                continue
            company = invoice.company_id
            fiscal_country = getattr(company, 'account_fiscal_country_id', False)
            country = fiscal_country or company.country_id
            if not country or country.code != 'HR':
                continue
            errors = []
            invoice_date = invoice.date_invoice or invoice.date or fields.Date.context_today(invoice)
            for line in invoice.invoice_line_ids:
                if line.display_type or not line.l10n_hr_kpd_id:
                    continue
                warning = line._l10n_hr_kpd_get_warning(invoice_date)
                if warning:
                    line_name = line.name or (line.product_id.display_name if line.product_id else '') or ''
                    errors.append("- %s: %s" % (line_name, warning))
            if errors:
                raise ValidationError(_(
                    "Cannot post invoice %(invoice)s because it contains KPD code(s) not valid for the invoice date %(date)s:\n%(errors)s"
                ) % {
                    'invoice': invoice.display_name,
                    'date': fields.Date.to_string(invoice_date),
                    'errors': "\n".join(errors),
                })

    @api.multi
    def action_invoice_open(self):
        self._l10n_hr_kpd_check_validity()
        return super(AccountInvoice, self).action_invoice_open()
