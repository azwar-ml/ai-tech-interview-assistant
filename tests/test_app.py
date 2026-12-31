from streamlit.testing.v1 import AppTest


def test_app_and_all_views_have_no_exceptions():
    app = AppTest.from_file("app.py").run(timeout=20)
    assert not app.exception

    for page_path in (
        "views/home.py",
        "views/prepare.py",
        "views/interview.py",
        "views/results.py",
        "views/question_bank.py",
        "views/settings.py",
    ):
        page = app.switch_page(page_path).run(timeout=20)
        assert not page.exception
