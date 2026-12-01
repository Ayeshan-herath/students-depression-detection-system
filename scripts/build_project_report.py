"""Build the evidence-based project report with ReportLab (artifact tooling)."""
import csv
import hashlib
import json
from collections import Counter
from pathlib import Path
from statistics import mean, median
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table,
                               TableStyle, PageBreak, KeepTogether)
from reportlab.graphics.shapes import Drawing, Rect, String, Line

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'output/pdf/student_depression_detection_project_report.pdf'
OUT.parent.mkdir(parents=True, exist_ok=True)

def read_json(path):
    return json.loads((ROOT / path).read_text(encoding='utf-8'))

def read_csv(path):
    with (ROOT / path).open(encoding='utf-8-sig', newline='') as file:
        return list(csv.DictReader(file))

data = read_csv('Student Depression Detection Dataset/Student_Depression_Dataset.csv')
cv = read_csv('artifacts/models/cv_comparison.csv')
evaluation = read_json('artifacts/models/evaluation.json')
tuning = read_json('artifacts/tuning/tuning_summary.json')
groups = read_csv('artifacts/tuning/subgroup_metrics.csv')
bundle = read_json('artifacts/prediction/metadata.json')
thresholds = read_csv('artifacts/tuning/threshold_comparison.csv')
BLUE = colors.HexColor('#18364B')
TEAL = colors.HexColor('#147E72')
MUTED = colors.HexColor('#526979')
LIGHT = colors.HexColor('#EEF4F7')
RULE = colors.HexColor('#DCE6ED')
WHITE = colors.white

for name, filename in [('Body', 'segoeui.ttf'), ('Strong', 'seguisb.ttf'), ('Italic', 'segoeuii.ttf')]:
    pdfmetrics.registerFont(TTFont(name, f'C:/Windows/Fonts/{filename}'))
pdfmetrics.registerFontFamily('Body', normal='Body', bold='Strong', italic='Italic', boldItalic='Strong')
styles = getSampleStyleSheet()
styles.add(ParagraphStyle(name='ReportBody', fontName='Body', fontSize=10, leading=15,
                          textColor=BLUE, spaceAfter=10))
styles.add(ParagraphStyle(name='SmallText', fontName='Body', fontSize=8.3, leading=12,
                          textColor=MUTED, spaceAfter=8))
styles.add(ParagraphStyle(name='PageTitle', fontName='Strong', fontSize=24, leading=29,
                          textColor=BLUE, spaceAfter=12))
styles.add(ParagraphStyle(name='SectionHead', fontName='Strong', fontSize=12, leading=17,
                          textColor=TEAL, spaceBefore=10, spaceAfter=7))
styles.add(ParagraphStyle(name='CodeBlock', fontName='Courier', fontSize=8.2, leading=12,
                          backColor=LIGHT, borderPadding=10, spaceBefore=4, spaceAfter=12))
story = []

def para(text, style='ReportBody'):
    return Paragraph(text, styles[style])

def body(text):
    story.append(para(text))

def small(text):
    story.append(para(text, 'SmallText'))

def head(text):
    story.append(para(text, 'SectionHead'))

def code(text):
    story.append(para(escape(text).replace('\n', '<br/>').replace(' ', '&#160;'), 'CodeBlock'))

def page(number, title, deck):
    story.append(PageBreak())
    small(f'PROJECT REPORT / {number:02d}')
    story.append(para(title, 'PageTitle'))
    body(deck)
    story.append(Spacer(1, 4))

def table(headers, rows, widths=None, size=8.8):
    cell_style = ParagraphStyle('cell', parent=styles['ReportBody'], fontSize=size,
                                leading=size+4, spaceAfter=0)
    header_style = ParagraphStyle('headercell', parent=cell_style, fontName='Strong', textColor=WHITE)
    values = [[Paragraph(escape(str(h)), header_style) for h in headers]]
    values += [[Paragraph(escape(str(value)), cell_style) for value in row] for row in rows]
    result = Table(values, colWidths=widths, repeatRows=1, hAlign='LEFT')
    result.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), BLUE),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [WHITE, LIGHT]),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('LEFTPADDING', (0, 0), (-1, -1), 10),
        ('RIGHTPADDING', (0, 0), (-1, -1), 10),
        ('TOPPADDING', (0, 0), (-1, -1), 6 if size < 8 else 8),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6 if size < 8 else 8),
        ('LINEBELOW', (0, -1), (-1, -1), .6, RULE),
    ]))
    story.append(result)
    story.append(Spacer(1, 12))

