# curves1 METHOD (May 2022) - early note for curves2 (work in progress; final details in notes_curves1.md)
Folder: SP/agent_may_curves1/ (dl/, scripts/). Reusable scripts: scripts/get.sh (sequential curl, browser UA, retries), erste.py (parse daily
text -> erste_raw.json), chain.py (level diff vs change columns between consecutive dailies), fxparse.py (PAP FX/FI pieces -> fx_raw.json),
listdates.py, totext.py. Run Python with `python3 -I`.

## Santander Bank Polska daily (Codziennik), archived at erste.pl
- dl/erste_archiwum.html (fetched 10 Dec 2026, 200, 5.2 MB). erste_items.txt lists groups 03..06-2022: group, id, pub date, href, title.
  Parse with regex `data-item-group-id="(..-2022)" data-item-id="(\d+)"><a ... href=...><span>(dd-mm-2022)</span> ... file-name">title`
  (the title FOLLOWS the date inside the item; do not take the text before the href, that is the previous item).
- May ids (pub date): 04 164204, 05 164206, 06 164208, 09 164213, 10 164218, 11 164221, 12 164223, 13 164230, 16 164233,
  17 164240, 18 164241, 19 164242, 20 164244, 23 164249, 24 164259, 25 164268, 26 164269, 27 164270, 30 164273, 31 164276; Jun 01 164278.
  Apr: 28 164192, 29 164198. **No daily on 2 May 2022** (ids 164199-164203 probed: 164199 = Tygodnik 29 Apr 15:11 (no close tables),
  164200-164203 = brokerage PDFs) -> R 2 May has no Santander table (Dec 2021 R 27-30 Dec "no daily" precedent: all null, fixing = NBP).
- Download https://www.erste.pl/regulation_file_server/download?id=<id>&lang=pl_PL ; archive href stamp time<YYYYMMDDhhmmss> = HTTP
  Last-Modified + 2 h (CEST) = upload time Warsaw. pdfinfo -isodates gives CreationDate with +02 offset. pdftotext -layout works.
- 2022 layout = 2021 layout (3 pages): FX "Poprzednia sesja na rynku FX <hdr>" (EURPLN/USDPLN/EURUSD min/max/otwarcie/zamkn./fixing),
  "Rynek stopy procentowej <hdr>": bonds **DS1023 (2L) / DS0726 (5L) / DS0432 (10L)** (unchanged from 2021), IRS PL/US/EZ 1,2,3,4,5,8,10L,
  WIBOR O/N,T/N,SW,2W,1M,3M,6M,1Y (no 9M), FRA 1x4,3x6,6x9,9x12,3x9,6x12, CDS 5Y USD + spread 10L. Footnote bid; "Refinitiv, Datastream".
- Header is normally C, BUT: R 4 May daily is headed **03/05/2022** (Polish holiday; bonds change 0; its change cols are vs an unseen
  02.05 record: chain vs 28/04 fails, chain to 04/05 OK). R 13 May daily is headed **11/05/2022** (misprint for 12.05: rate tables are fresh
  (chain OK, bonds -29/-23/-23), FX fixing = NBP 12 May, but EURPLN min/max/open/close are an exact copy of the 11/05 block = stale).
- Stale 10L spread to Bund: R 9 May daily (554, -9 = copy of 5/05 cell; R 10 May change col implies 6.05 = 570) and R 16 May daily
  (585, -10 = copy of the 12.05 cell; R 17 May change col implies 13.05 = 589). CDS 5Y Poland 95 unchanged in the 06/05..11/05 tables.
  -> run chain.py on your range (include the last part-1 daily 164233 as chain base).
- Upload stamps (CEST): 29 Apr 08:40, 4 May 09:03, 5 May 09:13, 6 May 09:05, 9 May 09:21, 10 May 09:26, 11 May 09:42, 12 May 09:24,
  13 May 09:30, 16 May 09:56, 17 May 09:35. Late flag rule (Dec 2021): > 24 min after 09:00 flagged; 1-24 min recorded in irs_src.upload only.
- NBP table A (api.nbp.pl, dl/nbp/{eur,usd,chf}.json, 25 Apr-31 May): every Erste fixing checked against it.

## strefainwestorow.pl
- PAP/Bloomberg table 2022 slug = 2021 slug (no "-tabela"): https://strefainwestorow.pl/wiadomosci/YYYYMMDD/rentownosci-obligacji-wybranych-panstw
  (200; "-tabela" = 404). Time in `<time class="pr-1" datetime="06:43">` (Warsaw). Rows PL, HU(3Y), CZ, TR, IE, IT, PT, ES, DE, FR, UK, JP, US;
  cols current/1D/5D/1M/3M/12M; no stamp column. An edition exists for 3 May 2022 (Polish holiday) too.
- Listing https://strefainwestorow.pl/wiadomosci?page=N (as of 10 Dec 2026): p2574 = 20 May, p2588 = 13/16 May, p2610 = 2 May,
  p2625 = 25/26 Apr; ~1.9 pages per weekday. dl/si/list/all_links.txt = all 2022-04-25..05-20 links (curves2: fetch ~p2530-2575 for 20 May-1 Jun).
  Fetch sequentially (parallel -> proxy resets; even sequential gives occasional resets -> get.sh retries).
- PAP "DZIEŃ NA FX/FI": 2 pieces per day (/wiadomosci/YYYYMMDD/dzien-na-fxfi-...), sometimes 3-4 (5 May: 18:17, 18:29, 19:22 re-titled
  updates with the same 17.55 table). Quote table (<tr>/<td>, cells: header rows day names + HH.MM, then EUR/PLN, USD/PLN, CHF/PLN, EUR/USD,
  then the three bonds; current, earlier today, previous session).
- **2022 PAP FX/FI benchmarks (every piece 26 Apr - 23 May): 2Y PS0424 (3 decimals, sometimes 2), 5Y PS0527, 10Y DS0432.** No "zmiana
  benchmarku" text in any piece. (Santander's table keeps DS1023/DS0726/DS0432 - different 2Y/5Y bonds.)
- Late/early afternoon quotes: 5 May 17.55 (MPC day), 6 May 17.30, 9 May 15.36, 12 May 15.22, 13 May 15.45.

## DONE (curves1, final) - see notes_curves1.md; reusable: scripts/build.py (edit RC/PREV_ID/US_MODE for your R), schema_check.py, xcheck2.py, papcopy.py
- FX/FI quote tables: afternoon piece cols = [now, this morning, previous session]; MORNING piece cols = [now, previous-session LAST quote, previous-session
  morning] -> confirm the last quote of C with the next morning piece's 2nd column (index 1), not the 3rd.
- PAP table US row is NOT always live in 2022: check each edition's 1D col against the US Treasury par curve (dl/ust/ust2022.csv) and the previous edition;
  part 1 found close-mapping editions (29 Apr, 5 May), a 3-May-close edition (4 May) and a stale 1D (6 May). TR arrays freeze for days (papcopy.log).
- Bloomberg 5D col counts 3 May (PL holiday) as a weekday. R 4 May edition: PL 1D 5Y/10Y not refreshed (see notes).
- HU after_C d1 keys are y3/y5/y10 (2026 precedent). Flag thresholds used: late upload int(min) > 24; Erste EUR/PLN vs last PAP quote >= 60 pips;
  PAP close note when quotes before 16:00 AND |BBG PL close - PAP| >= 5bp. Stale (copied) Santander cells -> null + flag with alternative.
- Schema check vs Dec 2021 + 2026-06/2026-11 curves_pap: 0 errors (notice: bonds keys PS0424/PS0527/DS0432).
