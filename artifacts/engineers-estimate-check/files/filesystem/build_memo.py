#!/usr/bin/env python3
"""Build the memo to Callaway as a proper .docx file."""
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT

doc = Document()

# Base style
style = doc.styles['Normal']
style.font.name = 'Calibri'
style.font.size = Pt(10)

def add_heading(text, size=12, bold=True, space_before=10, space_after=4):
    p = doc.add_paragraph()
    r = p.add_run(text)
    r.bold = bold
    r.font.size = Pt(size)
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after = Pt(space_after)
    return p

def add_para(text, bold=False, italic=False, size=10, space_after=4):
    p = doc.add_paragraph()
    r = p.add_run(text)
    r.bold = bold
    r.italic = italic
    r.font.size = Pt(size)
    p.paragraph_format.space_after = Pt(space_after)
    return p

def add_bullet(text, bold_prefix=None):
    p = doc.add_paragraph(style='List Bullet')
    if bold_prefix:
        r = p.add_run(bold_prefix)
        r.bold = True
        r.font.size = Pt(10)
    r2 = p.add_run(text)
    r2.font.size = Pt(10)
    p.paragraph_format.space_after = Pt(2)
    return p

# Title block
p = doc.add_paragraph()
r = p.add_run('MEMORANDUM')
r.bold = True
r.font.size = Pt(14)
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_after = Pt(10)

# Memo header fields
header_fields = [
    ('TO:', 'Garrett Nokes, VP Land Development — Callaway Land Partners'),
    ('FROM:', 'Max Braddock, PM — Sundial Engineering & Survey'),
    ('DATE:', '10/31/2026'),
    ('RE:', 'Desert Sage Ranch Phase 3 — Section 2 (Storm Drain and Detention) plan check vs. Engineer\'s Estimate; corrected subtotal and revised bond figure'),
    ('JOB NO.:', '2201-03'),
    ('STATUS:', 'For your signature — do not release the Phase 3 estimate to the surety broker until signed.'),
]
for label, value in header_fields:
    p = doc.add_paragraph()
    r = p.add_run(label + ' ')
    r.bold = True
    r.font.size = Pt(10)
    r2 = p.add_run(value)
    r2.font.size = Pt(10)
    p.paragraph_format.space_after = Pt(2)

# Horizontal rule
p = doc.add_paragraph()
p.add_run('_' * 90)
p.paragraph_format.space_before = Pt(6)
p.paragraph_format.space_after = Pt(8)

# 1. PURPOSE
add_heading('1. PURPOSE')
add_para('Section 2 of DSR_Ph3_Engineers_Estimate (prepared 10/10/2026, Rev 0) was checked line-by-line against the drainage plan sheets and the published unit cost schedule before the Phase 3 estimate is released to the surety broker. This memo documents the corrected Section 2 subtotal, every quantity or unit-price change with its source sheet, the missing-from-estimate reconciliation, and the revised rounded bond figure.')

# 2. DOCUMENTS CHECKED
add_heading('2. DOCUMENTS CHECKED')
add_bullet('DSR_Ph3_Engineers_Estimate.xlsx — Section 2 (Storm Drain and Detention), prepared 10/10/2026, Rev 0.')
add_bullet('Sheets C-6, C-8 and C-9 of DSR_Ph3_Improvement_Plans_C1-C9 (first submittal 08/21/2026, IP-26-100288).')
add_bullet('DSR_Ph3_StormDrain_HGL.xlsx — Pipe Schedule, Line A Reaches R1–R14; structures S-1 through S-15.')
add_bullet('CC_Unit_Cost_Schedule.pdf — Clark County Uniform Unit Cost Schedule, effective 01/01/2026 (pricing authority).')

# 3. PRICING RULES
add_heading('3. PRICING RULES APPLIED')
add_bullet('Where the published schedule gives an "Actual" unit price, the amount already carried in the estimate stands.')
add_bullet('An item is flagged only where the schedule has nothing matching what the plans show; flagged items keep the amount already carried in the subtotal.')
add_bullet('Where the plans give no dimension or stationing for a line item already in the estimate, the quantity already carried stands.')
add_bullet('Pipe lengths are rounded to the next whole foot.')

