# July–December 2022 commentary inputs

These files hold the dated qualitative facts behind the commentary fields of the July–December 2022 reports
(MPC and macro commentary, fiscal and funding notes, the event calendar, the supply plan, the central-bank table and
the core-market note). `tools/narrative.py` composes each report's fields only from entries published by that
report's information cutoff (23:59 Warsaw on the evening before the report date), so a later fact cannot reach an
earlier report.

Check a file with `python data/snapshots/_inputs/2022-H2/tools/narrative.py validate <file>`.

## Month files: `2022-MM.json`

A month file holds the Polish items first published in that calendar month. The July file also holds June items
needed as starting context, marked `"context": true`.

```json
{
  "month": "2022-07",
  "items": [
    {
      "id": "2022-07-07-mpc-decision",
      "published": "2022-07-07T15:32:00+02:00",
      "topic": "mpc_decision",
      "text": "The MPC raised the reference rate by 50bp to 6.50% (lombard 7.00%, deposit 6.00%); the consensus expected 50-75bp.",
      "source": "https://...",
      "source_name": "PAP Biznes (Strefa Inwestorów)",
      "data": {"nbp_reference": 6.5}
    }
  ],
  "calendar": [
    {"date": "2022-07-14", "type": "Auction", "title": "MoF switch auction", "note": "Buying back OK0722, WS0922 ...",
     "announced": "2022-06-30", "source_date": "MoF July plan (30 Jun)", "source": "https://..."}
  ]
}
```

Item fields:
- `id`: unique, starting with the publication date.
- `published`: first public release of the information, Warsaw time with its UTC offset (+02:00 summer, +01:00
  from 30 Oct 2022). When only a date is known, use 23:59 of that day and set `"time_unknown": true`.
- `topic`: one of the topics below.
- `text`: one or two plain English sentences, at most 400 characters, stating only what was known at `published`.
  Numbers carry units. No hindsight ("the last hike", "turned out", "later"). A date after `published` is allowed
  only for an event already scheduled then; the item must then carry `forward_reference` saying why it was known.
- `speaker`: required for `mpc_comment` and `bank_view` (for example `Glapiński`, `Kotecki`, `PKO BP`). The text
  then holds only the statement; the report prints `Speaker (D Mon): text`.
- `source`: URL of the dated source; `source_name`: publisher.
- `data`: structured values where the topic needs them.

Topics:

| topic | content | `data` |
| --- | --- | --- |
| `mpc_decision` | MPC rate decisions and statement content | `nbp_reference` (required) |
| `mpc_comment` | Governor press conferences, MPC member and NBP official comments, MPC minutes | |
| `cpi` | GUS CPI flash or final | `cpi`, `period` (e.g. `Jul flash`) |
| `core_inflation` | NBP core inflation | `core`, `period` |
| `gdp` | GDP flash or detailed release | `gdp_yoy`, `period` |
| `macro_data` | wages, employment, industrial output, PPI, retail sales, construction, PMI, current account | |
| `projection` | NBP projections, government macro assumptions, official forecasts | |
| `fiscal` | budget acts and drafts, deficits, borrowing needs, spending programmes, EU funds | |
| `funding` | MoF financing progress, budget accounts, debt statistics, non-resident holdings, retail bonds, BGK/PFR | |
| `supply` | MoF monthly or quarterly issuance plans, auction offers, auction and switch results, buybacks | |
| `rating` | rating actions, affirmations, scheduled review dates | |
| `bank_view` | dated named bank or economist views and forecasts | |
| `market` | recap of the Polish bond session of `data.session`, published on that session day or by the next morning | `session` |
| `other` | other dated facts relevant to Polish bonds (energy measures, geopolitics) | |

Calendar fields: `date` (event day), `type` (`MPC`, `CB`, `Data`, `Auction`, `Supply`, `Rating`, `Index`, `Cash flow`,
`Retail`, `Fiscal`, `Holiday`, `Other`), `title`, `note`, `announced` (date the event became public, on or before
`date`), `source_date` (short label shown in the report), `source`. A cancelled or moved event keeps its entry and gets
`withdrawn` (date of the announcement); the new date is a new entry.

## Core-market file: `core.json`

```json
{
  "states": [{"country": "Euro area", "published": "2022-07-21T14:15:00+02:00", "bank": "ECB depo", "rate": 0.0,
              "rate_disp": "0.00", "last": "21 Jul 2022: hiked 50bp to 0.00%; TPI approved", "next": "8 Sep 2022",
              "stance": "Hiking; meeting by meeting", "tone": "avoid", "pricing": "", "source": "https://..."}],
  "cpi": [{"country": "Euro area", "published": "2022-08-01T11:00:00+02:00", "v": 8.9, "m": "Jul flash (core 4.0)",
           "source": "https://..."}],
  "items": [{"id": "...", "published": "...", "topic": "core_market", "text": "...", "source": "https://..."}],
  "calendar": []
}
```

Countries: Poland, Euro area, United States, United Kingdom, Czechia, Hungary, Romania. A state is the full table row
as known from `published` until the next state of that country. `tone` is `avoid` (hiking), `wait` (on hold) or `go`
(easing). `rate` is numeric (Fed: midpoint of the range). The file starts with each country's state as of 30 Jun 2022.
