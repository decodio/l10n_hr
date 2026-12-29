# -*- coding: utf-8 -*-
from odoo import SUPERUSER_ID, api
from odoo.modules.module import get_module_resource
from odoo.tools.translate import PoFile

# English names corrected by Commission Delegated Regulation (EU) 2026/880
# and applied to KPD 2025 in NN 119/2026 (effective 2027-01-01).
EN_NAMES = {
    '06.2': 'Natural gas, liquefied or in gaseous state; natural gas condensates',
    '06.20': 'Natural gas, liquefied or in gaseous state; natural gas condensates',
    '06.20.0': 'Natural gas, liquefied or in gaseous state; natural gas condensates',
    '06.20.00': 'Natural gas, liquefied or in gaseous state; natural gas condensates',
    '11.03': 'Other fermented beverages (e.g. cider, perry, mead); mixtures of fermented beverages and mixtures of fermented beverages with non-alcoholic beverages',
    '11.03.1': 'Other fermented beverages (e.g. cider, perry, mead); mixtures of fermented beverages and mixtures of fermented beverages with non-alcoholic beverages',
    '11.03.10': 'Other fermented beverages (e.g. cider, perry, mead); mixtures of fermented beverages and mixtures of fermented beverages with non-alcoholic beverages',
    '11.03.9': 'Sub-contracted operations as part of manufacturing of other fermented beverages (e.g. cider, perry, mead), mixtures of fermented beverages and mixtures of fermented beverages with non-alcoholic beverages',
    '11.03.99': 'Sub-contracted operations as part of manufacturing of other fermented beverages (e.g. cider, perry, mead), mixtures of fermented beverages and mixtures of fermented beverages with non-alcoholic beverages',
    '15.12': 'Luggage, handbags, saddlery and harness of any materials; other articles of leather',
    '15.12.1': 'Luggage, handbags, saddlery and harness of any materials; other articles of leather',
    '15.12.9': 'Sub-contracted operations as part of manufacturing of luggage, handbags, saddlery and harness of any materials and other articles of leather',
    '15.12.99': 'Sub-contracted operations as part of manufacturing of luggage, handbags, saddlery and harness of any materials and other articles of leather',
    '16.1': 'Wood, sawn and planed; processed and finished wood',
    '16.11.3': 'Other wood, unworked or untreated',
    '16.12': 'Processed and finished wood',
    '16.28.9': 'Manufacturing services of other products of wood and articles of cork, straw and plaiting materials except furniture; sub-contracted operations as part of manufacturing of other products of wood and articles of cork, straw and plaiting materials except furniture',
    '16.28.91': 'Manufacturing services of other products of wood and articles of cork, straw and plaiting materials except furniture',
    '16.28.99': 'Sub-contracted operations as part of manufacturing of other products of wood and articles of cork, straw and plaiting materials except furniture',
    '17.22.12': 'Sanitary towels and tampons, napkins and napkin liners and similar sanitary articles and articles of apparel and clothing accessories, of paper pulp, paper, cellulose wadding or webs of cellulose fibres',
    '19.20.24': 'Light oils and preparations, of petroleum or bituminous minerals n.e.c.',
    '22.11.9': 'Sub-contracted operations as part of manufacturing of rubber tyres and tubes, retreading and rebuilding of rubber tyres',
    '22.11.99': 'Sub-contracted operations as part of manufacturing of rubber tyres and tubes, retreading and rebuilding of rubber tyres',
    '22.23.9': 'Sub-contracted operations as part of manufacturing of doors, windows and their frames and thresholds for doors, shutters, blinds and similar articles and parts thereof, of plastics',
    '22.23.99': 'Sub-contracted operations as part of manufacturing of doors, windows and their frames and thresholds for doors, shutters, blinds and similar articles and parts thereof, of plastics',
    '23.99.19': 'Other miscellaneous non-metallic mineral products n.e.c.',
    '24.10.14': 'Granules and powders, of pig iron, spiegeleisen, iron or steel',
    '24.46.9': 'Sub-contracted operations as part of manufacturing of natural uranium and its compounds and alloys, dispersions, ceramic products and mixtures containing natural uranium or natural uranium compounds',
    '24.46.99': 'Sub-contracted operations as part of manufacturing of natural uranium and its compounds and alloys, dispersions, ceramic products and mixtures containing natural uranium or natural uranium compounds',
    '25.21': 'Radiators for central heating; superheated water and vapour generating boilers, auxiliary plant and vapour power units; nuclear reactors',
    '25.21.1': 'Radiators for central heating; superheated water and vapour generating boilers, auxiliary plant and vapour power units',
    '25.21.9': 'Sub-contracted operations as part of manufacturing of radiators for central heating, superheated water and vapour generating boilers, auxiliary plant and vapour power units and nuclear reactors',
    '25.21.99': 'Sub-contracted operations as part of manufacturing of radiators for central heating, superheated water and vapour generating boilers, auxiliary plant and vapour power units and nuclear reactors',
    '28.21.18': 'Parts of ovens, furnaces and permanent household heating equipment, excluding parts for central heating boilers',
    '28.25.13': 'Refrigeration and freezing equipment',
    '28.30.7': 'Other agricultural and forestry machinery',
    '28.30.79': 'Other agricultural and forestry machinery n.e.c.',
    '28.41.24': 'Machine tools for planing, sawing, cutting-off and other machine tools working by removing metal',
    '28.92.22': 'Self-propelled graders, levellers and scrapers',
    '28.93.15': 'Bakery and biscuit ovens and other non-domestic machinery, plant and equipment for making hot drinks or for cooking or heating food',
    '28.99.3': 'Other miscellaneous special-purpose machinery n.e.c.',
    '29.20.9': 'Sub-contracted operations as part of manufacturing of bodies and coachwork for motor vehicles, trailers and semi-trailers',
    '29.20.99': 'Sub-contracted operations as part of manufacturing of bodies and coachwork for motor vehicles, trailers and semi-trailers',
    '32.99.16': 'Date, sealing or numbering stamps and the like; typewriter or similar ribbons; ink-pads',
    '35.21.01': 'Manufactured gas from non-renewable sources, for energy supply',
    '46.11.09': 'Wholesale trade services on a fee or contract basis of agricultural raw materials, textile raw materials and semi-finished goods n.e.c.',
    '46.49.1': 'Wholesale trade services of other household articles',
    '46.49.19': 'Wholesale trade services of other household articles n.e.c.',
    '47.52.09': 'Retail sale services of building materials n.e.c.',
    '49.41.1': 'Road transport services of goods',
    '58.11.11': 'Printed educational, professional, technical and scholarly books',
    '58.19.3': 'Licensing services for other printed matter and for other online content, other than directories and mailing lists',
    '58.19.30': 'Licensing services for other printed matter and for other online content, other than directories and mailing lists',
    '58.21.41': 'Licensing services for the right to reproduce, distribute or use computer games',
    '58.21.42': 'Licensing services for the right to do or to authorise adaptation, arrangement or any other alteration of computer games',
    '58.21.5': 'Intermediation services for publishing of computer games',
    '58.21.50': 'Intermediation services for publishing of computer games',
    '58.29.41': 'Licensing services for the right to reproduce, distribute or use computer software other than computer games',
    '58.29.42': 'Licensing services for the right to do or to authorise adaptation, arrangement or any other alteration of computer software other than computer games',
    '60.20.2': 'Originals of complete television channel programmes',
    '60.20.20': 'Originals of complete television channel programmes',
    '61.10.9': 'Satellite telecommunication services',
    '61.10.90': 'Satellite telecommunication services',
    '63.10.2': 'Crypto assets without corresponding liability and issuing services thereof',
    '64.99.04': 'Issuing and trading services on own account of crypto assets with a corresponding liability',
    '66.11': 'Services related to the administration of financial markets, other than by central banks',
    '66.11.0': 'Services related to the administration of financial markets, other than by central banks',
    '66.11.02': 'Financial market regulatory services other than by central banks',
    '66.19.1': 'Processing and clearing office services for financial transactions',
    '66.19.11': 'Processing services of securities transactions',
    '66.19.12': 'Services of mobile money operators and digital wallets utilising financial information',
    '66.19.13': 'Services related to processing of other financial transactions',
    '69.20.29': 'Accounting services n.e.c.',
    '78.20.14': 'Temporary employment agency services of the supply of transport, warehousing or logistics personnel',
    '85.32.1': 'Vocational lower secondary education services',
    '85.32.11': 'Online vocational lower secondary education services',
    '85.32.12': 'Other vocational lower secondary education services',
    '85.32.2': 'Vocational upper secondary education services',
    '85.32.21': 'Online vocational upper secondary education services',
    '85.32.22': 'Other vocational upper secondary education services',
    '85.33.03': 'Online post-secondary non-tertiary vocational education services',
    '85.33.04': 'Other post-secondary non-tertiary vocational education services',
    '93.19.01': 'Sports and sports event promotion services',
    '93.19.03': 'Support services related to sports',
    '93.19.09': 'Other sports services n.e.c.',
    '96.21': 'Hairdressing and barber services; human hair, unworked',
    '96.99.03': 'Other coin-operated machine services for personal services',
    '97.00.03': 'Services of households as employers of domestic personnel providing assistance services for adults with disabilities, without medical care',
    'K': 'TELECOMMUNICATION, COMPUTER PROGRAMMING, CONSULTING, COMPUTING INFRASTRUCTURE AND OTHER INFORMATION SERVICES',
}