# 4. CORRECTED SECTION 2 SUBTOTAL TABLE
add_heading('4. CORRECTED SECTION 2 SUBTOTAL — STORM DRAIN AND DETENTION')

subtotal_rows = [
    ('Item', 'Description', 'Qty', 'Unit', 'Unit Price', 'Extended', 'Source / Disposition'),
    ('2.04', '36-inch RCP, Class III, in trench, complete in place (S-1 to S-5, STA 0+00.00 to 8+69.58)', '870', 'LF', '$172', '$149,640', 'HGL R1–R4 sum = 213.58 + 183.07 + 213.58 + 259.35 = 869.58 LF → rounds to 870 LF. Matches estimate. Schedule item 2.04 = $172/LF. No change.'),
    ('2.06', '48-inch RCP, Class III, in trench, complete in place (S-5 to S-8, STA 8+69.58 to 15+56.09)', '687', 'LF', '$258', '$177,246', 'HGL R5–R7 sum = 259.35 + 183.07 + 244.09 = 686.51 LF → rounds to 687 LF. Matches estimate. Schedule item 2.06 = $258/LF. No change.'),
    ('2.08', '60-inch RCP, Class III, in trench, complete in place (S-8 to S-14 and Line B, STA 15+56.09 to 26+49.65)', '1,334', 'LF', '$372', '$496,248', 'HGL R8–R13 sum = 205.95 + 213.58 + 133.49 + 194.51 + 198.33 + 147.70 = 1,093.56 LF → 1,094 LF. Reach R14 (S-14 to S-15, Line B outfall) = 240 LF per HGL pipe schedule (plan-view length scaled from Sheet C-6; no stationing given). Total = 1,094 + 240 = 1,334 LF. Matches estimate. Schedule item 2.08 = $372/LF. No change.'),
    ('2.30', 'Catch basin, Type A, standard curb inlet, depth ≤ 6 ft', '12', 'EA', '$4,850', '$58,200', 'Quantity carried stands (no dimension/stationing on plans for individual catch basins). Schedule item 2.30 = $4,850/EA. No change.'),
    ('2.34', 'Drop inlet, area drain', '2', 'EA', '$3,900', '$7,800', 'Quantity carried stands. Schedule item 2.34 = $3,900/EA. No change.'),
    ('2.35', 'Storm drain manhole, 48-inch dia., depth ≤ 8 ft', '14', 'EA', '$6,400', '$89,600', 'Matches structures S-1 through S-14 on Sheet C-8 / HGL. Schedule item 2.35 = $6,400/EA. No change.'),
    ('2.39', 'Junction structure, cast-in-place, sized per plan', '60', 'CY', '$1,150', '$69,000', 'Quantity carried stands (no dimension on plans). Schedule item 2.39 = $1,150/CY. No change.'),
    ('2.40', 'Headwall, cast-in-place, up to 48-inch pipe', '2', 'EA', '$5,400', '$10,800', 'Matches S-1 headwall/cleanout and S-15 basin inflow on Sheet C-6 / C-8. Schedule item 2.40 = $5,400/EA. No change.'),
    ('2.42', 'Riprap, D50 = 12 inches, on filter fabric', '500', 'SY', '$86', '$43,000', 'Quantity carried stands (no dimension on plans). Schedule item 2.42 = $86/SY. No change.'),
    ('2.44', 'Detention basin excavation, unclassified material (6.4 ac-ft allocation)', '10,000', 'CY', '$9.75', '$97,500', 'Quantity carried stands (basin allocation per accepted Master Drainage Study; Sheet C-9 gives no CY dimension). Schedule item 2.44 = $9.75/CY. No change.'),
    ('2.45', 'Detention basin outlet structure, per plan', '1', 'LS', '$28,000', '$28,000', 'Schedule item 2.45 = "Actual, ≥ $18,000." Actual given → amount already carried stands. No change.'),
    ('2.46', 'Detention basin fencing, 6-ft chain link with 3-strand barbed', '1,400', 'LF', '$34', '$47,600', 'Quantity carried stands (no dimension on plans). Schedule item 2.46 = $34/LF. No change.'),
    ('2.99', 'Field connections to Phase 2 storm outfall structure and adjustments, allowance', '1', 'LS', '$2,300', '$2,300', 'Allowance carried stands. No schedule match required (allowance). No change.'),
]

