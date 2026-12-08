import sys, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
from streamlit.testing.v1 import AppTest

def run(): return AppTest.from_file(str(ROOT / "app.py"), default_timeout=90).run()

def test_defaults_match_poster():
    at = run(); assert not at.exception
    v = [m.value for m in at.metric]
    assert v[0] == "9,625" and v[1] == "10,48" and v[2] == "-8,2%" and at.metric[2].delta == "sconto"
    assert len(at.slider) == 5

def test_move_wacc_changes_value():
    at = run(); at.slider(key="enel_wacc").set_value(5.0).run()
    assert not at.exception
    assert float(at.metric[1].value.replace(",", ".")) > 12      # WACC più basso -> valore più alto
    assert at.metric[2].delta == "sconto"

def test_high_price_vs_low_value_is_premium():
    at = run(); at.slider(key="enel_wacc").set_value(7.5).run()
    assert float(at.metric[1].value.replace(",", ".")) < 9.625
    assert at.metric[2].value.startswith("+") and at.metric[2].delta == "premio"

def test_switch_to_ferrari():
    at = run(); at.radio(key="company").set_value("ferrari").run()
    assert not at.exception
    v = [m.value for m in at.metric]
    assert v[0] == "315,00" and v[1] == "193,70" and at.metric[2].delta == "premio"
    assert len(at.slider) == 5

def test_english_and_reset():
    at = run(); at.radio(key="lang").set_value("en").run()
    assert not at.exception and at.metric[1].value == "10.48"
    at.slider(key="enel_g").set_value(2.5).run(); assert at.metric[1].value != "10.48"
    at.button[0].click().run(); assert at.metric[1].value == "10.48"