def callout(title, text):
    box = Table([[para(title, 'SectionHead')], [para(text)]], colWidths=[483])
    box.setStyle(TableStyle([('BACKGROUND', (0,0), (-1,-1), LIGHT),
                            ('BOX', (0,0),(-1,-1), .7, RULE),
                            ('LEFTPADDING',(0,0),(-1,-1),14),
                            ('RIGHTPADDING',(0,0),(-1,-1),14),
                            ('TOPPADDING',(0,0),(-1,-1),4),
                            ('BOTTOMPADDING',(0,0),(-1,-1),5)]))
    story.append(box)
    story.append(Spacer(1,12))

def bars(items, maximum=1, label_width=220, percent=False):
    width = 483
    drawing = Drawing(width, len(items)*32+22)
    available = width-label_width-58
    for i,(name, value) in enumerate(items):
        y = len(items)*32-i*32
        drawing.add(String(0,y, name, fontName='Body', fontSize=9, fillColor=BLUE))
        drawing.add(Rect(label_width,y-4, available,14,fillColor=LIGHT,strokeColor=None))
        drawing.add(Rect(label_width,y-4, available*value/maximum,14,fillColor=TEAL,strokeColor=None))
        label = f'{value:.1%}' if percent else f'{value:.3f}'
        drawing.add(String(width-48,y,label,fontName='Strong',fontSize=9,fillColor=BLUE))
    story.append(drawing)
    story.append(Spacer(1,8))

def evidence(text):
    small('Evidence: ' + text)

def flow(labels):
    drawing = Drawing(483, 76)
    gap=12
    w=(483-gap*(len(labels)-1))/len(labels)
    for i,label in enumerate(labels):
        x=i*(w+gap)
        drawing.add(Rect(x,20,w,42,rx=7,ry=7,fillColor=LIGHT,strokeColor=RULE))
        lines=label.split('|')
        for j,line in enumerate(lines):
            drawing.add(String(x+w/2,43-j*12,line,textAnchor='middle',fontName='Strong',fontSize=8.5,fillColor=BLUE))
        if i<len(labels)-1:
            drawing.add(Line(x+w,41,x+w+gap,41,strokeColor=TEAL,strokeWidth=1.5))
    story.append(drawing)

def footer(canvas, doc):
    w,h=A4
    canvas.saveState()
    canvas.setStrokeColor(RULE)
    canvas.line(54,43,w-54,43)
    canvas.setFont('Body',8)
    canvas.setFillColor(MUTED)
    canvas.drawString(54,28,'STUDENT DEPRESSION DETECTION / RESEARCH PROTOTYPE')
    canvas.drawRightString(w-54,28,f'{doc.page:02d}')
    if doc.page>1:
        canvas.setFont('Strong',8)
        canvas.drawString(54,h-35,'TECHNICAL PROJECT REPORT')
        canvas.setFont('Body',8)
        canvas.drawRightString(w-54,h-35,'01 DECEMBER 2026')
    canvas.restoreState()

# 1. Cover
story.append(Spacer(1,55))
small('COMPLETE PROJECT DOCUMENTATION / 01 DECEMBER 2026')
story.append(Spacer(1,25))
cover_style=ParagraphStyle('Cover',fontName='Strong',fontSize=38,leading=43,textColor=BLUE,spaceAfter=20)
story.append(Paragraph('Student Depression<br/>Detection System',cover_style))
body('From dataset exploration to a tested local prediction interface')
story.append(Spacer(1,22))
flow(['DATA|4,464 records','MODELING|Baseline + tuning','DELIVERY|CLI + local UI'])
story.append(Spacer(1,22))
callout('Project position', 'The balanced random forest remains the preferred baseline. Nested tuning did not demonstrate improvement. The application is a local research prototype; no result establishes or rules out a clinical diagnosis.')
body('This report documents Milestones 1-5, the frontend implementation, engineering fixes, verification, reproducibility, and the repository publication scope. Numerical results are drawn from saved project artifacts, with run environments identified separately.')
story.append(Spacer(1,25))
small('Repository: github.com/Ayeshan-herath/students-depression-detection-system')
small('Full-project release: all milestones, local frontend and saved results; temporary files excluded.')

