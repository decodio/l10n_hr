KPD Classification
====================
Implemented based on:
    * Klasus - https://web.dzs.hr/App/klasus/

#### How to prepare .xml data for importing in Odoo?
- Prepare the .csv file with name kpd_classification.csv
- The .csv file has to be formatted in the same way as kpd_classification.csv is formatted
  (it is important to keep parent-child order of data!)
- `date_start` is required; `date_end` is optional and marks a code that is no longer valid
  (e.g. KPD 2025 codes deleted by NN 119/2026 from 2027-01-01 have `date_end` 2026-12-31)
- Run the convert_kpd.py file and choose the type of the output file (csv or xml)