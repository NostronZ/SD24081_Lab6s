# Dataset: Australian Rainfall Prediction

- Source dataset: [Rain in Australia (Kaggle)](https://www.kaggle.com/datasets/jsphyg/weather-dataset-rattle-package).
- Original file supplied for this assignment: `weatherAUS.csv` (145,460 rows, 23 columns).
- Target: `RainTomorrow` (`Yes` / `No`).
- Transformation in this project: the original `Date` field is replaced with `Month`, extracted from the date, to retain a seasonal input while avoiding a high-cardinality date string. The prepared dataset still contains 23 columns.
- No personal or confidential information is used.
- Missing target values are excluded during supervised training. Numeric feature gaps are median-imputed and categorical gaps are assigned a dedicated missing category inside the model pipeline.
