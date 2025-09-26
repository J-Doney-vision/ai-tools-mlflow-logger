import os
from time import time
from typing import Any, Dict, Optional

import mlflow


__all__ = ["MLFlowLogger", "MLFlowExperimentNotFound", "MLFlowRunNotFound"]


class MLFlowExperimentNotFound(Exception):
    pass


class MLFlowRunNotFound(Exception):
    pass


class MLFlowLogger:
    def __init__(
        self,
        tracking_uri: Optional[str] = None,
        experiment_name: Optional[str] = None,
        run_id: Optional[str] = None,
        tags: Optional[Dict[str, Any]] = None,
    ) -> None:
        """Create a logger for MLFlow.

        Args:
            tracking_uri (str, optional): Tracking URI to MLFlow server.
                If None is passed, will read MLFLOW_TRACKING_URI from environment.
                Defaults to None.
            experiment_name (str, optional): Name of the experiment
                on the MLFlow server. If None is passed, will read MLFLOW_TRACKING_URI
                from environment. Defaults to None.
            run_id (str, optional): Run id of an existing run,
                useful to continue logging from an unfinished experiment.
                Defaults to None.
            tags (Dict[str, Any], optional): Tags for the mlflow experiment. If run_id
                is passed, tags will be ignored. Defaults to None.

        Raises:
            MlflowExperimentNotFound: _description_
        """
        self.tracking_uri = tracking_uri
        self.experiment_name = experiment_name

        if self.tracking_uri is None:
            self.tracking_uri = os.environ["MLFLOW_TRACKING_URI"]
        if self.experiment_name is None:
            self.experiment_name = os.environ["MLFLOW_EXPERIMENT_NAME"]

        self.mlflow_client = mlflow.tracking.MlflowClient(
            tracking_uri=self.tracking_uri,
        )

        self.experiment = self.mlflow_client.get_experiment_by_name(
            self.experiment_name
        )

        if self.experiment is None:
            raise MLFlowExperimentNotFound(
                f"Experiment {self.experiment_name} does not exist!"
            )

        self.experiment_id = self.experiment.experiment_id

        if run_id is None:
            self.run = self.mlflow_client.create_run(
                experiment_id=self.experiment_id, tags=tags
            )
            self.run_id = self.run.info.run_id
        else:
            run_infos = self.mlflow_client.list_run_infos(self.experiment_id)
            run_exist = False
            for ri in run_infos:
                if run_id == ri.run_id:
                    run_exist = True
                    break

            if run_exist:
                self.run_id = run_id
            else:
                raise MLFlowRunNotFound(
                    f"run_id {run_id} doesn't exist in experiment {self.experiment_name}."
                )

    def log_hparams(self, hparams: Dict[str, Any]) -> None:
        for k, v in hparams.items():
            self.mlflow_client.log_param(self.run_id, k, v)

    def log_metrics(self, metrics: Dict[str, Any], step: int) -> None:
        timestamp_ms = int(time() * 1000)

        for k, v in metrics.items():
            self.mlflow_client.log_metric(self.run_id, k, v, timestamp_ms, step)

    def log_artifact(self, path: str, artifact_path: Optional[str] = None) -> None:
        self.mlflow_client.log_artifact(self.run_id, path, artifact_path)

    def log_artifacts(self, path: str, artifact_path: Optional[str] = None) -> None:
        if not os.path.isdir(path):
            raise NotADirectoryError

        self.mlflow_client.log_artifacts(self.run_id, path, artifact_path)
