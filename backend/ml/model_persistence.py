"""Persist a fitted scikit-learn pipeline as an owner-linked job artifact.

This storage helper is independent of task queues so it remains usable by a
future synchronous command, Celery task, or other training runner.
"""

from io import BytesIO

import joblib
from django.core.files.base import ContentFile
from django.db import transaction
from django.utils import timezone

from .models import TrainedModel, TrainingJob


def persist_training_result(job, pipeline, metrics, hyperparameters, metadata):
    """Save the fitted pipeline and mark its TrainingJob completed."""
    buffer = BytesIO()
    joblib.dump(pipeline, buffer, compress=3)
    trained_model = TrainedModel(
        job=job,
        name=f"Random Forest — {job.dataset.name}"[:255],
        metadata=metadata,
    )
    trained_model.model_file.save(
        f"training-{job.pk}.joblib", ContentFile(buffer.getvalue()), save=False
    )
    artifact_name = trained_model.model_file.name

    try:
        with transaction.atomic():
            trained_model.save()
            job.hyperparameters = hyperparameters
            job.metrics = metrics
            job.status = TrainingJob.Status.COMPLETED
            job.error_message = ""
            job.completed_at = timezone.now()
            job.save(
                update_fields=(
                    "hyperparameters",
                    "metrics",
                    "status",
                    "error_message",
                    "completed_at",
                )
            )
    except Exception:
        trained_model.model_file.storage.delete(artifact_name)
        raise

    return trained_model
