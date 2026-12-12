"""The Day 7 starting point deliberately has no training execution API."""

from django.test import TestCase
from django.urls import Resolver404, resolve


class TrainingApiDisabledTests(TestCase):
    def test_training_job_routes_are_not_registered(self):
        for path in (
            "/api/ml/training-jobs/",
            "/api/ml/training-jobs/1/",
            "/api/ml/training-jobs/1/download/",
        ):
            with self.subTest(path=path), self.assertRaises(Resolver404):
                resolve(path)
