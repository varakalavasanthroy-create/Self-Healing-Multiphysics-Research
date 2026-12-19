import importlib.util
from pathlib import Path
import pytest

spec=importlib.util.spec_from_file_location('restricted_files',Path(__file__).parents[1]/'mcp/restricted_files.py')
module=importlib.util.module_from_spec(spec); spec.loader.exec_module(module)

@pytest.mark.parametrize('path',['../desktop.ini','.env','cases/registry.sqlite','C:/Windows/win.ini','docs/../../desktop.ini'])
def test_file_boundary(path):
    with pytest.raises(ValueError): module.resolve(path)