# 2
page(2,'Executive summary','A working research pipeline was developed, evaluated, packaged, and connected to a simple browser interface.')
table(['Dimension','Current evidence'],[
    ['Dataset','4,464 records; 13 columns; 26.9% positive labels'],
    ['Primary inputs','11 fields; Health_condition excluded pending leakage review'],
    ['Selected baseline','Balanced random forest; mean training CV F1 0.541'],
    ['Recorded test result',f"F1 {evaluation['test_metrics']['f1']:.3f}; precision {evaluation['test_metrics']['precision']:.3f}; recall {evaluation['test_metrics']['recall']:.3f}"],
    ['Tuning decision','Retain baseline: nested threshold-tuned F1 0.523 versus 0.541'],
    ['Application','Validated prediction function, JSON CLI, and local browser UI'],
    ['Verification','18 automated tests passed during report preparation'],
], [125,358])
head('How to read this report')
table(['Pages','Coverage'],[
    ['3-5','Dataset dictionary, data quality, distributions and label relationships'],
    ['6-8','Preprocessing, baseline methodology and recorded test performance'],
    ['9-10','Nested tuning, thresholds, errors and subgroup analysis'],
    ['11-13','Prediction packaging, frontend architecture and verification'],
    ['14-17','Engineering fixes, operation, evidence register and inference example'],
], [60,423])
small('Evidence boundary: results describe internal validation against the supplied dataset labels. Dataset provenance and label measurement remain unverified; independent validation has not been performed.')
evidence('[S1-S9], [S12-S14].')

# 3
page(3,'Dataset and feature dictionary','The supplied CSV is the modeling source. An Excel copy was also present, but the analysis and pipeline use the CSV consistently.')
table(['Field','Role / observed values'],[
 ['Age','Numeric; 17-28 years'],['Current_semester','Numeric integer; 0-13; meaning of endpoints unverified'],
 ['CGPA','Numeric; 2.25-4.00; input interface uses a 0-4 scale'],
 ['Cost_without_study','Numeric; 0-32,000; currency/time period undocumented'],
 ['Gender','Female, Male'],['Family_background','Middle class, Lower Middle class, Rich class'],
 ['Relationship_status','Single, In a Relationship, Complicated'],
 ['Marital_status','Unmarried, Married, Separated'],['Living_style','Bachelor, Family; labels retained from source'],
 ['friend_circle','Yes, No'],['Home_division','Eight named divisions'],
 ['Health_condition','Normal, Good, Abnormal, Critical; excluded from inputs'],
 ['Depression','Target: Yes -> 1; No -> 0'],
], [150,333],size=8.5)
body('Each row is treated as a student record. No student identifier is supplied, so the project cannot confirm whether individuals appear more than once. There is no documented grouping or temporal structure for an alternative split.')
small('Source attribution and redistribution terms were not provided with the local files. The repository excludes raw data and tells readers where to place the CSV.')
evidence('[S1], [S2], [S3].')

# 4
page(4,'Milestone 1 / Data quality and distributions','The first milestone loaded the data, profiled all columns, and checked its readiness for modeling without silently changing questionable values.')
target=Counter(r['Depression'] for r in data)
bars([('No label (3,263 records)',target['No']/len(data)),('Yes label (1,201 records)',target['Yes']/len(data))],percent=True)
table(['Quality check','Observed result'],[
 ['Blank cells','0'],['Exact duplicate rows','0'],['Non-numeric / infinite numeric values','0 in the profiled numeric columns'],
 ['Identical features with conflicting labels','0'],['Unresolved values','Semester 0/13 and zero costs retained pending definitions'],
], [245,238])
numeric=[]
for col in ['Age','Current_semester','CGPA','Cost_without_study']:
    vals=[float(r[col]) for r in data]
    numeric.append([col,f'{min(vals):,.2f}',f'{median(vals):,.2f}',f'{mean(vals):,.2f}',f'{max(vals):,.2f}'])