# KPD 2025 codes deleted by NN 119/2026 (effective 2027-01-01).
DELETED_CODES = [
    '01.27.09',
    '06.10.11',
    '06.10.12',
    '16.11.31',
    '16.11.32',
    '16.11.33',
    '16.12.0',
    '16.12.00',
    '42.99.23',
    '60.20.11',
    '60.20.12',
    '60.20.13',
    '63.10.20',
    '63.10.3',
    '63.10.31',
    '63.10.32',
    '66.12.04',
    '66.19.14',
    '68.32.04',
]

# Existing KPD 2025 codes whose Croatian names changed in NN 119/2026, plus
# the codes inserted on 2027-01-01 whose hr_HR translations must be created.
UPDATED_CODES = [
    '01.24.29',
    '02.30.3',
    '02.30.30',
    '06.10.10',
    '06.2',
    '06.20',
    '06.20.0',
    '06.20.00',
    '10.73.11',
    '11.03',
    '11.03.1',
    '11.03.10',
    '11.03.9',
    '11.03.99',
    '15.12',
    '15.12.1',
    '15.12.9',
    '15.12.99',
    '16.1',
    '16.11.3',
    '16.11.30',
    '16.12',
    '16.12.1',
    '16.12.10',
    '16.12.9',
    '16.12.99',
    '16.28.9',
    '16.28.91',
    '16.28.99',
    '17.22.12',
    '19.20.22',
    '19.20.24',
    '19.20.26',
    '22.11.9',
    '22.11.99',
    '22.23.9',
    '22.23.99',
    '23.99.19',
    '24.10.14',
    '24.45.11',
    '24.46.9',
    '24.46.99',
    '25.21',
    '25.21.1',
    '25.21.9',
    '25.21.99',
    '25.51.01',
    '25.51.02',
    '27.40.13',
    '28.21.18',
    '28.25.13',
    '28.30.7',
    '28.30.79',
    '28.41.24',
    '28.92.22',
    '28.93.15',
    '28.99.3',
    '29.20.9',
    '29.20.99',
    '32.99.16',
    '35.21.01',
    '43.31',
    '43.31.0',
    '43.31.00',
    '46.11.09',
    '46.18.29',
    '46.21.19',
    '46.49.1',
    '46.49.19',
    '46.83.06',
    '46.83.08',
    '47.52.04',
    '47.52.09',
    '49.41.1',
    '58.11.11',
    '58.19.3',
    '58.19.30',
    '58.21.41',
    '58.21.42',
    '58.21.5',
    '58.21.50',
    '58.29.41',
    '58.29.42',
    '58.29.5',
    '58.29.50',
    '60.20.10',
    '60.20.2',
    '60.20.20',
    '61.10.9',
    '61.10.90',
    '63.10.2',
    '63.10.21',
    '63.10.22',
    '64.99.04',
    '64.99.05',
    '66.11',
    '66.11.0',
    '66.11.02',
    '66.19.1',
    '66.19.11',
    '66.19.12',
    '66.19.13',
    '68.11.01',
    '68.11.02',
    '68.11.03',
    '68.11.04',
    '68.11.05',
    '68.32.09',
    '69.20.29',
    '78.20.14',
    '85.32.1',
    '85.32.11',
    '85.32.12',
    '85.32.2',
    '85.32.21',
    '85.32.22',
    '85.33.03',
    '85.33.04',
    '85.52.03',
    '93.19.01',
    '93.19.03',
    '93.19.09',
    '96.21',
    '96.99.03',
    '97.00.03',
    'K',
]


