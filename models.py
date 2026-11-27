"""Motori DCF dei due poster (Ferrari, Enel). Importi in € mln, prezzi in €.
Ogni modello espone la stessa interfaccia: run(wacc, g) -> dict con serie, ponte e prezzo per azione."""
from dataclasses import dataclass, replace
from typing import ClassVar, Optional
import numpy as np
from scipy.optimize import brentq


def _solve_growth(e0, cum, n=3):
    """Crescita costante che porta l'EBITDA cumulato 2026-2028 al valore indicato nel poster."""
    return brentq(lambda x: sum(e0 * (1 + x) ** k for k in range(n)) - cum, 0.0, 0.5)


# ----------------------------------------------------------------------------------------------
@dataclass(frozen=True)
class Ferrari:
    price: float = 315.0
    shares: float = 177.279
    net_debt: float = 1416.0
    rf: float = 0.0372
    erp: float = 0.05
    beta: float = 0.60
    kd: float = 0.037
    tax: float = 0.211
    g: float = 0.02
    rev0: float = 7146.0
    growth_shift: float = 0.0     # punti % da sommare alla crescita di ogni anno
    margin_shift: float = 0.0     # punti % da sommare al margine EBIT di ogni anno
    da_pct: float = 0.0926
    capex_pct: float = 0.113
    nwc_pct: float = 0.025
    wacc_override: Optional[float] = None

    YEARS: ClassVar[tuple] = tuple(range(2026, 2033))
    GROWTH: ClassVar[np.ndarray] = np.array([.05, .053, .049, .042, .039, .03, .025])
    MARGIN: ClassVar[np.ndarray] = np.array([.301, .304, .306, .308, .310, .311, .311])
    ROUND_WACC: ClassVar[int] = 4   # il poster usa il WACC arrotondato a 2 decimali in %

    def ke(self): return self.rf + self.beta * self.erp
    def weights(self):
        mc = self.shares * self.price
        e = mc / (mc + self.net_debt)
        return e, 1 - e
    def wacc_calc(self):
        e, d = self.weights()
        return round(self.ke() * e + self.kd * (1 - self.tax) * d, self.ROUND_WACC)
    def wacc(self): return self.wacc_override if self.wacc_override is not None else self.wacc_calc()

    def run(self, w=None, g=None):
        w = self.wacc() if w is None else w
        g = self.g if g is None else g
        if w <= g: raise ValueError("WACC <= g")
        rev = self.rev0 * np.cumprod(1 + self.GROWTH + self.growth_shift)
        ebit = rev * (self.MARGIN + self.margin_shift)
        nopat = ebit * (1 - self.tax)
        da, capex, nwc = rev * self.da_pct, rev * self.capex_pct, rev * self.nwc_pct
        fcf = nopat + da - capex - nwc
        t = np.arange(1, len(fcf) + 1); df = 1 / (1 + w) ** t; pv = fcf * df
        tv = fcf[-1] * (1 + g) / (w - g); pvtv = tv * df[-1]
        ev = pv.sum() + pvtv; eq = ev - self.net_debt
        bridge = [("pv_fcf", pv.sum()), ("pv_tv", pvtv), ("ev", ev), ("net_debt", -self.net_debt), ("equity", eq)]
        return dict(years=self.YEARS, rev=rev, ebit=ebit, ebitda=ebit + da, nopat=nopat, da=da, capex=capex, nwc=nwc,
                    fcf=fcf, df=df, pv=pv, sumpv=pv.sum(), tv=tv, pvtv=pvtv, ev=ev, equity=eq, bridge=bridge,
                    tp=eq / self.shares, wacc=w, g=g, ke=self.ke())