table(['Feature','Min','Median','Mean','Max'],numeric,[145,80,90,85,83])
body('The label imbalance matters: a model that always predicts No achieves about 73.1% accuracy while identifying none of the positive records. Positive-class precision, recall and F1 were therefore reported alongside accuracy.')
small('Blank and duplicate checks are limited diagnostics. They do not establish valid measurement, unique students, representative sampling or absence of undocumented placeholders.')
evidence('[S1], [S2]. Statistics recalculated directly from the CSV for this report.')

# 5
page(5,'Milestone 1 / Associations and leakage review','Exploration compared label proportions within feature groups. These descriptive differences are not causal effects.')
health=[]
for group in ['Good','Normal','Abnormal','Critical']:
    subset=[r for r in data if r['Health_condition']==group]
    health.append([group,len(subset),sum(r['Depression']=='Yes' for r in subset)])
table(['Health condition','Records','Yes labels','Within-group Yes rate'],
      [[a,b,c,f'{c/b:.1%}'] for a,b,c in health],[150,90,100,143])
callout('Modeling decision: exclude Health_condition', 'All 634 Critical records are positive, while all 1,162 Good records are negative. This unusually strong association raises a possible leakage concern. It does not prove leakage; the field definition, collection timing and target measurement must be investigated.')
table(['Other descriptive comparison','Within-group positive rate'],[
 ['No friend circle','34.3% (428 / 1,249)'],['Friend circle present','24.0% (773 / 3,215)'],
 ['Single','35.9% (1,007 / 2,803)'],['In a Relationship','11.5% (167 / 1,457)'],
 ['Female / Male','26.6% / 27.3%'],
], [300,183])
body('The notebook also examines age, CGPA, semester, cost bands and home divisions. Numerical bands are exploratory conveniences, not validated clinical thresholds. Small groups and overlapping predictors can affect apparent differences.')
small('Full-dataset EDA, including labels, preceded splitting. A later holdout from these records is therefore not completely untouched by exploration.')
evidence('[S1], [S2].')

# 6
page(6,'Milestone 2 / Preparation and preprocessing','Reusable functions separate raw loading, reproducible splitting and unfitted preprocessing. Original data remains intact.')
flow(['RAW INPUTS|11 features','TRAIN / TEST|80% / 20%','FIT TRANSFORM|Training only'])
table(['Component','Implementation'],[
 ['Target','Map No to 0 and Yes to 1; reject missing/unexpected labels'],
 ['Split','Stratified 80/20, random_state=42; 3,571 training and 893 test rows'],
 ['Numeric pipeline','Median imputation, followed by StandardScaler'],
 ['Categorical pipeline','Most-frequent imputation and one-hot encoding'],
 ['New categories','handle_unknown=ignore; all-zero block for unfamiliar values'],
 ['Schema/data validation','Exact expected columns, numeric conversion, finite values and duplicate review'],
], [135,348])
head('Leakage control')
body('The test inputs are transformed using a transformer fitted on training inputs. During cross-validation, a fresh preprocessing pipeline is fitted independently inside every training fold. Previously prepared training matrices are not reused as inputs to model-selection CV.')
head('Artifacts and checks')
body('Raw splits, prepared matrices, a fitted transformer and metadata are saved under artifacts/preprocessing/. Checks cover train/test row separation, label alignment, finite outputs, matching feature columns, training-derived statistics and missing/unseen input handling.')
small('Imputation supports future missing inputs; the supplied CSV itself contains no blanks. Class resampling is not used. Class weighting, when selected, occurs inside estimator fitting.')
evidence('[S3], [S4].')

# 7
page(7,'Milestone 3 / Baseline comparison','Six fixed candidates were compared with five shuffled stratified folds within the training split. The selection objective was mean positive-class F1.')
bars([(r['model'].replace('Histogram gradient boosting','Gradient boosting'),float(r['f1_mean'])) for r in cv],maximum=1,label_width=235)
table(['Candidate','F1 mean','Fold SD','Precision','Recall'],[
 [r['model'],f"{float(r['f1_mean']):.3f}",f"{float(r['f1_std']):.3f}",
  f"{float(r['precision_mean']):.3f}",f"{float(r['recall_mean']):.3f}"] for r in cv
], [218,65,65,70,65],size=8.1)
body('The balanced random forest ranked first. It used 200 trees, min_samples_leaf=5, class_weight=balanced and seed 42. The decision tree was limited to depth 5 with at least 20 samples per leaf. Logistic regression was evaluated with and without balancing; boosting and a majority-class dummy supplied further references.')
small('Exact F1 ties are broken by mean average precision, then model name. Fold SD describes variation, not a confidence interval or significance test. No baseline hyperparameter search or threshold tuning used the holdout.')
evidence('[S5], [S6]. Values reflect the latest saved Milestone 3 run, not a new run for this report.')

