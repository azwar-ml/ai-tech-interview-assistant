from coach.bank.search import lesson_for_question, load_starter_questions
from coach.viz.concepts.cache_latency import cache_latency_figure
from coach.viz.concepts.decision_threshold import decision_threshold_figure
from coach.viz.concepts.growth_of_work import growth_of_work_figure
from coach.viz.concepts.learning_rate import learning_rate_figure
from coach.viz.concepts.overfitting import overfitting_figure
from coach.viz.concepts.rag_retrieval import rag_retrieval_figure


def test_overfitting_works_at_both_ends():
    low, low_text = overfitting_figure(1)
    high, high_text = overfitting_figure(12)
    assert low.data and high.data
    assert low_text and high_text


def test_threshold_works_at_both_ends():
    low, low_text = decision_threshold_figure(0.05)
    high, high_text = decision_threshold_figure(0.95)
    assert low.data and high.data
    assert low_text and high_text


def test_learning_rate_works_at_both_ends():
    low, low_text = learning_rate_figure(0.01)
    high, high_text = learning_rate_figure(1.10)
    assert low.data and high.data
    assert low_text and high_text


def test_rag_retrieval_works_at_both_ends():
    low, low_text = rag_retrieval_figure(1)
    high, high_text = rag_retrieval_figure(20)
    assert low.data and high.data
    assert low_text and high_text


def test_cache_latency_works_at_both_ends():
    low, low_text = cache_latency_figure(0)
    high, high_text = cache_latency_figure(0.99)
    assert low.data and high.data
    assert low_text and high_text


def test_growth_works_at_both_ends():
    low, low_text = growth_of_work_figure(10)
    high, high_text = growth_of_work_figure(1_000_000)
    assert low.data and high.data
    assert low_text and high_text


def test_lessons_are_between_80_and_120_words():
    for question in load_starter_questions():
        lesson = lesson_for_question(question)
        assert 80 <= len(lesson.split()) <= 120