# ----------------------------------------------------------------------------------------------
@dataclass(frozen=True)
class Enel:
    price: float = 9.625
    shares: float = 9937.5
    rf: float = 0.0372
    erp: float = 0.0423
    crp: float = 0.0016           # extra premio per rischio paese (America Latina)
    beta: float = 0.90
    kd: float = 0.043
    tax: float = 0.3375
    tax_wacc: float = 0.338       # aliquota mostrata nel poster, usata per il costo del debito dopo imposte
    g: float = 0.015
    ebitda26: float = 23350.0
    g_2728: float = _solve_growth(23350.0, 74000.0)
    g_2029: float = 0.05
    g_2030: float = 0.04
    credit_pct: float = (1323 / 22801 + 1106 / 22874) / 2     # perdite su crediti / EBITDA (media 2024-25)
    capex_scale: float = 1.0
    wc: float = 1100.0
    ronic: Optional[float] = None   # None = ROIC 2025 calcolato dai dati ufficiali
    net_debt: float = 57182.0
    hybrids: float = 8219.0
    minorities: float = 14737.0
    pensions: float = 1127.0
    associates: float = 1317.0
    interim_div: float = 2310.0
    buyback: float = 1000.0
    roll_days: float = 128.0
    wacc_override: Optional[float] = None

    YEARS: ClassVar[tuple] = tuple(range(2026, 2031))
    DA0: ClassVar[float] = 6954.0
    DA_G: ClassVar[tuple] = (.06, .06, .06, .05, .05)
    CAPEX: ClassVar[np.ndarray] = np.array([17667., 17667., 17667., 16000., 15000.])

    def ke(self): return self.rf + self.beta * (self.erp + self.crp)
    def weights(self):
        mc = self.shares * self.price
        tot = mc + self.net_debt + self.hybrids
        return mc / tot, 1 - mc / tot
    def wacc_calc(self):
        e, d = self.weights()
        return self.ke() * e + self.kd * (1 - self.tax_wacc) * d
    def wacc(self): return self.wacc_override if self.wacc_override is not None else self.wacc_calc()
    def ronic_calc(self):
        return (22874 - 6954 - 1106) * (1 - self.tax) / (57182 + 46805)
    def ronic_used(self): return self.ronic if self.ronic is not None else self.ronic_calc()

    def run(self, w=None, g=None):
        w = self.wacc() if w is None else w
        g = self.g if g is None else g
        if w <= g: raise ValueError("WACC <= g")
        eb = [self.ebitda26]
        for gr in (self.g_2728, self.g_2728, self.g_2029, self.g_2030): eb.append(eb[-1] * (1 + gr))
        eb = np.array(eb)
        da = [self.DA0]
        for gr in self.DA_G: da.append(da[-1] * (1 + gr))
        da = np.array(da[1:])
        cl = self.credit_pct * eb
        ebit = eb - da - cl; nopat = ebit * (1 - self.tax)
        capex = self.CAPEX * self.capex_scale
        fcf = nopat + da - capex - self.wc
        t = np.arange(1, 6); df = 1 / (1 + w) ** t; pv = fcf * df
        ronic = self.ronic_used()
        f31 = nopat[-1] * (1 + g) * (1 - g / ronic)
        tv = f31 / (w - g); pvtv = tv * df[-1]
        ev = pv.sum() + pvtv
        pre = ev - self.net_debt - self.hybrids - self.minorities - self.pensions + self.associates
        after = pre - self.interim_div - self.buyback
        roll = (1 + self.ke()) ** (self.roll_days / 365)
        eq = after * roll
        bridge = [("pv_fcf", pv.sum()), ("pv_tv", pvtv), ("ev", ev), ("net_debt", -self.net_debt),
                  ("hybrids", -self.hybrids), ("minorities", -self.minorities), ("pensions", -self.pensions),
                  ("associates", self.associates), ("interim_div", -self.interim_div), ("buyback", -self.buyback),
                  ("roll", eq - after), ("equity", eq)]
        return dict(years=self.YEARS, ebitda=eb, da=da, credit=cl, ebit=ebit, nopat=nopat, capex=capex,
                    fcf=fcf, df=df, pv=pv, sumpv=pv.sum(), tv=tv, pvtv=pvtv, ev=ev, equity=eq, bridge=bridge,
                    tp=eq / self.shares, wacc=w, g=g, ke=self.ke(), ronic=ronic)


# ----------------------------------------------------------------------------------------------
def price_at(m, w, g): return m.run(w, g)["tp"]

def premium_discount(price, value): return price / value - 1        # + premio, - sconto

def label(pct, lang="it"):
    if abs(pct) < 0.0005: return "in linea" if lang == "it" else "in line"
    return ("premio" if lang == "it" else "premium") if pct > 0 else ("sconto" if lang == "it" else "discount")

def sensitivity(m, w_steps=(-.01, -.005, 0, .005, .01), g_steps=None):
    base = m.run(); w0, g0 = base["wacc"], base["g"]
    g_steps = g_steps or (-.01, -.005, 0, .005, .01)
    ws = [w0 + s for s in w_steps]; gs = [g0 + s for s in g_steps]
    grid = [[(price_at(m, w, g) if w > g else np.nan) for w in ws] for g in gs]
    return ws, gs, np.array(grid)

def implied_wacc(m):
    g = m.g
    f = lambda w: price_at(m, w, g) - m.price
    try: return brentq(f, g + 0.002, 0.25)
    except ValueError: return None

def implied_g(m):
    w = m.wacc()
    f = lambda g: price_at(m, w, g) - m.price
    try: return brentq(f, -0.03, w - 0.002)
    except ValueError: return None
