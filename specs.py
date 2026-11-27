"""Per ogni poster: modello, titolo e le 5 variabili che il visitatore può muovere."""
from dataclasses import dataclass
from typing import Callable
from models import Ferrari, Enel

@dataclass(frozen=True)
class Var:
    key: str
    it: str; en: str
    help_it: str; help_en: str
    lo: float; hi: float; step: float
    default: Callable          # modello base -> valore iniziale (in unità dello slider)
    fmt: str
    apply: Callable            # valore slider -> kwargs del modello

SPECS = {
 "ferrari": dict(
    cls=Ferrari, cur="€",
    title={"it": "Ferrari N.V. — DCF interattivo", "en": "Ferrari N.V. — Interactive DCF"},
    sub={"it": "Prezzo di mercato € 315 · poster: valore € 193,70 (mercato a premio)",
         "en": "Market price € 315 · poster: value € 193.70 (market at a premium)"},
    vars=[
     Var("wacc","WACC (%)","WACC (%)","Tasso di sconto dei flussi. Più è basso, più il valore sale.","Discount rate on cash flows. Lower means a higher value.",
         5.0,8.0,0.05,lambda m:m.wacc()*100,"%.2f",lambda v:dict(wacc_override=v/100)),
     Var("g","Crescita terminale g (%)","Terminal growth g (%)","Crescita perpetua dei flussi dopo il 2032.","Perpetual growth of cash flows after 2032.",
         0.5,3.5,0.1,lambda m:m.g*100,"%.1f",lambda v:dict(g=v/100)),
     Var("growth","Crescita ricavi: scostamento (pp/anno)","Revenue growth: shift (pp/yr)","Punti da sommare alla crescita dei ricavi di ogni anno 2026-2032.","Points added to each year's revenue growth, 2026-2032.",
         -2.0,2.0,0.25,lambda m:0.0,"%.2f",lambda v:dict(growth_shift=v/100)),
     Var("margin","Margine EBIT: scostamento (pp)","EBIT margin: shift (pp)","Punti da sommare al margine EBIT di ogni anno (poster: 30,1% → 31,1%).","Points added to each year's EBIT margin (poster: 30.1% → 31.1%).",
         -3.0,3.0,0.25,lambda m:0.0,"%.2f",lambda v:dict(margin_shift=v/100)),
     Var("capex","Capex (% dei ricavi)","Capex (% of revenue)","Investimenti in rapporto ai ricavi (poster: 11,3%).","Investment relative to revenue (poster: 11.3%).",
         8.0,15.0,0.1,lambda m:m.capex_pct*100,"%.1f",lambda v:dict(capex_pct=v/100)),
    ]),
 "enel": dict(
    cls=Enel, cur="€",
    title={"it": "Enel S.p.A. — DCF interattivo", "en": "Enel S.p.A. — Interactive DCF"},
    sub={"it": "Prezzo di mercato € 9,625 · poster: valore € 10,48 (mercato a sconto)",
         "en": "Market price € 9.625 · poster: value € 10.48 (market at a discount)"},
    vars=[
     Var("wacc","WACC (%)","WACC (%)","Tasso di sconto dei flussi. Quasi tutto il valore è nel Terminal Value, quindi è la variabile più sensibile.","Discount rate. Almost all value sits in the Terminal Value, so this is the most sensitive variable.",
         4.5,7.5,0.05,lambda m:m.wacc()*100,"%.2f",lambda v:dict(wacc_override=v/100)),
     Var("g","Crescita terminale g (%)","Terminal growth g (%)","Crescita perpetua dei flussi dopo il 2030.","Perpetual growth of cash flows after 2030.",
         0.0,3.0,0.1,lambda m:m.g*100,"%.1f",lambda v:dict(g=v/100)),
     Var("ebitda","Crescita EBITDA 2027-28 (%/anno)","EBITDA growth 2027-28 (%/yr)","Crescita annua dell'EBITDA nei due anni successivi al 2026 (poster: ~5,5%).","Annual EBITDA growth in the two years after 2026 (poster: ~5.5%).",
         2.0,9.0,0.1,lambda m:m.g_2728*100,"%.2f",lambda v:dict(g_2728=v/100)),
     Var("capex","Capex rispetto al piano (%)","Capex vs plan (%)","100% = investimenti del piano industriale (€ 17,7 mld l'anno nel 2026-28).","100% = capex of the industrial plan (€17.7bn a year in 2026-28).",
         80.0,110.0,1.0,lambda m:100.0,"%.0f",lambda v:dict(capex_scale=v/100)),
     Var("ronic","RONIC (%)","RONIC (%)","Rendimento sugli investimenti futuri nel Terminal Value: determina quanta parte del flusso va reinvestita.","Return on new investment in the Terminal Value: sets how much of the cash flow is reinvested.",
         6.0,14.0,0.1,lambda m:m.ronic_calc()*100,"%.2f",lambda v:dict(ronic=v/100)),
    ]),
}