# 8
page(8,'Milestone 3 / Recorded held-out evaluation','After selection, the winning pipeline was fitted on the complete training split and evaluated on 893 held-out records.')
m=evaluation['test_metrics']
table(['Metric','Score','Interpretation'],[
 ['Positive-class F1',f"{m['f1']:.3f}",'Harmonic mean of positive precision and recall'],
 ['Precision',f"{m['precision']:.1%}",'Share of positive predictions matching the Yes label'],
 ['Recall',f"{m['recall']:.1%}",'Share of Yes-labeled records detected'],
 ['Accuracy',f"{m['accuracy']:.1%}",'Share of all labels predicted correctly'],
 ['ROC AUC',f"{m['roc_auc']:.3f}",'Ranking summary across decision thresholds'],
 ['Average precision',f"{m['average_precision']:.3f}",'Precision-recall ranking summary'],
], [125,65,293])
cm=evaluation['confusion_matrix']
table(['Actual / predicted','No','Yes','Total'],[
 ['No',cm[0][0],cm[0][1],sum(cm[0])],['Yes',cm[1][0],cm[1][1],sum(cm[1])],
 ['Total',cm[0][0]+cm[1][0],cm[0][1]+cm[1][1],893]], [210,90,90,93])
body(f'The model identified {cm[1][1]} of 240 positive records and missed {cm[1][0]}. It also produced {cm[0][1]} false positives. These error counts show why a Yes/No output must not be treated as a clinical finding.')
callout('Run provenance matters', 'This saved evaluation used Python 3.13.9, scikit-learn 1.7.2, pandas 2.3.3, NumPy 2.3.5 and joblib 1.5.2. Later tuning and the compatible UI refit used newer packages. Their results must not be silently attributed to this exact fitted model.')
evidence('[S7]. Earlier conversation values were superseded by this latest saved evaluation artifact.')

# 9
page(9,'Milestone 4 / Nested tuning and thresholds','The next milestone searched random forest and logistic regression configurations without re-evaluating the existing test set.')
table(['Search element','Design'],[
 ['Outer validation','Five stratified folds within the original training data'],
 ['Inner parameter selection','Three-fold search: 6 logistic configurations + 8 forest configurations'],
 ['Logistic settings','C = 0.1, 1, 10; class weights None or balanced'],
 ['Forest settings','150 trees; depth None/8; leaf size 5/15; max_features sqrt/0.75'],
 ['Threshold selection','Inner OOF predictions; thresholds 0.15-0.75 in steps of 0.025'],
 ['Objective','Maximize F1; threshold ties prefer proximity to 0.5, then higher threshold'],
], [140,343])
table(['Outer OOF procedure','F1','Precision','Recall'],[
 [r['method'],f"{r['f1']:.3f}",f"{r['precision']:.3f}",f"{r['recall']:.3f}"]
 for r in tuning['nested_comparison']], [270,71,71,71])
callout('Decision: retain the Milestone 3 baseline', 'The original forest reached pooled outer-fold F1 0.541 versus 0.530 for parameter selection and 0.523 after threshold selection. This search did not demonstrate improvement. The tuned bundle was saved separately, not promoted.')
small('Outer scores assess the tuning procedure; individual outer folds can select different models and thresholds. The final training-only search selected a forest with max_features=0.75, leaf size 5, unrestricted depth and threshold 0.475. Its training threshold table is selection data, not independent validation. No statistical superiority claim is made.')
evidence('[S8], [S9]. Milestone 4 used scikit-learn 1.9.1; its baseline rerun is not the exact Milestone 3 saved run.')

# 10
page(10,'Milestone 4 / Errors and subgroup analysis','The following summaries use outer validation predictions from the tuned procedure across 3,571 training records. They are not held-out test scores.')
tuned=tuning['nested_comparison'][2]
table(['True negatives','False positives','False negatives','True positives'],
      [[tuned['tn'],tuned['fp'],tuned['fn'],tuned['tp']]], [121,121,121,120])