def _load_hr_po_translations():
    """Return {xmlid: (source, translation)} for l10n.hr.kpd name terms."""
    po_path = get_module_resource('l10n_hr_kpd', 'i18n', 'hr.po')
    translations = {}
    if not po_path:
        return translations
    with open(po_path, 'rb') as po_file:
        for trans_type, name, res_id, src, value, _comments, _module in PoFile(po_file):
            if (trans_type == 'model' and name == 'l10n.hr.kpd,name'
                    and isinstance(res_id, str)
                    and res_id.startswith('l10n_hr_kpd.')):
                translations[res_id] = (src, value)
    return translations


def migrate(cr, version):
    if not version:
        return

    env = api.Environment(cr, SUPERUSER_ID, {})
    kpd_model = env['l10n.hr.kpd'].sudo()

    # The KPD records live in a noupdate="1" data file, so the updated XML is
    # not applied to existing records during a module upgrade. Update the
    # English source names and the deletion end dates explicitly.
    for code, name in EN_NAMES.items():
        kpd = kpd_model.search([('code', '=', code)], limit=1)
        if kpd:
            kpd.with_context(lang='en_US').write({'name': name})

    deleted = kpd_model.search([('code', 'in', DELETED_CODES)])
    if deleted:
        deleted.write({'date_end': '2026-12-31'})

    # Odoo 12 stores translations of plain Char fields in the legacy
    # ir_translation table (the l10n_hr_kpd.name column holds the en_US
    # source). The module update loader does not overwrite existing
    # ir_translation rows for noupdate records, so update/create the changed
    # and newly inserted hr_HR rows here from the authoritative PO file.
    hr_lang = env['res.lang'].with_context(active_test=False).search(
        [('code', '=', 'hr_HR')], limit=1)
    if hr_lang:
        translations = _load_hr_po_translations()
        Translation = env['ir.translation'].sudo()
        for code in UPDATED_CODES:
            kpd = kpd_model.search([('code', '=', code)], limit=1)
            if not kpd:
                continue
            xmlid = 'l10n_hr_kpd.' + code.replace('.', '_')
            src_value = translations.get(xmlid)
            if not src_value:
                continue
            src, value = src_value
            existing = Translation.search([
                ('lang', '=', 'hr_HR'),
                ('type', '=', 'model'),
                ('name', '=', 'l10n.hr.kpd,name'),
                ('res_id', '=', kpd.id),
            ])
            if existing:
                existing.write({
                    'src': src,
                    'value': value,
                    'state': 'translated',
                    'module': 'l10n_hr_kpd',
                })
            else:
                Translation.create([{
                    'lang': 'hr_HR',
                    'type': 'model',
                    'name': 'l10n.hr.kpd,name',
                    'res_id': kpd.id,
                    'src': src,
                    'value': value,
                    'state': 'translated',
                    'module': 'l10n_hr_kpd',
                }])
        env['ir.translation'].clear_caches()
