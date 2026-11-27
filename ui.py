import streamlit as st
from dataclasses import replace
from models import premium_discount, label, implied_wacc, implied_g
from charts import chart_value, chart_fcf, chart_bridge, chart_heat, fnum, fpct
from i18n import T
from specs import SPECS

CFG = {"displaylogo": False, "displayModeBar": False}

def render(key):
    spec = SPECS[key]; base = spec["cls"]()
    if "lang" not in st.session_state:
        q = st.query_params.get("lang", "it")
        st.session_state["lang"] = q if q in ("it", "en") else "it"
    h1, h2 = st.columns([5, 1.4])
    with h2:
        st.radio("lang", ["it", "en"], format_func=lambda x: {"it": "Italiano", "en": "English"}[x],
                 horizontal=True, key="lang", label_visibility="collapsed")
    lang = st.session_state["lang"]; t = T[lang]
    with h1:
        st.title(spec["title"][lang]); st.caption(spec["sub"][lang])

    for v in spec["vars"]:
        st.session_state.setdefault(f"{key}_{v.key}", v.default(base))
    def _reset():
        for v in spec["vars"]: st.session_state[f"{key}_{v.key}"] = v.default(base)

    col_in, col_out = st.columns([1, 1.8], gap="large")
    with col_in:
        st.subheader(t["moves"])
        for v in spec["vars"]:
            st.slider(getattr(v, lang), v.lo, v.hi, step=v.step, format=v.fmt, key=f"{key}_{v.key}",
                      help=getattr(v, "help_" + lang))
        st.button(t["reset"], on_click=_reset)

    kw = {}
    for v in spec["vars"]: kw.update(v.apply(st.session_state[f"{key}_{v.key}"]))
    m = replace(base, **kw)
    try:
        res = m.run()
    except ValueError:
        col_out.error(t["err"]); st.stop()
    poster = base.run()["tp"]; tp = res["tp"]; pd = premium_discount(m.price, tp)
    dec = lambda s: s.replace(".", ",") if lang == "it" else s

    with col_out:
        a, b, c = st.columns(3)
        a.metric(t["market"] + " (€)", fnum(m.price, 3 if m.price < 20 else 2, lang))
        moved = abs(tp - poster) >= 0.005
        b.metric(t["value"] + " (€)", fnum(tp, 2, lang),
                 delta=(dec(f"{tp - poster:+.2f}") + " " + t["vs_poster"]) if moved else None)
        c.metric(t["pd"], fpct(pd, 1, lang, sign=True), delta=label(pd, lang), delta_color="off", delta_arrow="off")
        iw, ig = implied_wacc(m), implied_g(m)
        if iw is not None:
            if ig is not None:
                st.caption(t["implied"].format(iw=fpct(iw, 2, lang), w=fpct(res["wacc"], 2, lang), ig=fpct(ig, 2, lang)))
            else:
                st.caption(t["implied_w"].format(iw=fpct(iw, 2, lang), w=fpct(res["wacc"], 2, lang)))
        st.plotly_chart(chart_value(m.price, poster, tp, lang), width="stretch", config=CFG)
        t1, t2, t3 = st.tabs([t["tab_sens"], t["tab_fcf"], t["tab_bridge"]])
        with t1:
            st.plotly_chart(chart_heat(m, lang), width="stretch", config=CFG); st.caption(t["sens_note"])
        with t2: st.plotly_chart(chart_fcf(res, lang), width="stretch", config=CFG)
        with t3: st.plotly_chart(chart_bridge(res, lang), width="stretch", config=CFG)
    st.caption(t["conv"]); st.caption(t["note"])
