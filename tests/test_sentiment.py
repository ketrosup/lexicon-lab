from lexicon_lab.sentiment import build_analyzer, detect_rules, score_sentence, tone_label


def test_positive_sentence_is_positive():
    assert score_sentence("I love this, it works great").tone == "positive"


def test_negated_positive_word_is_negative():
    assert score_sentence("This is not good at all.").tone == "negative"


def test_intensifier_is_reported():
    assert any(rule.startswith("intensifier") for rule in detect_rules("This is very good"))


def test_custom_lexicon_word_is_used():
    engine = build_analyzer({"zorp": 3.0})
    assert score_sentence("zorp", engine).tone == "positive"


def test_hits_list_matched_words_with_values():
    result = score_sentence("The food was terrible")
    assert [word for word, _ in result.hits] == ["terrible"]


def test_tone_thresholds():
    assert tone_label(0.05) == "positive"
    assert tone_label(-0.05) == "negative"
    assert tone_label(0.0) == "neutral"
