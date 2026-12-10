import pytest
from marketplace.module03 import run_session

@pytest.mark.parametrize('number', range(13,19))
def test_session(number,tmp_path):
    result=run_session(number,tmp_path)
    assert result['status']=='passed' and result['rows']
    assert (tmp_path/'results.json').exists()
