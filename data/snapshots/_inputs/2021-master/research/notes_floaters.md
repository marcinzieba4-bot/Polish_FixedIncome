# Floaters (WZ) and linkers (IZ): sources and gaps, Aug 2020 to Dec 2021

## WZ coupons
- Source: MoF notices on gov.pl/web/finanse ("Stopa procentowa obligacji serii WZ (dd.mm.yyyy - dd.mm.yyyy)"). The list is at komunikaty-dlug?page=34..39. Local copies are in dl/a_*.html, and the PDF attachments are in dl/pdf/.
  - 20.05.2020 (25.05-25.11.2020): 0.69%. Fixings 18/19/20.05 = 0.69/0.69/0.69. Lines: WZ1122, WZ0524, WZ0525, WZ0528, WZ1129.
  - 22.07.2020 (25.07.2020-25.01.2021): 0.28%. Fixings 20/21/22.07 = 0.28 each. Lines: WZ0121 (final coupon), WZ0124, WZ0126.
  - 06.10.2020: separate WZ1126 notice for 25.05-25.11.2020, 0.69%. WZ1126 was first sold 08.10.2020.
  - 20.11.2020 (25.11.2020-25.05.2021): 0.25%. Fixings 18/19/20.11 = 0.25 each. Lines: May/Nov lines plus WZ1126 and WZ1131. WZ1131 was first sold 26.11.2020.
  - 20.01.2021 (25.01-25.07.2021): 0.25%. Fixings 18/19/20.01. Lines: WZ0124, WZ0126. Payment 26.07.2021 because 25.07 was a Sunday.
  - 20.05.2021 (25.05-25.11.2021): 0.25%. Fixings 18/19/20.05.
  - 22.07.2021 (25.07.2021-25.01.2022): 0.25%. Fixings 19/20/21.07.
  - 22.11.2021 (25.11.2021-25.05.2022): 2.02%. Fixings 18.11 = 2.01, 19.11 = 2.02, 22.11 = 2.04.
- Rule as observed: coupon = mean of the WIBOR 6M fixings on the 5th, 4th and 3rd business day before the period start, rounded to 2 dp, margin 0. This holds for all lines and periods.
  - I could not retrieve the issue letters (finanse-arch.mf.gov.pl is in maintenance). The margin of 0 is inferred because coupon = WIBOR average for every line.
- Negative rates: the MoF komunikat of 19.08.2020 says that if the coupon is negative, nothing is paid and holders owe nothing (dl/pdf/f09abdf4...pdf).
- Publication time: gov.pl shows the date only. On every 2020-2021 notice the date equals the 3rd fixing date.
  - WIBOR is published about 11:00 Warsaw time, so the notice appeared after that.
  - Treat the coupon as known on the evening of the notice date. It can also be computed by anyone from public WIBOR fixings on that date.
  - The PDF CreationDate metadata is template time and was not used.
  - I found no PAP or bankier timestamps.
- WIBOR 6M cross-check against stooq failed (proxy error). The fixings are taken from the MoF notices themselves.

## Static data and outstanding amounts
- Source: the MoF Obligacje_Hurtowe.xlsm workbook, sheet 'Operacje'.
- The 'Zadłużenie' sheet is only a snapshot (27.11.2026), so outstanding amounts were rebuilt by summing operations by settlement date.
  - Check: the summed totals equal the Zadłużenie values for every live line.
  - Amounts are in PLN bn nominal, at month-ends, plus 2020-07-31, 2020-08-24 and 2020-08-31.
- First sales:
  - WZ1126: 08.10.2020 (switch auction)
  - WZ1131: 26.11.2020 (switch auction)
  - WZ1127: not sold until 11.03.2022, so it is outside scope
- WZ0524: an off-auction buyback (PP) of 2.498 bn by PKO BP on 22.04.2020 is in Operacje. The gov.pl komunikat about it is dated 20.05.2021, which looks like a late or migrated posting. This is already reflected in all amounts from Jul 2020.
- WZ1122 decreases in Nov and Dec 2021 because of switch buybacks.
- WZ0121 was redeemed 25.01.2021 (outstanding shown as 0 from that date).

## IZ0823 (the only IZ alive in 2021)
- Source: issue letter List emisyjny 28/2008 of 25.07.2008 (dl/iz/iz-0823.pdf, obtained via obligacje.pl).
- Terms: 2.75% real coupon, paid annually on 25 Aug. Base WB = 115.14238. Index ratio SI uses W(m-3) and W(m-2), linearly interpolated by day, rounded to 5 dp. Redemption is floored at par.
- Outstanding: 3.889 bn nominal throughout.
- The MoF daily "współczynniki indeksacji" tables for 2020-2021 were NOT retrieved:
  - the gov.pl page now shows only IZ0831 and IZ0836
  - finanse-arch is down
  - Wayback is unreachable
- The values in the JSON were recomputed with the issue-letter formula from the GUS m/m CPI CSV (dl/gus_cpi_utf8.csv).
  - One pre-2008 m/m value was adjusted so that WB matches 115.14238.
  - Check: SI(01.12.2018) published by MoF = 1.18613, computed = 1.18611, so expect errors of about ±3e-5.
  - Payment-day SI: 25.08.2020 = 1.25373 (interest about 34.48 per 1000); 25.08.2021 = 1.30873 (about 35.99 per 1000).
- Availability: the month-m table is computable once GUS publishes the m/m CPI for month m-2. This is around the 15th of month m-1; the letter uses a substitute index if CPI is not out by the 22nd.
  - Exact GUS release dates for 2020-2021 were not compiled.
  - Note: the January 2021 CPI release date was affected by the GUS basket and weight change; verify it.
