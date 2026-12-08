# Working notes: June 2021 curves (22 R: entry 2021-05-31 + 21 June reports; C 28 May - 29 Jun 2021)
Output: curves.json in this folder, keyed by R. Key order: C, irs, fra, cds5y, pl_bund_10y, eur_irs, usd_irs, eurpln_close, eurpln_session, irs_src,
irs_gap_note, [flags], sant_pl_yields (extra), pap_table (null), pap_close (null; another agent fills both).

**Schema check (schema_check.log): 0 errors.** scripts/schema_check.py: top-level key order = template order (minus pap keys, plus optional flags /
sant_pl_yields), every non-pap path and leaf type present in 2026-11/research/curves_pap_1.json (null leaves all have template precedents:
cds5y/pl_bund_10y/eurpln_close/eurpln_session.*/fx_header_date null as in R 2026-11-12/16).

## Source
Santander Bank Polska "Codziennik" ("Polska Gospodarka i Rynki Finansowe"), 3-page PDF, archived at erste.pl. Label: "Santander Bank Polska daily
(Codziennik) of DD Mon 2021, archived at erste.pl". Page 2 tables "Rynek stopy procentowej <date>": Obligacje na rynku międzybankowym (2L WS0922,
5L DS0725, 10L DS1030), Stawki IRS (PL/US/EZ; tenors 1,2,3,4,5,8,10L - no 7Y, so irs['7']=null and eur/usd have no '7', as in 2026), Stawki WIBOR,
Stawki FRA (1x4,3x6,6x9,9x12,3x9,6x12 - all six present), Miary ryzyka fiskalnego (CDS 5Y USD, Spread 10L to Bund), "Poprzednia sesja na rynku FX <date>"
(min/max/otwarcie/zamkn./fixing). Footnote "**Informacje odnoszą się do stawek kupna na rynku międzybankowym na koniec dnia" -> side = bid
(IRS and FRA tables); "Źródło: Refinitiv, Datastream". Same layout in every daily 27 May - 30 Jun.
- Archive: SP/dl/erste_archiwum.html (shared copy, 5.2 MB, valid): group 05-2021 20 items, 06-2021 21 items. dl/ids.tsv (scripts/ids.py).
- PDFs fetched 8 Dec 2026 (HTTP 200) via https://www.erste.pl/regulation_file_server/timeYYYYMMDDhhmmss/download?id=<id>&lang=pl_PL -> dl/pdf/YYYYMMDD.pdf
  (+ .hdr headers, + pdftotext -layout .txt). Ids: 27-05 162964, 28-05 162988, 31-05 162990, 01-06 162999, 02-06 163002, 04-06 163003, 07-06 163006,
  08-06 163021, 09-06 163025, 10-06 163060, 11-06 163087, 14-06 163106, 15-06 163136, 16-06 163215, 17-06 163216, 18-06 163220, 21-06 163222,
  22-06 163226, 23-06 163228, 24-06 163229, 25-06 163233, 28-06 163237, 29-06 163251, 30-06 163254.
- **Upload times**: URL time = Warsaw local (CEST): it equals the HTTP Last-Modified + 2h in every file. PDF CreationDate carries +02'00' (irs_src.created
  in UTC). URL times: 31 May 09:15, 1 Jun 09:23, 2 Jun 09:32, 4 Jun 09:39, 7 Jun 09:10, 8 Jun 09:14, 9 Jun 09:05, 10 Jun 09:17, 11 Jun 09:25,
  14 Jun 09:09, 15 Jun 09:16, 16 Jun 09:11, 17 Jun 09:21, 18 Jun 09:22, 21 Jun 09:38, 22 Jun 09:16, 23 Jun 09:10, 24 Jun 09:25, 25 Jun 09:23,
  28 Jun 08:45, 29 Jun 08:49, 30 Jun 08:50. 19 of 22 uploads are after 09:00 (recorded in irs_src.upload as "late: N min"); >=25 min flagged
  (2, 4, 11, 21, 24 Jun). Values are C-dated end-of-day levels and are used (Aug/Nov 2026 precedent).
- NBP table A (api.nbp.pl, dl/nbp/eur.json): every daily's EUR/PLN fixing equals the NBP fixing of the header date (C).

## Checks
- scripts/chk.py: for every consecutive pair of dailies, change column = level difference within 1bp for PL/US/EZ IRS, FRA, bonds, CDS, spread.
  All pairs 0 mismatches except 28.05->31.05 (spread block copied) and 01.06->03.06 (unseen 2 Jun session in between).
- **Brief check: there IS a daily on R 10 Jun (id 163060, headed 09.06.2021), 21 Jun (163222, headed 18/06/2021) and 25 Jun (163233, headed 24.06.2021)**,
  each listed in the archive and each headed C. No reconstruction was needed for those R; values read as printed.
- Header date = C for 21 of 22 R (format alternates dd.mm.yyyy / dd/mm/yyyy, recorded as printed).

## Flags
- **R 4 Jun (C 2 Jun): table headed 03.06.2021** (Corpus Christi; no daily on 3 Jun). PL IRS and FRA change columns all 0 -> printed = 2 Jun closes
  carried (read as printed; 5/7 IRS tenors and 4/6 FRAs moved vs 01.06, not stale). usd_irs/eur_irs DERIVED 2 Jun = 03.06 level minus change (+-1bp).
  cds5y, pl_bund_10y = null (3 Jun prints; derivable spread 205 not used). FX block = 3 Jun offshore session -> eurpln_close and min/max/open/close
  null, fixing 4.4654 (= NBP 105/A of 2 Jun) kept; fx_header_date null. sant_pl_yields derived (0.38/1.29/1.85), with a caution on the 2Y.
- **R 31 May (C 28 May): spread block stale** (exact copy of the 28 May daily's 27.05 block) -> pl_bund_10y null. Rest fresh.
- **R 1 Jun (C 31 May, US Memorial Day + UK bank holiday)**: US IRS column is a near-carried holiday print (changes +1/0/0/0/0/-1/0); kept, flagged.
- R 21 Jun (C 18 Jun, Juneteenth): US IRS moved normally (-8bp 10Y); informational flag.
- CDS 5Y USD (PL): 46-47 all month with a change column that is always 0 (the 27.05->28.05 jump 37->46 printed +10); levels kept as printed, low
  information content.
- eurpln_close = Santander "zamkn." (Refinitiv close), not PAP.

## sant_pl_yields (extra key)
{header_date, 2Y/5Y/10Y: {bond, yield, chg_bp}, derived, note} from "Obligacje na rynku międzybankowym" (side not stated). Cross-check only.

## Scripts (scripts/)
ids.py (archive -> ids.tsv), parse.py (txt -> raw.json), chk.py (change-column chain check), build.py (curves.json, flags), schema_check.py.
Run: `python3 -I scripts/ids.py ../dl/erste_archiwum.html > dl/ids.tsv` (sorted), fetch loop (curl -L), pdftotext -layout,
`python3 -I scripts/parse.py dl/pdf raw.json; python3 -I scripts/chk.py raw.json; python3 -I scripts/build.py .;
python3 -I scripts/schema_check.py curves.json <2026-11 curves_pap_1.json>`.