body('Threshold tuning produced precision 42.8% and recall 67.2%. Compared with the baseline on the same outer folds, it added false positives and missed slightly more positive records. Errors were retained with source-row identifiers for further analysis.')
table(['Group','n','Yes labels','Recall','FP rate','F1'],[
 [f"{r['feature']}: {r['group']}",r['n'],r['positive'],f"{float(r['recall']):.1%}",
  f"{float(r['false_positive_rate']):.1%}",f"{float(r['f1']):.3f}"] for r in groups
], [145,50,75,75,75,63],size=8.4)
head('Interpretation boundaries')
body('Male records showed higher recall and higher false-positive rate than female records for the tuned procedure. These differences may reflect overlapping factors and sampling effects. The 17-19 age band has only 35 positive examples, making estimates less stable.')
body('The analysis is exploratory and is not a fairness certification. Recall uses TP/(TP+FN); false-positive rate uses FP/(FP+TN). Denominators and group sizes must be considered before comparing percentages.')
small('Index alignment, unique OOF coverage, matching labels, subgroup row totals and holdout exclusion were verified after the CSV export fix. The notebook conclusion now derives from current artifacts rather than hardcoded earlier values.')
evidence('[S8-S10].')

# 11
page(11,'Milestone 5 / Prediction pipeline','The chosen baseline configuration was packaged behind an input contract, a reusable Predictor class and a command-line interface.')
flow(['JSON RECORD|11 input fields','VALIDATE|Normalize + check','PIPELINE|Transform + infer','RESULT|Label + score'])
table(['Input behavior','Implemented contract'],[
 ['Schema','Require all 11 names; reject extra fields, target and Health_condition'],
 ['Missing inputs','Explicit null/blank values are imputed; missing keys and all-missing records rejected'],
 ['Numbers','Finite numeric strings accepted; booleans and nonfinite values rejected'],
 ['Domain checks','Positive integer age; nonnegative integer semester; nonnegative costs; CGPA 0-4'],
 ['New categories','Accepted with an all-zero encoded feature block and an input warning'],
 ['Coverage warning','Flag numerical values outside the observed dataset range'],
 ['Output','Predicted dataset label, score for Yes, model description, warnings and research notice'],
], [130,353])
head('Compatible refit, separate from evaluation')
body('The prediction bundle uses the Milestone 3 forest configuration fitted on the same training split in the current environment. It is saved under artifacts/prediction/ and does not overwrite earlier models or re-score the test set. Recorded test metrics do not independently validate this specific refit.')
small(f"Current bundle: scikit-learn {bundle['sklearn_version']}; NumPy {bundle['numpy_version']}; {bundle['train_records']:,} training rows. Version checks reject incompatible bundles before joblib loading. Only trusted bundles should be loaded.")
evidence('[S11], [S12], [S13].')

# 12
page(12,'Frontend / Local browser interface','A simple responsive form in frontend/ connects the browser to the existing Python predictor. No additional web framework or package was required.')
flow(['BROWSER|HTML / CSS / JS','LOCAL HTTP|127.0.0.1:8000','PREDICTOR|Existing pipeline'])
table(['Component','Behavior'],[
 ['Student form','Four numeric inputs and seven categorical selections'],
 ['Example profile','Loads a synthetic demonstration profile, not a real assessment'],
 ['Unknown input','Blank values submitted as null; fully blank profiles rejected'],
 ['Result panel','Shows predicted label, uncalibrated Yes score and input warnings'],
 ['State handling','Loading indicator, disabled submit, reset and clear-on-edit behavior'],
 ['Errors','Displays validation failures, connectivity errors and model setup guidance'],
 ['API','POST /api/predict; JSON request/response; input size limited to 32 KB'],
 ['Local boundary','Server binds to localhost; static assets are explicitly allowlisted'],
], [130,353])
head('Data handling and context')
body('The demo does not save profiles or predictions. The UI explains that Yes and No can both be incorrect and that the model score is not a clinical probability or severity measure. No authentication, public hosting or production deployment was added.')
small('Verification covered the served page/assets and real HTTP prediction requests. JavaScript syntax and desktop/mobile browser interactions were checked. The later MindScope redesign was visually reviewed, including live predictions, reset, input warnings, clipboard output and methodology disclosure. Screenshots are included under output/ui/.')
evidence('[S14], [S15].')

