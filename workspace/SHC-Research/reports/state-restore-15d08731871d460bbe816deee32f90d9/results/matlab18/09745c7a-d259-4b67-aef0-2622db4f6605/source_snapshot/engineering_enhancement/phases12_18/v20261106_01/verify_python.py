"""Execute and retain actual tests for provenance/UQ/held-out gates."""
import io
import json
import unittest
from datetime import datetime,timezone
from pathlib import Path
ROOT=Path(__file__).resolve().parent
suite=unittest.defaultTestLoader.discover(str(ROOT),pattern='test_evidence_pipeline.py')
log=io.StringIO();result=unittest.TextTestRunner(stream=log,verbosity=2).run(suite)
(ROOT/'PYTHON_TEST_LOG.txt').write_text(log.getvalue())
record={'executedUTC':datetime.now(timezone.utc).isoformat(),'total':result.testsRun,
        'failed':len(result.failures),'errors':len(result.errors),'skipped':len(result.skipped),
        'status':'PASSED' if result.wasSuccessful() else 'FAILED','scientificValidation':'NOT_ESTABLISHED'}
(ROOT/'PYTHON_TEST_RESULTS.json').write_text(json.dumps(record,indent=2));print(json.dumps(record))
if not result.wasSuccessful():raise SystemExit(1)
