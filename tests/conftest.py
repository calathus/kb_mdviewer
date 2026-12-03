import shutil
from pathlib import Path

import pytest

from kb_mdviewer import create_app


@pytest.fixture
def document_root(tmp_path):
    seed = Path(__file__).parent / "fixtures" / "documents"
    return shutil.copytree(seed, tmp_path / "documents")


@pytest.fixture
def make_app(document_root):
    def create(**settings):
        return create_app({"DOCUMENT_ROOT": document_root, "URL_PREFIX": "", **settings})

    return create


@pytest.fixture
def client(make_app):
    return make_app().test_client()
