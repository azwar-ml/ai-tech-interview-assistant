import pytest
from streamlit.testing.v1 import AppTest

PAGES = ["home", "prepare", "interview", "results", "settings"]


def test_app_opens_on_home():
    app = AppTest.from_file("app.py").run(timeout=20)
    assert not app.exception
    assert "interview answers" in app.title[0].value


@pytest.mark.parametrize("name", PAGES)
def test_every_page_opens(name):
    app = AppTest.from_file("app.py").run(timeout=20)
    app.switch_page(f"views/{name}.py").run(timeout=20)
    assert not app.exception
