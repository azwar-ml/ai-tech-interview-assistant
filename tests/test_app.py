from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

PAGES = ["home", "prepare", "interview", "results", "settings"]
APP_FILE = Path(__file__).resolve().parents[1] / "app.py"


def test_app_opens_on_home():
    app = AppTest.from_file(str(APP_FILE)).run(timeout=20)
    assert not app.exception
    assert "interview answers" in app.title[0].value


@pytest.mark.parametrize("name", PAGES)
def test_every_page_opens(name):
    app = AppTest.from_file(str(APP_FILE)).run(timeout=20)
    app.switch_page(f"views/{name}.py").run(timeout=20)
    assert not app.exception


def test_interview_setup_and_short_answer():
    app = AppTest.from_file(str(APP_FILE)).run(timeout=20)
    app.switch_page("views/interview.py").run(timeout=20)
    assert not app.exception

    start = next(
        (button for button in app.button if button.label == "Start interview"),
        None,
    )
    assert start is not None
    start.click().run(timeout=20)
    assert not app.exception

    if app.text_area:
        app.text_area[0].set_value("ok")
        submit = next(
            (button for button in app.button if button.label == "Submit answer"),
            None,
        )
        if submit is not None:
            submit.click().run(timeout=20)
            assert "Give a real attempt" in "\n".join(
                message.value for message in app.error
            )
