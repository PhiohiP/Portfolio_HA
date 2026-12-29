"""Build the compliance workbook from compliance/matrix.csv; Parameters carries live formulas mirrored by vac/part23.py."""
import csv
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.formatting.rule import CellIsRule
from openpyxl.worksheet.datavalidation import DataValidation
M = list(csv.DictReader(open('compliance/matrix.csv'))); wb = Workbook(); B = Font(bold=True); INP = Font(color='1F4FBF'); GR = Font(color='666666'); wrap = Alignment(wrap_text=True, vertical='top'); HF = PatternFill('solid', fgColor='E8EDF4')
def head(ws, r, c, vals):
    for i, v in enumerate(vals): x = ws.cell(r, c+i, v); x.font = B; x.fill = HF; x.alignment = Alignment(vertical='center', wrap_text=True)
# ---- Overview
o = wb.active; o.title = 'Overview'; o.sheet_view.showGridLines = False; o.column_dimensions['A'].width = 3
for k, w in zip('BCDE', (30, 14, 14, 62)): o.column_dimensions[k].width = w
o['B2'] = 'N219-class amphibian: structures and loads compliance'; o['B2'].font = Font(bold=True, size=15)
o['B3'] = 'A study in simulation. Not a certification, not PTDI data. Nothing here is shown compliant yet.'; o['B3'].font = GR
n = len(M) + 1; rng = lambda c: f'Matrix!${c}$2:${c}${n}'
head(o, 5, 2, ['What can close it', 'Paragraphs', 'Share', 'Meaning'])
for i, (k, t) in enumerate([('Analysis', 'The rule accepts a rational analysis. This project can aim to close it.'), ('Analysis + test', 'Analysis needs test evidence behind it. This project can only prepare it.'),
        ('Test', 'Only a physical test closes it.'), ('Design data', 'Needs drawings, material or part specifications that this study does not have.')]):
    r = 6+i; o.cell(r, 2, k); o.cell(r, 3, f'=COUNTIF({rng("C")},B{r})'); o.cell(r, 4, f'=C{r}/C$10').number_format = '0%'; o.cell(r, 5, t).alignment = wrap
o['B10'] = 'Applicable total'; o['C10'] = '=SUM(C6:C9)'; o['D10'] = '=SUM(D6:D9)'; o['D10'].number_format = '0%'
for k in 'BCD': o[k+'10'].font = B
o['B11'] = 'Not applicable'; o['C11'] = f'=COUNTIF({rng("C")},B11)'
head(o, 14, 2, ['Status', 'Paragraphs', '', 'Meaning'])
ST = [('Open', 'No complete evidence, or a test is needed.'), ('Loads only', 'The load is defined. Strength of the part that carries it was not checked.'), ('Analysed', 'The result the paragraph asks for exists, with stated assumptions. Not independently reviewed, not a finding of compliance.'), ('Out of scope', 'Outside a loads and structures study.'), ('Closed: N/A', 'Paragraph does not apply; reason in the Note column.')]
for i, (k, t) in enumerate(ST):
    r = 15+i; o.cell(r, 2, k); o.cell(r, 3, f'=COUNTIF({rng("D")},B{r})'); o.cell(r, 5, t).alignment = wrap
# ---- Matrix
m = wb.create_sheet('Matrix'); keys = ['paragraph', 'title', 'what_can_close_it', 'status', 'phase', 'requirement_paraphrase', 'means_of_compliance', 'evidence', 'result', 'note']
head(m, 1, 1, ['14 CFR', 'Title', 'What can close it', 'Status', 'Phase', 'Requirement (paraphrased)', 'Means', 'Evidence document', 'Result file and key', 'Note'])
for i, row in enumerate(M, 2):
    for j, k in enumerate(keys, 1): m.cell(i, j, int(row[k]) if k == 'phase' and row[k] else (row[k] or None)).alignment = wrap
for k, w in zip('ABCDEFGHIJ', (11, 27, 17, 17, 7, 52, 13, 30, 34, 60)): m.column_dimensions[k].width = w
m.freeze_panes = 'B2'; m.auto_filter.ref = f'A1:J{n}'
dv = DataValidation(type='list', formula1='"' + ','.join(s for s, _ in ST) + '"', allow_blank=False); m.add_data_validation(dv); dv.add(f'D2:D{n}')
for v, c in (('Loads only', 'DCE9FB'), ('Analysed', 'DDF2E0'), ('Closed: N/A', 'EEEEEE'), ('Out of scope', 'EEEEEE')): m.conditional_formatting.add(f'D2:D{n}', CellIsRule(operator='equal', formula=[f'"{v}"'], fill=PatternFill('solid', bgColor=c)))
for v, c in (('Test', 'FBE0DD'), ('Analysis + test', 'FDEFD3')): m.conditional_formatting.add(f'C2:C{n}', CellIsRule(operator='equal', formula=[f'"{v}"'], fill=PatternFill('solid', bgColor=c)))
# ---- Parameters
p = wb.create_sheet('Parameters'); p.sheet_view.showGridLines = False
for k, w in zip('ABCDE', (3, 42, 13, 9, 66)): p.column_dimensions[k].width = w
p['B2'] = 'First design parameters'; p['B2'].font = Font(bold=True, size=15); p['B3'] = 'Blue cells are inputs. Change one and every value below follows.'; p['B3'].font = GR
P = [('Maximum takeoff weight', 7030, 'kg', 'Published N219 figure'), ('Maximum landing weight', 6940, 'kg', 'Published for the landplane; amphibian value unknown'), ('Wing area', 41.5, 'm2', 'Published'), ('Wing span', 19.5, 'm', 'Published'),
     ('Stall speed, landing flaps', 59, 'kt', 'Published for the landplane; floats may change it'), ('Maximum lift coefficient, flaps up', 1.6, '-', 'ASSUMED; the lattice model cannot predict stall'), ('Float deadrise at the step', 20, 'deg', 'Published 1:6.3 wind tunnel float; other N219 float studies use 9 to 30')]
