from app.modules.advisor.guardrails import NumberGuard, extract_numbers, fallback_answer
from app.modules.advisor.language import detect_language


def test_extract_numbers_handles_commas_arabic_digits_and_list_markers():
    assert extract_numbers("Pay 12,500.50 EGP") == [12500.5]
    assert extract_numbers("ادفع ١٢٠٠ جنيه") == [1200.0]
    assert extract_numbers("1. First step\n2) Second step costs 300") == [300.0]
    assert extract_numbers("due 2027-03-15") == [2027.0, 3.0, 15.0]


def test_guard_accepts_numbers_found_in_evidence():
    result = NumberGuard().check("Your free cash flow is 7,000 EGP.", ['{"free_cash_flow": 7000}'])
    assert result.ok


def test_guard_accepts_ratios_shown_as_rounded_percentages():
    evidence = ['{"dti": 0.1333}']
    guard = NumberGuard()
    assert guard.check("Your DTI is 13.33%.", evidence).ok
    assert guard.check("Your DTI is about 13%.", evidence).ok


def test_a_whole_number_does_not_license_its_hundred_fold():
    # months_left = 8 must not make "800" look sourced (only fractional ratios scale by 100).
    result = NumberGuard().check("You will save 800 EGP.", ['{"months_left": 8}'])
    assert result.unsupported == [800.0]


def test_guard_flags_invented_numbers():
    result = NumberGuard().check("You will save 4,321 EGP.", ['{"savings": 100.0}'])
    assert not result.ok and result.unsupported == [4321.0]


def test_guard_accepts_numbers_the_user_gave():
    evidence = ["I earn 20000 a month", '{"savings": 100.0}']
    assert NumberGuard().check("On your 20000 income, savings are 100.", evidence).ok


def test_fallback_lists_verified_facts_in_the_user_language():
    text = fallback_answer("en", [{"summary": {"free_cash_flow": 7000, "note": None}}])
    assert "summary.free_cash_flow: 7000" in text
    assert "note" not in text
    assert fallback_answer("ar", []).startswith("مقدرتش")


def test_language_detection():
    assert detect_language("عندي قسط موبايل") == "ar"
    assert detect_language("I have a phone installment") == "en"


def test_language_detection_falls_back_to_the_default_when_unclear():
    assert detect_language("12345 !?", default="ar") == "ar"
    assert detect_language("", default="en") == "en"
    assert detect_language("ab جج", default="ar") == "ar"


def test_headings_bold_numbering_and_labels_are_not_figures():
    text = "### 3. Timeline\n**2. Pay Debt #3 first**\nStep 4: relax\nخطوة ٥ بعدها\nTotal 300"
    assert extract_numbers(text) == [300.0]


def test_clean_title_strips_quotes_markdown_and_extra_lines():
    from app.modules.advisor.titles import clean_title
    assert clean_title('  **"Paying off my card."**\nmore') == "Paying off my card"
    assert clean_title("") == ""
    assert len(clean_title("x" * 200)) == 50
