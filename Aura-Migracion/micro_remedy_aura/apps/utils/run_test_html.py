import os
import unittest

import django
import HtmlTestRunner

from micro_remedy_aura.settings import test_local

# Configura settings de Django manualmente
os.environ["DJANGO_SETTINGS_MODULE"] = "micro_remedy_aura.settings.test_local"
django.setup()

test_local.DATABASES["default"]["NAME"] = "test_test_interferencias"

if __name__ == "__main__":
    loader = unittest.TestLoader()
    tests = loader.discover("apps/remedy/test")
    runner = HtmlTestRunner.HTMLTestRunner(
        output="reports/remedy",
        verbosity=2,
        report_title="Remedy Test Report",
        descriptions=True,
    )
    runner.run(tests)
