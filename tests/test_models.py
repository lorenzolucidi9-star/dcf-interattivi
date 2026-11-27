import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import numpy as np, pytest
from models import Ferrari, Enel, sensitivity, implied_wacc, implied_g, premium_discount, label

# ---- Ferrari: valori del poster corretto v3
def test_ferrari_base():
    f = Ferrari(); r = f.run()
    assert f.wacc() == pytest.approx(0.0663)
    assert f.ke() == pytest.approx(0.0672)
    assert r["tp"] == pytest.approx(193.70, abs=0.006)
    assert r["sumpv"] == pytest.approx(9126, abs=0.6) and r["pvtv"] == pytest.approx(26629, abs=0.6)
    assert r["ev"] == pytest.approx(35755, abs=0.6) and r["equity"] == pytest.approx(34339, abs=0.6)
    assert premium_discount(f.price, r["tp"]) == pytest.approx(0.626, abs=0.0006)
    assert r["pvtv"] / r["ev"] == pytest.approx(0.745, abs=0.0006)
    assert [round(x) for x in r["fcf"]] == [1441, 1536, 1625, 1707, 1787, 1848, 1894]
    assert [round(x) for x in r["pv"]] == [1352, 1351, 1340, 1320, 1297, 1257, 1209]

def test_ferrari_grid_matches_poster():
    f = Ferrari(); ws, gs, grid = sensitivity(f, g_steps=(-.015, -.01, 0, .005, .01))
    poster = [[188,170,155,143,132],[204,183,166,151,139],[250,218,194,174,157],[284,243,213,189,169],[331,276,237,207,184]]
    assert np.round(grid).astype(int).tolist() == poster

def test_ferrari_implied():
    f = Ferrari()
    assert implied_wacc(f) < 0.0663 and 0.04 < implied_wacc(f) < 0.06   # il mercato sconta un WACC molto più basso
    assert 0.03 < implied_g(f) < 0.07

# ---- Enel: valori del poster corretto v2
def test_enel_base():
    e = Enel(); r = e.run()
    assert e.wacc() == pytest.approx(0.057118, abs=2e-6)
    assert r["tp"] == pytest.approx(10.48, abs=0.006)
    assert r["ev"] == pytest.approx(184781, abs=12)
    assert r["pvtv"] / r["ev"] == pytest.approx(0.978, abs=0.0006)
    assert premium_discount(e.price, r["tp"]) == pytest.approx(-0.082, abs=0.0006)
    assert e.ronic_used() == pytest.approx(0.0944, abs=0.0001)
    assert implied_wacc(e) == pytest.approx(0.0588, abs=0.0001)
    assert implied_g(e) == pytest.approx(0.0108, abs=0.0001)

def test_enel_grid_close_to_poster():
    e = Enel(); ws, gs, grid = sensitivity(e, g_steps=(-.01, -.005, 0, .005, .01))
    poster = [[13.67,10.88,8.64,6.80,5.26],[15.34,12.05,9.47,7.39,5.69],[17.51,13.52,10.48,8.10,6.19],
              [20.47,15.43,11.76,8.97,6.78],[24.74,18.03,13.42,10.06,7.51]]
    assert np.abs(grid - np.array(poster)).max() < 0.03      # il poster usa il WACC arrotondato a 5,71%
    assert grid[2][2] == pytest.approx(10.48, abs=0.006)

# ---- comportamento generale
@pytest.mark.parametrize("M", [Ferrari, Enel])
def test_monotonic_and_guard(M):
    m = M(); base = m.run()["tp"]
    assert m.run(m.wacc() + 0.01)["tp"] < base < m.run(m.wacc() - 0.005)["tp"]
    assert m.run(g=m.g + 0.005)["tp"] > base
    with pytest.raises(ValueError): m.run(w=0.01, g=0.02)

def test_conventions():
    assert label(0.1) == "premio" and label(-0.1) == "sconto" and label(-0.1, "en") == "discount"
