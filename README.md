# SD24081 Lab Report 6 — Australian Rainfall MLOps

**Course:** BSD3513 Introduction to Artificial Intelligence  
**Topic:** Chapter 8 — AI Systems Engineering and Governance  
**Student ID:** SD24081  
**Project:** Predict whether it will rain tomorrow using Australian weather observations.

## 1. Project overview

This project demonstrates an end-to-end MLOps workflow using the `weatherAUS.csv` dataset. The target is `RainTomorrow` (`Yes` or `No`). The web application supports exploratory data analysis, model training, experiment comparison and prediction. A FastAPI service exposes the saved custom model, Docker packages the web app and API, and GitHub Actions runs automated checks.

The included dataset is the prepared version of the file supplied for this assignment. The original `Date` column is converted into a numeric `Month` column. This keeps a seasonal signal while avoiding a high-cardinality date string. The prepared file retains 145,460 rows and 23 columns.

Dataset source: [Rain in Australia — Kaggle](https://www.kaggle.com/datasets/jsphyg/weather-dataset-rattle-package). See `data/README.md` for details.

## 2. Software requirements

- Python 3.11
- Git
- Docker Desktop (for local container testing)
- Internet access for package installation and first-time deployment

### Windows PowerShell setup

```powershell
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
```

If PowerShell blocks activation, run `Set-ExecutionPolicy -Scope Process Bypass`, then activate again.

### Start the Streamlit application

```powershell
streamlit run Home.py
```

Open `http://localhost:8501`. Under **Use your own data**, choose **Rainfall Data Studio**. The included **Australian Rainfall** dataset is selected by default. The user can also upload another CSV or Excel file.

## 3. Explore the dataset (EDA)

In Rainfall Data Studio, open **1. Explore data (EDA)** and inspect:

1. **Overview:** rows, columns, missing values, duplicates and column summaries.
2. **One column:** class distribution and numeric feature distributions.
3. **Two columns:** compare rainfall outcomes with humidity, pressure or rain today.
4. **Correlation:** inspect relationships between numeric weather features.
5. **Data quality:** review missing values, high-cardinality columns and class imbalance.

Important observations from the supplied dataset:

- 145,460 original records and 23 columns; no exact duplicate rows were found.
- `RainTomorrow` has 3,267 missing values (2.25%); these rows are excluded from supervised training.
- Among rows with a known target, 77.58% are `No` and 22.42% are `Yes`, so accuracy alone is not enough. Macro-F1 and the recall for `Yes` should also be checked.
- `Sunshine` has 48.01% missing values, `Evaporation` 43.17%, and `Cloud3pm` 40.81%. Numeric missing values are median-imputed inside the training pipeline; categorical gaps receive a separate missing category.

## 4. Train three experiments in the web app

On **Rainfall Data Studio**, choose:

- Target: `RainTomorrow`
- Models: `Logistic Regression` and `Random Forest`
- Test data: 20%
- Cross-validation folds: 3

Run the experiments below. Change one setting at a time from the first run, and inspect **Experiment history** after each run.

| Experiment | Number of trees | Maximum depth | What changes |
|---|---:|---:|---|
| Run 1 | 50 | 12 | Baseline setting |
| Run 2 | 100 | 12 | Tree count only |
| Run 3 | 50 | 8 | Maximum depth only, compared with Run 1 |

The training pipeline uses a stratified train/test split, preprocessing (median imputation, one-hot encoding and numeric scaling), cross-validation and a baseline classifier. It selects the candidate with the highest cross-validation macro-F1.

The app limits training to a reproducible random sample of up to 20,000 rows so that the experiment remains practical on a student computer or cloud service. The full dataset is still used for EDA.

## 5. Record the experiments in MLflow and save the API model

Open a terminal in the project root. The following commands record model candidates in MLflow and save `models/custom_classification.joblib` for the API.

```powershell
python -m mlops_lab.train_custom classification data/weatherAUS.csv --target RainTomorrow --models "Logistic Regression" "Random Forest" --folds 3 --trees 50 --max-depth 12
python -m mlops_lab.train_custom classification data/weatherAUS.csv --target RainTomorrow --models "Logistic Regression" "Random Forest" --folds 3 --trees 100 --max-depth 12
python -m mlops_lab.train_custom classification data/weatherAUS.csv --target RainTomorrow --models "Logistic Regression" "Random Forest" --folds 3 --trees 50 --max-depth 8
```

Or run the three commands together using `scripts/run_rainfall_experiments.ps1`.

Start MLflow:

```powershell
mlflow ui --backend-store-uri sqlite:///mlflow.db
```

Open `http://localhost:5000` and select the `mlops-lab-custom-classification` experiment. The training commands save the latest selected model to `models/custom_classification.joblib`. Commit this model file to GitHub after training so that the Docker API can load it.

## 6. Start and test the FastAPI service

```powershell
uvicorn api.main:app --reload
```

Open `http://localhost:8000/docs`.

- `GET /custom/classification` shows the saved model, target and expected input fields.
- `POST /predict/custom/classification` returns `predicted_RainTomorrow`, confidence and warnings.

Example JSON files are included in `api_examples/`:

- `rainfall_valid_request.json` — valid request, expected HTTP 200.
- `rainfall_invalid_request.json` — `Month` is text instead of a number, expected HTTP 422.

The Streamlit **Rainfall API Prediction** page sends requests to FastAPI when `API_URL` is configured. Otherwise it uses the same saved model locally.

## 7. Docker packaging

Start Docker Desktop, then run:

```powershell
docker compose up --build
```

Check container status:

```powershell
docker compose ps
```

Both `api` and `app` should show as running/healthy. Open:

- Streamlit: `http://localhost:8501`
- FastAPI docs: `http://localhost:8000/docs`

Stop the containers with `Ctrl+C`, then run `docker compose down`.

If Docker cannot be installed, use the Docker job in GitHub Actions as the assignment permits, and include a screenshot of the successful job.

## 8. Automated testing and GitHub

Install development tools through `requirements-dev.txt`, then run:

```powershell
ruff check .
pytest
```

The GitHub Actions workflow `.github/workflows/ci.yml` runs linting, tests, builds both Docker images and starts the containers to check health.

Create a **Public** GitHub repository named `SD24081_Lab6`, upload the complete project folder (not only `Home.py`), and push all changes. Check the **Actions** tab and save a screenshot showing the successful workflow.

## 9. Deploy Streamlit Community Cloud

1. Push the project to GitHub.
2. Sign in at [Streamlit Community Cloud](https://share.streamlit.io) using GitHub.
3. Create an app from the `SD24081_Lab6` repository and `main` branch.
4. Set the main file path to `Home.py`.
5. Select Python 3.11 in Advanced settings.
6. Deploy and verify that the public app opens and makes a prediction from the Rainfall API Prediction page.

If the API is hosted separately (for example, on Render), set the Streamlit app secret `API_URL` to the public FastAPI base URL. Do not include private tokens or credentials in the repository.

## 10. Data flow explanation

1. The user opens the Streamlit web app and selects the rainfall project.
2. The web app reads the weather dataset, displays EDA, and collects weather inputs.
3. For an API prediction, Streamlit sends a JSON request to FastAPI at `/predict/custom/classification`.
4. FastAPI checks that all required fields are present and have the correct types. Invalid input returns HTTP 422.
5. FastAPI loads `models/custom_classification.joblib` and passes the weather values through the saved preprocessing and Logistic Regression pipeline.
6. The model returns `Yes` or `No` with a confidence score. FastAPI sends the result to Streamlit, which displays it to the user.
7. Docker packages the API and Streamlit services. GitHub Actions tests the code and builds the images after each push.

## 11. Important model limitation

The target is imbalanced and the selected model does not detect every rainy day. In the held-out test sample, the selected Logistic Regression model detected 432 of 880 actual `Yes` cases (recall 49.1%) and missed 448. Therefore, this prototype must not be used as an official weather warning. A real service should use a chronological test split, calibrate the probability threshold for higher rain recall, monitor model drift and be checked against official meteorological forecasts.

## Submission evidence checklist

- [ ] GitHub repository URL
- [ ] Public Streamlit app URL
- [ ] Screenshot of EDA and data-quality findings
- [ ] Screenshot of three-run experiment history
- [ ] Screenshot of MLflow experiment comparison
- [ ] Screenshot of valid API request (HTTP 200)
- [ ] Screenshot of invalid API request (HTTP 422)
- [ ] Screenshot of `docker compose ps` showing healthy services, or successful GitHub Actions Docker job
- [ ] Screenshot of successful GitHub Actions test job
- [ ] Screenshot of the deployed Streamlit app making a prediction
