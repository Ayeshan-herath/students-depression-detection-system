# Student Depression Detection System

A machine learning research project that explores student survey data and compares models for predicting the dataset's depression label. This repository covers **Milestones 1–3**: exploratory analysis, preprocessing, and baseline model selection.

## Completed milestones

1. **Exploratory data analysis:** structure, missing values, duplicates, distributions, and feature relationships with the target.
2. **Data preparation:** target encoding, a reproducible stratified 80/20 split, numerical scaling, and categorical encoding.
3. **Baseline modeling:** six candidates compared with five-fold training cross-validation; selection by positive-class F1, followed by evaluation of the selected model on the held-out split.

| Milestone | Notebook | Main outcome |
| --- | --- | --- |
| 1: EDA | [Dataset exploration](notebooks/student_depression_eda.ipynb) | Profiled 4,464 records and identified a possible leakage concern |
| 2: Preprocessing | [Data preparation](notebooks/02_data_preprocessing.ipynb) | Created training/test splits and a reusable preprocessing transformer |
| 3: Baselines | [Model comparison](notebooks/03_baseline_models.ipynb) | Selected balanced random forest by training CV F1 |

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

| Field group | Columns |
| --- | --- |
| Numerical inputs | `Age`, `Current_semester`, `CGPA`, `Cost_without_study` |
| Categorical inputs | `Gender`, `Family_background`, `Relationship_status`, `Marital_status`, `Living_style`, `friend_circle`, `Home_division` |
| Excluded field | `Health_condition` |
| Target | `Depression` |

The initial checks found no blank values or exact duplicate rows. Positive labels account for 26.9% of records; negative labels account for 73.1%. The dataset has no student identifier, so exact-row checks cannot establish whether students appear more than once.

`Health_condition` is excluded from modeling pending clarification: every `Critical` record is labeled `Yes`, and every `Good` record is labeled `No`. This suggests a possible leakage concern and needs investigation. No rows are silently removed or corrected for unusual semester or cost values.

## Setup and execution

Use Python 3.14 with the pinned project dependencies. In PowerShell:

```powershell
git clone https://github.com/Ayeshan-herath/students-depression-detection-system.git
cd students-depression-detection-system
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Add the dataset at the path shown above, then inspect it and train the baseline models:

```powershell
.\.venv\Scripts\python.exe -m src.inspect_dataset
.\.venv\Scripts\python.exe -m src.training
```

Open the notebooks in milestone order in VS Code or another Jupyter client and select `.venv` as the kernel. Run each notebook from top to bottom. Run the preprocessing notebook to generate its artifacts. The notebooks accept the project root or `notebooks/` as their working directory.

## Preprocessing and validation

- Encode the target as `No = 0` and `Yes = 1`.
- Use a stratified 80/20 split with seed 42: 3,571 training records and 893 test records.
- Impute numerical values with training medians and apply standard scaling.
- Impute categorical values with training modes and apply one-hot encoding; unseen categories are accepted.
- Fit a fresh preprocessing pipeline inside each cross-validation fold.
- Select the model using mean positive-class F1 across five training folds. Evaluate the winner on the held-out test split using its default prediction rule.

No class resampling is applied. Some candidates use class weights during fitting. The pipeline includes imputation for future missing inputs even though the supplied CSV has no blanks.

Training generates the fitted preprocessing/model pipeline, CV tables, test predictions, and evaluation metadata under `artifacts/models/`. Generated artifacts and local environments are ignored by Git. For prediction, load only trusted joblib files and pass the expected raw feature columns to the fitted pipeline.

## Recorded baseline results

| Candidate | Mean training CV F1 |
| --- | ---: |
| Balanced random forest | **0.541** |
| Balanced logistic regression | 0.518 |
| Balanced decision tree | 0.498 |
| Histogram gradient boosting | 0.384 |
| Logistic regression | 0.287 |
| Majority-class dummy | 0.000 |

The latest saved local Milestone 3 run selected **balanced random forest**. Mean training CV F1 was **0.541**. Its held-out scores were:

| Metric | Score |
| --- | ---: |
| Positive-class F1 | 0.513 |
| Precision | 0.450 |
| Recall | 0.596 |
| ROC AUC | 0.727 |
| Accuracy | 0.695 |

The test confusion matrix contains 478 true negatives, 175 false positives, 97 false negatives, and 143 true positives. These counts refer to the dataset labels, whose measurement method remains unverified.

The saved run used Python 3.13.9, scikit-learn 1.7.2, pandas 2.3.3, NumPy 2.3.5 and joblib 1.5.2. The currently pinned environment uses newer versions, so exact results can differ. Each new run records its package versions and dataset hash in `evaluation.json`.

Preprocessing is fitted separately inside each CV fold. The test set does not select the winning model or its threshold. Accuracy alone is insufficient: always predicting `No` would achieve about 73.1% accuracy but detect no positive cases.

## Generated outputs

| Location | Contents |
| --- | --- |
| `artifacts/preprocessing/` | Raw splits, prepared feature matrices, fitted transformer, and metadata |
| `artifacts/models/` | Selected pipeline, CV comparison and fold scores, test predictions, training row indexes, and evaluation metadata |

The repository tracks source code, notebooks, dependency requirements, and documentation. Local data, model binaries, environments, and generated outputs are ignored. The published scope ends at Milestone 3.

## Limitations

This is an internal research prototype. Dataset provenance, target measurement, field definitions and collection timing remain unverified. Full-dataset EDA occurred before splitting, so the holdout is not untouched by exploration. Results do not establish clinical diagnostic performance; independent data is needed for further validation.
