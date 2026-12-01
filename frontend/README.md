# Local prediction frontend

Run these commands from the project root in your activated `.venv`:

```powershell
python -m src.prediction --prepare-model
python -m frontend.server
```

Open **http://127.0.0.1:8000**. Press Ctrl+C in the terminal to stop the server. Use `python -m frontend.server --port 8001` if port 8000 is occupied. Run the preparation command with the same Python environment as the server to avoid model-version mismatches.

The frontend uses plain HTML, CSS and JavaScript. Its Python server connects the form to `src.prediction.Predictor`; no additional packages are needed. A `file://` preview cannot run predictions, so use the server URL.

Select **Use example** for a synthetic demonstration, or enter your own values. Blank values use the model's existing training-based imputation. Unseen categories sent through the API are encoded as an all-zero feature block and flagged in the result. A fully blank form is rejected. Editing inputs clears the previous result. Validation and model-loading failures are shown in the form.

The result predicts a research dataset label. The displayed score is uncalibrated, and is not a diagnosis, clinical probability, or severity measure. Input notes identify unfamiliar or imputed values. Inputs and results are not saved by this demo. The service binds to localhost and has no authentication or public-deployment configuration.

Run the integration and prediction tests from the project root:

```powershell
python -m unittest discover -s tests -v
```

The frontend is included in the full-project GitHub release. It runs locally; no public web deployment has been configured.

The current MindScope design includes a navigation rail, responsive profile form, completion counts, a prediction panel, research-context copy action, and methodology disclosure. Screenshots are in `output/ui/`. Optional Google Fonts have system-font fallbacks.
