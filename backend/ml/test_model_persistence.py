"""Tests for storage-backed .joblib persistence independent of Celery."""

import tempfile
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings

from .model_persistence import persist_training_result
from .models import Dataset, TrainingJob

User = get_user_model()


class ModelPersistenceTests(TestCase):
    def test_persists_pipeline_metrics_and_job_state(self):
        user = User.objects.create_user(username="persistence-owner")
        dataset = Dataset.objects.create(owner=user, name="Persistence dataset")
        job = TrainingJob.objects.create(dataset=dataset)

        with tempfile.TemporaryDirectory() as media_root:
            with override_settings(MEDIA_ROOT=media_root):
                with patch("ml.model_persistence.joblib.dump") as dump:

                    def serialize(_pipeline, buffer, compress=0):
                        buffer.write(b"fitted pipeline")

                    dump.side_effect = serialize
                    model = persist_training_result(
                        job,
                        object(),
                        {"accuracy": 0.8},
                        {"n_estimators": 25},
                        {"feature_schema": [{"name": "area", "position": 0}]},
                    )

                job.refresh_from_db()
                self.assertEqual(job.status, TrainingJob.Status.COMPLETED)
                self.assertEqual(job.metrics, {"accuracy": 0.8})
                self.assertEqual(job.hyperparameters["n_estimators"], 25)
                self.assertTrue(model.model_file.name.endswith(".joblib"))
                with model.model_file.open("rb") as artifact:
                    self.assertEqual(artifact.read(), b"fitted pipeline")