# 13
page(13,'Verification and test coverage','Eighteen automated tests passed again during report preparation. Model refits in these tests use training data only and temporary bundle directories.')
table(['Test group','Checks','Count'],[
 ['Prediction consistency','Saved/reloaded predictions and model scores match the fitted pipeline','1'],
 ['Prediction input handling','Missing, unknown, numeric/whitespace normalization, invalid numeric/schema cases and observed-range warnings','6'],
 ['Prediction bundle controls','Training-only metadata; missing bundle; incompatible versions rejected before loading','3'],
 ['Frontend success paths','Page/assets, API/Python prediction agreement, missing/unseen input warnings','3'],
 ['Frontend failure paths','Invalid values; blank/empty profiles; static allowlist; non-JSON input; unavailable-model guidance','5'],
 ['Total','All tests passed','18'],
], [130,300,53],size=8.6)
head('Other completed checks')
body('Notebooks for preprocessing, baseline modeling, tuning and prediction were executed successfully during development. Checks covered train/test non-overlap, finite prepared matrices, training-derived statistics, serialized model round trips, OOF row alignment and subgroup coverage. The frontend JavaScript passed node --check.')
head('What passing tests do not establish')
body('Software correctness checks do not validate source-label quality, clinical usefulness, fairness, calibration, unseen-population performance or deployment security. There is no external evaluation dataset and no production browser deployment in this project.')
code('python -m unittest discover -s tests -v\nnode --check frontend/app.js')
evidence('[S15], [S16]. Verification rerun on 01 December 2026.')

# 14
page(14,'Engineering fixes and reproducibility','Two observed failures were corrected without changing the project objective or promoting an unvalidated model.')
head('CSV index failure in tuning analysis')
body('The error-analysis cell loaded a CSV using index_col=source_row, but exported files could contain an unnamed index. This reproduced ValueError: Index source_row invalid. The fix names the OOF index explicitly and writes index_label=source_row for indexed exports. The corrected notebook completed, with row identity, subgroup coverage and holdout exclusion checks passing.')
head('Stale conclusions after rerunning')
body('A recorded tuning conclusion was originally hardcoded. It was replaced by a code cell that reads current comparison, subgroup and metadata values. This prevents an older model decision or percentage from silently surviving a new run.')
head('Model package version mismatch')
body('A saved bundle used scikit-learn 1.7.2 and NumPy 2.3.5 while the active project environment used 1.9.1 and 2.5.5. The predictor correctly refused to load it. Rebuilding the selected baseline bundle using the same environment as the CLI/server resolved the failure.')
table(['Saved run','Python / package evidence'],[
 ['Milestone 3 evaluation','Python 3.13.9; sklearn 1.7.2; pandas 2.3.3; NumPy 2.3.5; joblib 1.5.2'],
 ['Milestone 4 tuning','Python 3.14.4; sklearn 1.9.1; pandas 3.1.1; NumPy 2.5.5; joblib 1.6.0'],
 ['Prediction bundle','sklearn 1.9.1; NumPy 2.5.5; refitted for compatible inference'],
], [145,338])
small('Package changes can alter model behavior. Dataset hashes, seeds and versions support traceability, but identical seeds alone do not guarantee identical results across environments.')
evidence('[S7-S13].')

# 15
page(15,'Runbook and repository publication','Use the same Python environment for preparing the model, running notebooks, invoking predictions and starting the local frontend.')
head('Install and prepare')
code('python -m venv .venv\n.\\.venv\\Scripts\\python.exe -m pip install -r requirements.txt\n.\\.venv\\Scripts\\python.exe -m src.prediction --prepare-model')
body('Place the CSV in Student Depression Detection Dataset/Student_Depression_Dataset.csv. Activate .venv before using the shorter commands below, or prefix them with the project interpreter path. Select this same environment as the notebook kernel.')
head('Explore, train, predict and open the UI')
code('python -m src.inspect_dataset\npython -m src.training\npython -m src.tuning\npython -m src.prediction --input examples/student.json\npython -m frontend.server')
small('Open http://127.0.0.1:8000. Use --port 8001 if needed. Press Ctrl+C to stop. Training and tuning commands overwrite their respective generated artifacts; the prediction refit writes to a separate directory. Opening index.html directly cannot execute predictions.')
head('GitHub handoff')
body('A standalone Git repository was initialized inside the project to avoid uploading a neighboring project from the parent repository. The remote initial README was preserved and expanded. Milestones 1-3 were uploaded on main, followed by an expanded README.')
small('Recorded commits: 146fa3a (Milestones 1-3) and 4781695 (README). The later full-project release includes all milestones, frontend, dataset, reports and model artifacts. Temporary files, local environments, caches and secrets are excluded. Repository: https://github.com/Ayeshan-herath/students-depression-detection-system')
evidence('[S3], [S5], [S8], [S11], [S14], [S17].')