table = doc.add_table(rows=len(subtotal_rows), cols=7)
table.style = 'Table Grid'
table.alignment = WD_TABLE_ALIGNMENT.CENTER
for i, row in enumerate(subtotal_rows):
    for j, val in enumerate(row):
        cell = table.cell(i, j)
        cell.text = val
        for paragraph in cell.paragraphs:
            for run in paragraph.runs:
                run.font.size = Pt(8)
            paragraph.paragraph_format.space_after = Pt(0)
        if i == 0:
            for run in cell.paragraphs[0].runs:
                run.bold = True

# Subtotal total row
p = doc.add_paragraph()
r = p.add_run('Corrected Section 2 Subtotal — Storm Drain and Detention: $1,276,934')
r.bold = True
r.font.size = Pt(10)
p.paragraph_format.space_before = Pt(6)
p.paragraph_format.space_after = Pt(2)
p = doc.add_paragraph()
r = p.add_run('(Identical to the estimate as submitted; no quantity or unit-price changes were required.)')
r.italic = True
r.font.size = Pt(9)
p.paragraph_format.space_after = Pt(8)

# 5. LINE-BY-LINE CHANGE TABLE
add_heading('5. LINE-BY-LINE TABLE OF EVERY QUANTITY OR UNIT-PRICE CHANGE')

change_rows = [
    ('Estimate Line', 'Description', 'Change?', 'Sheet / Source', 'Reason'),
    ('2.04', '36-inch RCP', 'None — qty confirmed 870 LF', 'HGL R1–R4 (Sheet C-8)', '869.58 LF rounds to 870 LF; schedule price $172 matches'),
    ('2.06', '48-inch RCP', 'None — qty confirmed 687 LF', 'HGL R5–R7 (Sheet C-8)', '686.51 LF rounds to 687 LF; schedule price $258 matches'),
    ('2.08', '60-inch RCP', 'None — qty confirmed 1,334 LF', 'HGL R8–R14 (Sheets C-6, C-8)', '1,094 LF (R8–R13) + 240 LF (R14, scaled from Sheet C-6) = 1,334 LF; schedule price $372 matches'),
    ('2.30', 'Catch basin Type A', 'None — qty carried stands', 'Sheet C-8 / C-6', 'No dimension or stationing on plans for individual basins'),
    ('2.34', 'Drop inlet, area drain', 'None — qty carried stands', 'Sheet C-6 / C-8', 'No dimension or stationing on plans'),
    ('2.35', 'Storm drain manhole 48-inch', 'None — qty confirmed 14 EA', 'Sheet C-8 / HGL S-1 to S-14', 'Matches structure count'),
    ('2.39', 'Junction structure, CIP', 'None — qty carried stands', 'Sheet C-8', 'No CY dimension on plans'),
    ('2.40', 'Headwall, CIP, ≤ 48-inch', 'None — qty confirmed 2 EA', 'Sheet C-6 / C-8', 'S-1 and S-15'),
    ('2.42', 'Riprap, D50 = 12 in.', 'None — qty carried stands', 'Sheet C-6 / C-9', 'No SY dimension on plans'),
    ('2.44', 'Detention basin excavation', 'None — qty carried stands', 'Sheet C-9 / Master Drainage Study', '6.4 ac-ft allocation; no CY dimension on plans'),
    ('2.45', 'Detention basin outlet structure', 'None — schedule "Actual"; amount carried stands', 'Sheet C-9', 'Schedule item 2.45 = Actual, ≥ $18,000; $28,000 carried'),
    ('2.46', 'Detention basin fencing', 'None — qty carried stands', 'Sheet C-9', 'No LF dimension on plans'),
    ('2.99', 'Field connections allowance', 'None — allowance carried stands', 'Sheet C-6 / C-8 tie', 'Allowance item'),
]

