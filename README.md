# MindScope | Student Depression Detection System

A machine learning research project covering the complete workflow: dataset exploration, preprocessing, baseline comparison, nested tuning, validated inference, and a local browser interface.

![MindScope prediction studio](output/ui/mindscope-desktop.png)

## What is included

| Milestone | Deliverable | Outcome |
| --- | --- | --- |
| 1: EDA | [Exploration notebook](notebooks/student_depression_eda.ipynb) | Profiled 4,464 records and reviewed possible leakage |
| 2: Preprocessing | [Preparation notebook](notebooks/02_data_preprocessing.ipynb) | Reproducible stratified split and training-only transformations |
| 3: Baselines | [Comparison notebook](notebooks/03_baseline_models.ipynb) | Selected balanced random forest by training CV F1 |
| 4: Tuning | [Tuning notebook](notebooks/04_model_tuning.ipynb) | Nested parameter/threshold search did not improve F1; retained baseline |
| 5: Predictions | [Prediction notebook](notebooks/05_prediction_pipeline.ipynb) | Input validation, compatible model packaging and JSON CLI |
| Frontend | [Local UI](frontend/) | Responsive MindScope prediction studio with real model inference |
| Documentation | [Complete project report](output/pdf/student_depression_detection_project_report.pdf) | Methods, results, engineering fixes, tests and limitations |

## Quick start

Use Python 3.14 with the pinned project dependencies. From PowerShell:

```powershell
git clone https://github.com/Ayeshan-herath/students-depression-detection-system.git
cd students-depression-detection-system
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m src.prediction --prepare-model
.\.venv\Scripts\python.exe -m frontend.server
```

Open **http://127.0.0.1:8000**, select **Load demo profile**, then **Generate prediction**. Stop the server with Ctrl+C. Use `--port 8001` if port 8000 is occupied. The example is synthetic. The demo does not save profiles or predictions.

Prepare the bundle using the same environment that runs the server. This refits the selected baseline on the original training split and prevents incompatible saved-model package versions from being loaded. It does not re-evaluate the test set. Select `.venv` as the notebook kernel too.

## Project structure

```text
frontend/                          HTML, CSS, JavaScript and local Python server
src/                               Data preparation, training, tuning and inference
notebooks/                         Milestones 1-5
tests/                             Prediction and HTTP integration tests
examples/student.json              Synthetic input record
Student Depression Detection Dataset/  CSV and Excel source files
artifacts/preprocessing/            Splits, transformer and metadata
artifacts/models/                   Milestone 3 pipeline and evaluation
artifacts/tuning/                   Nested CV, errors, subgroup metrics and candidate
artifacts/prediction/               Compatible baseline refit and metadata
output/pdf/                        Complete technical report
output/ui/                         Desktop, empty-state and mobile screenshots
scripts/                           Report generation and frontend development utilities
requirements.txt                   Application/notebook dependencies
```

This full-project release includes the dataset, saved artifacts, reports and screenshots. Temporary files (`tmp/`), virtual environments, caches, credentials and local tool settings are excluded.

## Dataset and inputs

The CSV contains **4,464 records and 13 columns**. `Depression` is the target (`No = 0`, `Yes = 1`); 1,201 records (26.9%) are positive. The pipeline reads `Student Depression Detection Dataset/Student_Depression_Dataset.csv`; an Excel copy is included as supplied.

| Role | Fields |
| --- | --- |
| Numerical | `Age`, `Current_semester`, `CGPA`, `Cost_without_study` |
| Categorical | `Gender`, `Family_background`, `Relationship_status`, `Marital_status`, `Living_style`, `friend_circle`, `Home_division` |
| Excluded | `Health_condition` |
| Target | `Depression` |

There are no blank values or exact duplicate rows in the source CSV. There is no student identifier to establish whether students appear more than once. The dataset source, redistribution terms and label measurement method were not supplied with the local files; no dataset license is asserted here.

`Health_condition` remains excluded: every Critical record is labeled Yes and every Good record No. This raises a possible leakage concern that needs source documentation; it is not proof of leakage. Semester endpoints and cost definitions remain unverified.

## Preparation and validation

