from pathlib import Path

import pytest

from pytestarch import get_evaluable_architecture

REPO_ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture(scope="session")
def workspace_arch():
    return get_evaluable_architecture(
        str(REPO_ROOT),
        str(REPO_ROOT),
        exclusions=("*__pycache__*", "*.venv*", "*tests*", "*__init__.py"),
        # keep pydantic, aws_lambda_powertools, custom_core, *_models, ...
        # in the graph so we can reason about cross-package imports
        exclude_external_libraries=False,
    )