table2 = doc.add_table(rows=len(change_rows), cols=5)
table2.style = 'Table Grid'
table2.alignment = WD_TABLE_ALIGNMENT.CENTER
for i, row in enumerate(change_rows):
    for j, val in enumerate(row):
        cell = table2.cell(i, j)
        cell.text = val
        for paragraph in cell.paragraphs:
            for run in paragraph.runs:
                run.font.size = Pt(8)
            paragraph.paragraph_format.space_after = Pt(0)
        if i == 0:
            for run in cell.paragraphs[0].runs:
                run.bold = True

add_para('No items were flagged. Every plan element has a matching schedule item, and where the schedule gives an "Actual" price (item 2.45), the amount already carried stands per instructions.', italic=True, size=9)

# 6. MISSING-FROM-ESTIMATE
add_heading('6. MISSING-FROM-ESTIMATE RECONCILIATION (ITEMS SHOWN ON PLANS BUT NOT IN ESTIMATE)')
add_para('Review of Sheets C-6, C-8 and C-9 against Section 2 found no plan element that is missing from the estimate. All pipe reaches, structures, headwalls, basin excavation, outlet structure, fencing, riprap, and connections shown on the drainage sheets are represented in Section 2 line items 2.04 through 2.99. Nothing shown on the plans requires addition to Section 2.')

# 7. REVISED BOND FIGURE
add_heading('7. REVISED ROUNDED BOND FIGURE')
add_para('Because the corrected Section 2 subtotal equals the originally carried subtotal ($1,276,934), the construction subtotal and all downstream allowances are unchanged:')

bond_rows = [
    ('Component', 'Amount'),
    ('Construction Subtotal (Sections 1–8)', '$4,856,565.75'),
    ('Allowances (Section 9)', '$500,000'),
    ("Engineer's Estimate — Total", '$5,356,565.75'),
    ('Revised bonded amount, rounded up to next $1,000 (Sched. Sec. 12.02)', '$5,357,000'),
]
table3 = doc.add_table(rows=len(bond_rows), cols=2)
table3.style = 'Table Grid'
table3.alignment = WD_TABLE_ALIGNMENT.CENTER
for i, row in enumerate(bond_rows):
    for j, val in enumerate(row):
        cell = table3.cell(i, j)
        cell.text = val
        for paragraph in cell.paragraphs:
            for run in paragraph.runs:
                run.font.size = Pt(9)
            paragraph.paragraph_format.space_after = Pt(0)
        if i == 0:
            for run in cell.paragraphs[0].runs:
                run.bold = True

p = doc.add_paragraph()
r = p.add_run('Revised rounded bond figure: $5,357,000 — unchanged from the estimate as prepared 10/10/2026.')
r.bold = True
r.font.size = Pt(10)
p.paragraph_format.space_before = Pt(6)
p.paragraph_format.space_after = Pt(8)

# 8. RECOMMENDATION
add_heading('8. RECOMMENDATION')
add_para('Section 2 has been checked against the plans (Sheets C-6, C-8, C-9) and the HGL pipe schedule, and verified against the Clark County Uniform Unit Cost Schedule effective 01/01/2026. No quantity or unit-price changes are required, no items are flagged, and nothing shown on the plans is missing from the estimate. The Phase 3 estimate may be released to the surety broker upon your signature.')

# Signature block
p = doc.add_paragraph()
p.paragraph_format.space_before = Pt(12)
p.add_run('Prepared by: Max Braddock, PM — Sundial Engineering & Survey').font.size = Pt(10)
p = doc.add_paragraph()
p.add_run('Sealed by: Jonathan R. Kessler, PE — Nevada P.E. License No. 14203').font.size = Pt(10)
p = doc.add_paragraph()
p.add_run('For signature: Garrett Nokes, VP Land Development — Callaway Land Partners').font.size = Pt(10)

p = doc.add_paragraph()
p.paragraph_format.space_before = Pt(10)
r = p.add_run('Signature: ______________________________    Date: ______________')
r.font.size = Pt(10)
p = doc.add_paragraph()
r = p.add_run('Garrett Nokes, VP Land Development — Callaway Land Partners')
r.font.size = Pt(10)

doc.save('Correspondence/Client/Memo_to_Callaway_2026-10-31.docx')
print('Memo saved successfully.')