head(p, 5, 2, ['Input', 'Value', 'Unit', 'Source'])
for i, (a, v, u, s) in enumerate(P, 6): p.cell(i, 2, a); x = p.cell(i, 3, v); x.font = INP; p.cell(i, 4, u); p.cell(i, 5, s).alignment = wrap
Q = [('Weight', '=C6*2.2046226', 'lb', 'Limit for commuter: 19,000 lb', '#,##0'), ('Wing loading', '=C16/(C8*3.2808399^2)', 'lb/ft2', '', '0.0'), ('Mean chord', '=C8/C9', 'm', '', '0.00'), ('Aspect ratio', '=C9^2/C8', '-', '', '0.00'),
     ('Positive manoeuvre load factor', '=MIN(3.8,2.1+24000/(C16+10000))', 'g', '23.337(a)', '0.00'), ('Negative manoeuvre load factor', '=-0.4*C20', 'g', '23.337(b)', '0.00'),
     ('Design cruise speed VC, minimum', '=IF(C17<=20,33,MAX(28.6,33-4.4*(C17-20)/80))*SQRT(C17)', 'kt EAS', '23.335(a). May be capped at 0.9 VH, which is unknown', '0.0'),
     ('Design dive speed VD, minimum', '=MAX(1.25,IF(C17<=20,1.4,MAX(1.35,1.4-0.05*(C17-20)/80)))*C22', 'kt EAS', '23.335(b)', '0.0'), ('Flutter clearance speed, 1.2 VD', '=1.2*C23', 'kt EAS', '23.629(c)', '0.0'), ('Same, in m/s', '=C24/1.9438445', 'm/s', '', '0.0'),
     ('Lift curve slope', '=2*PI()*C19/(2+SQRT(4+C19^2))', '1/rad', 'Helmbold estimate; the phase 3 lattice gives 5.15 for the wing at Mach 0.3', '0.00'), ('Gust alleviation factor Kg', '=0.88*C28/(5.3+C28)', '-', '23.341(c)', '0.000'), ('Mass ratio', '=2*C17/(0.0023769*C18*3.2808399*C26*32.174)', '-', '23.341(c)', '0.0'),
     ('Stall speed, flaps up', '=SQRT(2*C17/(0.0023769*C11))*0.592484', 'kt EAS', 'From the assumed lift coefficient', '0.0'), ('Gust load factor at VC, 50 ft/s', '=1+C27*50*C22*C26/(498*C17)', 'g', '23.341(c), sea level', '0.00'), ('Gust load factor at VD, 25 ft/s', '=1+C27*25*C23*C26/(498*C17)', 'g', '23.341(c), sea level', '0.00'),
     ('Rough air speed VB', '=MIN(C22,C29*SQRT(C30))', 'kt EAS', '23.335(d), simple route', '0.0'), ('Gust load factor at VB, 66 ft/s', '=1+C27*66*C32*C26/(498*C17)', 'g', '23.341(c), sea level', '0.00'), ('Gust half-length, 12.5 chords', '=12.5*C18', 'm', '23.333(c)(2)', '0.0'),
     ('Landing sink speed', '=MIN(10,MAX(7,4.4*C17^0.25))', 'ft/s', '23.473(d)', '0.0'), ('Float step load factor, each float', '=MAX(2.33,0.012*C10^2/(TAN(RADIANS(C12))^(2/3)*(C7*2.2046226/2)^(1/3)))', 'g', '23.527 with half weight per 23.525(c)', '0.00')]
head(p, 15, 2, ['Result', 'Value', 'Unit', 'Rule or basis'])
for i, (a, f, u, s, nf) in enumerate(Q, 16): p.cell(i, 2, a); p.cell(i, 3, f).number_format = nf; p.cell(i, 4, u); p.cell(i, 5, s).alignment = wrap
p['B40'] = 'Gust or manoeuvre: which one governs at VC?'; p['B40'].font = B; head(p, 41, 2, ['Weight in flight [kg]', 'Gust n', 'Man. n', 'Governs'])
for i, w in enumerate((4500, 5000, 5500, 6000, 6500, 7030), 42):
    x = p.cell(i, 2, w); x.font = INP; x.alignment = Alignment(horizontal='left'); ws = f'(B{i}*2.2046226/(C$8*3.2808399^2))'; mu = f'(2*{ws}/(0.0023769*C$18*3.2808399*C$26*32.174))'
    p.cell(i, 3, f'=1+0.88*{mu}/(5.3+{mu})*50*C$22*C$26/(498*{ws})').number_format = '0.00'; p.cell(i, 4, '=C$20').number_format = '0.00'; p.cell(i, 5, f'=IF(C{i}>D{i},"Gust","Manoeuvre")')
wb.save('compliance/compliance_matrix.xlsx')
