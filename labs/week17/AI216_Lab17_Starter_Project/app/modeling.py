from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from app.data import CATEGORICAL_COLUMNS, NUMERIC_COLUMNS


def build_pipeline() -> Pipeline:
    """Build one preprocessing-and-classification pipeline."""
    # TODO:
    # - Numeric path: imputation and scaling.
    # - Categorical path: imputation and OneHotEncoder(handle_unknown="ignore").
    # - Combine paths with ColumnTransformer.
    # - Return a Pipeline ending in LogisticRegression(max_iter=1000).
    raise NotImplementedError("Build the preprocessing and model pipeline.")


def compute_metrics(y_true, predictions, probabilities) -> dict:
    """Return accuracy, precision, recall, F1, and ROC-AUC where defined."""
    # TODO: use sklearn.metrics; set zero_division=0 for precision/recall/F1.
    # Return ROC-AUC as None when y_true contains only one class.
    raise NotImplementedError("Implement classification metrics.")