- Stratified 80/20 split, seed 42: **3,571 training** and **893 test** records.
- Numerical features: training-median imputation and standard scaling.
- Categorical features: training-mode imputation and one-hot encoding.
- Preprocessing is fitted independently inside every cross-validation fold.
- No resampling; some estimators use class weights during fitting.
- Positive-class F1 selects the baseline; precision, recall, average precision, ROC AUC and accuracy are also recorded.

The full dataset was explored before splitting. The test split was evaluated in Milestone 3 and kept out of later tuning decisions, but it is not completely untouched by exploration.

## Recorded baseline results

| Candidate | Mean training CV F1 |
| --- | ---: |
| Balanced random forest | **0.541** |
| Balanced logistic regression | 0.518 |
| Balanced decision tree | 0.498 |
| Histogram gradient boosting | 0.384 |
| Logistic regression | 0.287 |
| Majority-class dummy | 0.000 |

The latest saved Milestone 3 test evaluation reports:

| F1 | Precision | Recall | ROC AUC | Accuracy |
| ---: | ---: | ---: | ---: | ---: |
| 0.513 | 0.450 | 0.596 | 0.727 | 0.695 |

Its confusion matrix has **478 true negatives, 175 false positives, 97 false negatives and 143 true positives**. This saved run used Python 3.13.9, scikit-learn 1.7.2, pandas 2.3.3, NumPy 2.3.5 and joblib 1.5.2. Current pinned versions differ; exact results can change. Versions and dataset hashes are recorded in artifact metadata.

## Tuning decision

Milestone 4 uses five outer folds with an inner three-fold search over 14 configurations. Thresholds are chosen from inner out-of-fold predictions. Pooled outer-fold F1 scores were:

| Procedure | F1 |
| --- | ---: |
| Original forest rerun | **0.541** |
| Nested parameter search | 0.530 |
| Parameter and threshold search | 0.523 |

Tuning did not demonstrate improvement, so the original baseline configuration remains preferred. The tuned bundle is retained separately. These training-only nested scores are not test scores or independent validation of the final candidate. Tuning used scikit-learn 1.9.1; its baseline rerun is not the exact Milestone 3 fitted model.

## Prediction interface

In an activated `.venv`:

```powershell
python -m src.prediction --prepare-model
python -m src.prediction --input examples/student.json
python -m frontend.server
```

Supply all 11 field names; use explicit null/blank values for training-based imputation. Missing keys, extra fields, all-missing records, invalid numeric values and out-of-scale CGPA are rejected. Unseen categories and values outside observed ranges are flagged. The UI clears stale results after edits and can copy a result together with its research context.

The prediction bundle is a compatible refit of the selected forest configuration on training rows, without test evaluation. Earlier test scores are not independently measured performance of this exact refit. Model scores are uncalibrated and must not be presented as clinical probabilities or severity ratings. Load only trusted joblib files.

## Reproduce analysis and tests

```powershell
python -m src.inspect_dataset
python -m src.training
python -m src.tuning
python -m unittest discover -s tests -v
node --check frontend/app.js
```

Run the notebooks in order using the project kernel. Training and tuning overwrite their respective generated artifacts. **18 automated tests** cover prediction consistency, validation, model compatibility, HTTP behavior and error handling. Browser checks also covered desktop/mobile layouts, live prediction, completion counts, reset, stale-result clearing, warnings, methodology disclosure and clipboard output.

The optional browser QA utility `scripts/verify_frontend.cjs` requires Playwright and an installed browser; it is separate from the Python application dependencies. Set `PLAYWRIGHT_MODULE` to an existing module path if it is not installed in the local Node environment. It uses `http://127.0.0.1:8020` by default; set `FRONTEND_URL` to override.

Report generation uses ReportLab and the Segoe UI fonts on Windows. Install `requirements-report.txt` into a separate reporting environment to run `python scripts/build_project_report.py`. The report uses saved result artifacts and the recorded example response; it does not retrain the project.

## Limitations

This is a research prototype, not a diagnostic tool. Both Yes and No can be incorrect. Target definitions, source provenance and collection timing remain unverified; subgroup analyses are exploratory, and external validation is still needed. The local server binds to localhost and has no authentication or public-deployment configuration.
