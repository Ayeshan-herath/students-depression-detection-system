# students-depression-detection-system

An ML-based system that identifies potential student depression risks using predictive models and data analysis to support early screening.

A research project covering dataset exploration, preprocessing, and baseline model comparison through **Milestone 3**.

## Completed milestones

1. **Exploratory data analysis:** structure, missing values, duplicates, distributions, and feature relationships with the target.
2. **Data preparation:** target encoding, a reproducible stratified 80/20 split, numerical scaling, and categorical encoding.
3. **Baseline modeling:** six candidates compared with five-fold training cross-validation; selection by positive-class F1, followed by evaluation of the selected model on the held-out split.

## Project structure

```text
notebooks/
  student_depression_eda.ipynb
  02_data_preprocessing.ipynb
  03_baseline_models.ipynb
src/
  __init__.py
  inspect_dataset.py
  preprocessing.py
  training.py
requirements.txt
```

## Dataset

Place the original CSV at:

```text
Student Depression Detection Dataset/Student_Depression_Dataset.csv
```

The local dataset contains 4,464 records and 13 columns. The target is `Depression` (`No = 0`, `Yes = 1`), with 1,201 positive records. Dataset files are not included in this repository; source attribution and redistribution terms were not supplied with the local files.

`Health_condition` is excluded from modeling pending clarification: every `Critical` record is labeled `Yes`, and every `Good` record is labeled `No`. This suggests a possible leakage concern and needs investigation. No rows are silently removed or corrected for unusual semester or cost values.

## Setup and execution

Use Python 3.14 with the pinned project dependencies. In PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m src.inspect_dataset
.\.venv\Scripts\python.exe -m src.training
```

Open the notebooks in milestone order in VS Code or another Jupyter client and select `.venv` as the kernel. Run the preprocessing notebook to generate its artifacts. Both notebooks accept the project root or `notebooks/` as their working directory.

Training generates the fitted preprocessing/model pipeline, CV tables, test predictions, and evaluation metadata under `artifacts/models/`. Generated artifacts and local environments are ignored by Git. For prediction, load only trusted joblib files and pass the expected raw feature columns to the fitted pipeline.

## Recorded baseline results

The latest saved local Milestone 3 run selected **balanced random forest**. Mean training CV F1 was **0.541**. Its held-out scores were:

| Metric | Score |
| --- | ---: |
| Positive-class F1 | 0.513 |
| Precision | 0.450 |
| Recall | 0.596 |
| ROC AUC | 0.727 |
| Accuracy | 0.695 |

The saved run used Python 3.13.9, scikit-learn 1.7.2, pandas 2.3.3, NumPy 2.3.5 and joblib 1.5.2. The currently pinned environment uses newer versions, so exact results can differ. Each new run records its package versions and dataset hash in `evaluation.json`.

Preprocessing is fitted separately inside each CV fold. The test set does not select the winning model or its threshold. Accuracy alone is insufficient: always predicting `No` would achieve about 73.1% accuracy but detect no positive cases.

## Limitations

This is an internal research prototype. Dataset provenance, target measurement, field definitions and collection timing remain unverified. Full-dataset EDA occurred before splitting, so the holdout is not untouched by exploration. Results do not establish clinical diagnostic performance; independent data is needed for further validation.
