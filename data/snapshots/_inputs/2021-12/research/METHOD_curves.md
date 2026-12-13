# curves1 METHOD (Dec 2021) - early note for curves2 (work in progress)
- Erste archive: dl/erste_archiwum.html (fetched 8 Dec 2026, 5.2 MB, 200). Groups 10/11/12-2021 present.
  Dec ids (pub date dd-mm): 01 163752, 02 163755, 03 163757, 06 163762, 07 163769, 08 163773, 09 163784, 10 163787,
  13 163790, 14 163794, 15 163799, 16 163800, 17 163813, 20 163818, 21 163823, 22 163826, 23 163829 ("Wesołych Świąt!").
  Nov: 29 163745, 30 163748. No 24/27/28/29/30/31 Dec items listed in 12-2021 (17 items total) -> check 01-2022 group / probes for 27-30 Dec.
  Upload stamps: archive href /regulation_file_server/timeYYYYMMDDhhmmss/download?id=... (CET).
- 2021 daily = Santander Bank Polska "Codziennik", 2-page layout identical to 2026: page-2 tables headed C (dd.mm.yyyy):
  FX "Poprzednia sesja" min/max/otwarcie/zamkn./fixing; bonds DS1023(2L)/DS0726(5L)/DS0432(10L); IRS PL/US/EZ 1,2,3,4,5,8,10L;
  WIBOR O/N,T/N,SW,2W,1M,3M,6M,1Y; FRA 1x4,3x6,6x9,9x12,3x9,6x12; CDS 5Y USD + spread 10L to Bund. Footnote bid
  ("stawek kupna ... na koniec dnia"), source "Refinitiv, Datastream". pdftotext -layout works.
- Fetch: scripts/fetch_erste.sh (curl -L, browser UA, retry).
- strefainwestorow.pl 2021 (found 8 Dec 2026): PAP/Bloomberg table EXISTS in 2021 under slug WITHOUT "-tabela":
  https://strefainwestorow.pl/wiadomosci/YYYYMMDD/rentownosci-obligacji-wybranych-panstw (every weekday incl. 24 Dec, 27-29 Dec listed).
  PAP "DZIEŃ NA FX/FI" pieces: 2 per day on strefainwestorow (/wiadomosci/YYYYMMDD/dzien-na-fxfi-...), 2021 PAP benchmarks in quote
  table: DS1023 (2Y, 3 decimals), PS1026 (5Y), DS0432 (10Y). forsal.pl reprints the afternoon one (e.g. 8307860 = 6 Dec 17:34).
  Listing: https://strefainwestorow.pl/wiadomosci?page=N : p2815-2835 = 29 Dec..15 Dec 2021, p2836-2865 = 14 Dec..26 Nov.
  My dl/si/list/all_links.txt holds all 2021-11-19..12-29 links (copy it). Fetch sequentially: parallel curl -> proxy resets.
- DONE (curves1): see notes_curves1.md + scripts/ (build.py, schema_check.py reusable: change RC list). Findings: PAP table rows all unstamped;
  JP/US live (d1 = 1D col); TR 2Y row copies happen (papcopy.py). FX/FI benchmarks DS1023/PS1026/DS0432; pap_close.bonds keyed by these.
  Erste EUR/PLN close often 60-220 pips from the last PAP quote in Dec 2021 (flagged >= 60 pips). Late archive uploads > 24 min flagged.