# 16
page(16,'Conclusions and evidence register','The project demonstrates a reproducible software workflow, while the predictive evidence remains limited to internal research validation.')
body('<b>Retain the baseline.</b> The selected forest outperformed the tested tuning procedure under the chosen internal F1 comparisons. Keep the tuned model separate. Resolve target measurement, provenance and Health_condition timing before interpreting the label as a valid health outcome. Obtain independent data and agree on the intended precision-recall tradeoff before further operational use.')
small('This document is an as-built snapshot, not a claim that every planned validation or production feature has been completed. No synthetic UI screenshot, external data source or unperformed test is presented as evidence.')
table(['ID','Local source / purpose'],[
 ['S1','Student Depression Detection Dataset/Student_Depression_Dataset.csv - source data'],
 ['S2','notebooks/student_depression_eda.ipynb; src/inspect_dataset.py - EDA'],
 ['S3','src/preprocessing.py - loading, splitting and transformations'],
 ['S4','notebooks/02_data_preprocessing.ipynb - preparation checks'],
 ['S5','src/training.py; notebooks/03_baseline_models.ipynb - model comparison'],
 ['S6','artifacts/models/cv_comparison.csv - saved baseline CV metrics'],
 ['S7','artifacts/models/evaluation.json - recorded test evaluation and versions'],
 ['S8','src/tuning.py; notebooks/04_model_tuning.ipynb - nested tuning'],
 ['S9','artifacts/tuning/tuning_summary.json - tuning procedure and decisions'],
 ['S10','artifacts/tuning/subgroup_metrics.csv; error_analysis.csv - group/error evidence'],
 ['S11','src/prediction.py; examples/student.json - inference contract and demo'],
 ['S12','artifacts/prediction/metadata.json - compatible bundle provenance'],
 ['S13','notebooks/05_prediction_pipeline.ipynb - prediction examples'],
 ['S14','frontend/server.py; index.html; app.js; styles.css; README.md - local UI'],
 ['S15','tests/test_frontend.py - 8 HTTP integration tests'],
 ['S16','tests/test_prediction.py - 10 prediction tests'],
 ['S17','README.md; requirements.txt; .gitignore; local Git history - handoff'],
], [36,447],size=7.7)
small('Source identifiers are relative to the project root. Data hash (SHA-256): ' + bundle['dataset_sha256'])

# 17
page(17,'Appendix / Example inference','An example of the input contract and compatible prediction output, not an additional validation result.')
example = read_json('examples/student.json')
sample = read_json('artifacts/prediction/example_prediction.json')
head('Example input record')
table(['Field','Example value'], list(example.items()), [240,243], size=8.5)
story[-1] = Spacer(1,2)
head('Observed application response')
table(['Output','Value'],[
    ['Predicted dataset label',sample['predicted_dataset_label']],
    ['Model score for Yes',f"{sample['model_score_yes']:.4f}"],
    ['Input warnings', '; '.join(sample['warnings']) or 'None for this example'],
    ['Model',sample['model']],
], [155,328],size=8.5)
story[-1] = Spacer(1,2)
small('The displayed score is an uncalibrated model output. A result for a single example is not accuracy evidence, and changing a feature does not demonstrate a causal effect. The same input can be entered in the frontend using its example button.')
evidence('[S11-S14]. Example response generated during report preparation in the active project environment.')

doc = SimpleDocTemplate(str(OUT),pagesize=A4,rightMargin=54,leftMargin=54,topMargin=58,bottomMargin=60,
                        title='Student Depression Detection System - Complete Project Report',
                        author='Student Depression Detection Project',subject='Milestones 1-5, local frontend, results and verification')
doc.build(story,onFirstPage=footer,onLaterPages=footer)
print(OUT)
