# Enel — DCF interattivo

Calcolatore per il poster Enel: il visitatore muove **5 variabili** e vede come cambia il valore per azione
rispetto al prezzo di mercato (€ 9,625). Con i valori iniziali coincide con il poster: **€ 10,48, mercato a sconto dell'8,2%**.

Le 5 variabili: WACC · crescita terminale g · crescita EBITDA 2027-28 · capex rispetto al piano · RONIC.
Tutte le altre ipotesi restano quelle del poster (si cambiano in `models.py`, classe `Enel`).
La pagina è in italiano e inglese: `?lang=it` oppure `?lang=en` nell'indirizzo.

## Contenuto
| File | Cosa fa |
|---|---|
| `app.py` | punto di avvio dell'app |
| `ui.py` | la pagina: cursori, indicatori, grafici |
| `models.py` | i calcoli del DCF (Enel; c'è già anche Ferrari, non ancora attivo) |
| `charts.py` | i grafici Plotly (valore vs prezzo, matrice WACC×g, flussi, ponte EV→equity) |
| `specs.py` | quali variabili compaiono, con minimi, massimi e testi |
| `i18n.py` | tutti i testi IT/EN |
| `tests/` | 12 test automatici: verificano i numeri del poster e il comportamento dell'app |

## 1. Provarlo sul tuo computer
```
cd dcf_interactive
python -m venv venv
venv\Scripts\activate          (Windows)   |   source venv/bin/activate   (Mac)
pip install -r requirements.txt
streamlit run app.py
```
Per i test: `pip install pytest` e poi `python -m pytest` (devono risultare 12 passati).

## 2. Pubblicarlo gratis
1. Crea un repository pubblico su github.com (es. `dcf-interattivi`) e carica tutti i file di questa cartella (compresa `.streamlit/`).
2. Vai su share.streamlit.io, accedi con GitHub → **Create app** → scegli il repository, branch `main`, file `app.py` → **Deploy**.
3. Ottieni un indirizzo tipo `https://nome-app.streamlit.app`. Se l'app resta inattiva va in pausa e al primo accesso si risveglia con un clic.

## 3. Inserirlo nel sito Google Sites
Nella pagina del poster: **Inserisci → Incorpora → Per URL** e incolla:
- pagina italiana: `https://nome-app.streamlit.app/?embed=true&lang=it`
- pagina inglese: `https://nome-app.streamlit.app/?embed=true&lang=en`

Ridimensiona il riquadro in altezza (circa 1100 px) per vedere cursori e grafici senza scorrere.

## Convenzione
Premio = prezzo di mercato sopra il valore calcolato; sconto = sotto. Percentuale = prezzo / valore − 1.

*Strumento didattico, non è una raccomandazione di investimento.*
