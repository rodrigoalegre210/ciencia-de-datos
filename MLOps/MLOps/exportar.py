import mlflow

mlflow.set_tracking_uri("sqlite:///mlflow.db")
mlflow.artifacts.download_artifacts(
    "models:/churn-gbm-serve@champion",
    dst_path="Docker/churn-api/model"
)