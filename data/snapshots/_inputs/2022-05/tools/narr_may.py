"""Hand-written point-in-time texts for the May 2022 reports (keys 'MMDD' = first report date the text applies to; latest() picks the last
key <= R). Sources: research/baseline_*.json, facts_*.json and notes (first dated mention, Warsaw time)."""
import json, pathlib
RS = pathlib.Path(__file__).resolve().parents[1] / 'research'
_G = [json.load(open(RS / f'facts_global_{i}.json')) for i in (1, 2)]
FEDP = {**_G[0]['fed_pricing_by_R'], **_G[1]['fed_pricing_by_R']}
ECBP = {**_G[0]['ecb_pricing'], **_G[1]['ecb_pricing']}
BOEP = {**_G[0]['boe_pricing'], **_G[1]['boe_pricing']}

# ---------------------------------------------------------------- data
CORE_APR = "7.7%"          # April core CPI (NBP, 16 May 14:00) - set from plfacts2
GDP_Q1 = "8.5% y/y"        # Q1 GDP flash (GUS, 17 May 10:00) - set from plfacts2

PROJ = ("NBP March projection (8 Mar; unchanged rate 2.75%, cut-off 7 Mar): CPI 10.8% / 9.0% / 4.2% (2022-24; 50% bands 2022 9.3-12.2%, 2023 7.0-11.0%), GDP 4.4% / 3.0% / 2.7%;"
        " CPI peak ~12% in Q3 2022; next projection July")

# ---------------------------------------------------------------- MPC voices (first dated mention)
MPCV = {'0429': "Kochalski (27 Apr): neither announces nor excludes another 100bp; consensus for 5 May shifting to 75-100bp (Santander leans to 100bp); BGK sees a ~6% terminal rate.",
        '0502': "After the 12.3% flash the consensus moved to +100bp on 5 May; ING sees a 7.5% terminal, Morgan Stanley 7%; Szpunar (NBP, 29 Apr): no reason to revise the March GDP path.",
        '0504': "Santander, ING and Credit Agricole expect +100bp on 5 May, BOS 75bp; Glapiński's conference is on Fri 6 May 15:00.",
        '0505': "Consensus +100bp for 5 May (16 of 17 in the PAP survey); FRAs price ~7.5% in three months (Ebury).",
        '0506': "Analysts still see a 6.5-8.5% terminal after the smaller step; Pekao lifts its 2022 CPI forecast to 12.2%; Glapiński speaks on Fri 6 May 15:00.",
        '0509': "Glapiński (6 May): hikes continue until inflation falls durably, 75bp is 'not a sign of the end', no target ('not saying no to 6%'), cuts hoped for at end-2023, CPI peak in June-July; April minutes: the war weakens growth.",
        '0510': "Kotecki (9 May): more hikes needed, the 'missing' 25bp of May carries over; Goldman lifts its NBP terminal to 7%; Glapiński (6 May): no end in sight to hikes.",
        '0513': "The Sejm re-appointed Glapiński for a second term (12 May, 234-223); Kotecki (9 May): more hikes needed; Glapiński (6 May): hikes until inflation falls durably.",
        '0516': "Litwiniuk (14 May): hikes 'too fast', prefers gradual tightening; Goldman: CPI peak ~14%, NBP to 7%; Glapiński re-appointed (12 May).",
        '0517': "Kotecki (16 May): real rates are negative, hikes must continue, CPI may rise ~3pp more; core CPI jumped to 7.7%; Litwiniuk (14 May): hikes 'too fast'.",
        '0518': "Kotecki (16 May): hikes must continue while real rates are negative; Q1 GDP 8.5% leaves room to tighten; markets price a ~7.5% terminal rate.",
        '0519': "S&P's Broyer (18 May): Polish rates heading towards 7% 'if not higher'; Kotecki (16 May): hikes to continue.",
        '0524': "Glapiński (Davos, 23 May): the MPC will probably keep raising rates in coming months until sure inflation durably declines, with the pace calibrated to supply-side inflation; Dąbrowski: no stagflation threat.",
        '0525': "Sura (24 May): hikes calibrated to data, no terminal rate set; Glapiński (23 May): further hikes in coming months; Santander: 1Y-ahead FRAs 25-30bp below their post-decision levels.",
        '0526': "Szałamacha (NBP board, 25 May): the CPI peak may come in August; Sura (24 May): no terminal rate set; Glapiński (23 May): hikes continue in coming months.",
        '0527': "NBP opinion (26 May): universal credit holidays could cost banks up to PLN 20bn and a POLONIA-based WIBOR replacement would weaken transmission; Glapiński (23 May): hikes continue.",
        '0531': "PKO (30 May): the market prices a ~7.5% terminal reference rate; May CPI flash forecasts 13.6-14.0% (Santander, BOS); Glapiński (23 May): hikes continue in coming months.",
}

SHIELD = {'0429': "The anti-inflation shield (VAT cuts on food, fuel and energy) runs to end-July; the government signals an extension; the APK (26 Apr) assumes shields to end-2022 and a GG deficit of 4.3% of GDP.",
          '0505': "Buda (4 May): most shield measures likely extended beyond July; the APK (26 Apr) assumes a 4.3% GG deficit in 2022.",
          '0509': "Glapiński expects the shield to run into 2023; the government plans a borrower-support bill (credit holidays) and a PIT cut to 12% from July.",
          '0511': "Borrower-support package (10 May): 4+4 months of credit holidays on PLN mortgages (H2 2022 and 2023), WIBOR to be replaced from 2023 - banks and economists warn of weaker policy transmission; new retail bonds announced (11 May).",
          '0513': "Sejm passed the PIT cut to 12% and extended the electricity excise cut to 31 Jul (12 May); credit-holiday bill due in government on 17 May; new 1Y/2Y retail bonds from June.",
          '0516': "Part of the 'anti-Putin' shield to be extended; credit-holiday bill heads to the government; KPO milestones agreed, EC approval expected within days.",
          '0518': "Government adopted the borrower-support bill (17 May): 8 months of credit holidays (2+2 in Q3-Q4 2022, one per quarter in 2023), WIBOR replacement from 2023, Borrower Support Fund; PM: an extension of the whole shield 'highly probable'.",
          '0520': "Senate passed the VAT amendment extending shield items to 31 Jul (19 May); the credit-holiday bill heads to the Sejm (25-26 May).",
          '0526': "New retail bonds from June (25 May): 1Y ROR at the NBP reference rate (5.25%) and 2Y DOR (reference + 0.25%); Morawiecki: EC KPO approval within days.",
          '0527': "Rzeczkowska (26 May): CPI to start falling at year-end; June ROR/DOR offer PLN 3bn each; EC approval of the KPO expected within days.",
          '0530': "Sejm passed the Supreme Court bill (Disciplinary Chamber; a KPO condition); the President signed the VAT amendment extending the shield to 31 Jul.",
          '0531': "Buda (30 May): credit holidays from July, a new WIBOR replacement index proposed in the autumn if needed; EC to approve the KPO on Wed 1 Jun; Moody's calls the Disciplinary Chamber bill credit positive.",
}

RISK = {'0429': "The curve sits at ~6.2-6.6% after the gas cut-off sell-off; risks: April flash CPI (29 Apr, 11.3-11.5% expected), the MoF May plan, Moody's (29 Apr), the 5 May MPC (75-100bp), the zloty near 4.69-4.72.",
        '0502': "The 12.3% flash pushed yields 10-20bp higher and the consensus to +100bp; risks: the Fed (4 May), the 5 May MPC, Glapiński (6 May), US payrolls (6 May), the 12 May switch.",
        '0504': "Thin holiday trade with London shut; risks: the Fed (4 May evening), the MPC (5 May, +100bp consensus), Glapiński (6 May), payrolls (6 May).",
        '0505': "Bonds weaker before the Fed (10Y ~6.56%); risks: the Fed decision (tonight), the MPC (5 May, +100bp expected), BoE/CNB (5 May), Glapiński (6 May).",
        '0506': "The MPC delivered only 75bp and the front end rallied; risks: Glapiński's tone (6 May 15:00), US payrolls (6 May), global sell-off, the 12 May switch.",
        '0509': "Glapiński kept hikes open but the curve steepened on the global bond sell-off; risks: US CPI (11 May), the 12 May switch, the Sejm vote on Glapiński, April CPI final (13 May).",
        '0510': "10Y near 7% with global equities at 52-week lows; risks: the credit-holiday bill (10 May), US CPI (11 May), the 12 May switch, final CPI (13 May).",
        '0511': "The borrower-support package raises transmission and bank-risk concerns; risks: US CPI (11 May), the 12 May switch, the Sejm vote on Glapiński, final CPI (13 May).",
        '0512': "Bonds steady as KPO hopes firmed the zloty; risks: the switch today, the Sejm vote on Glapiński (12 May), final CPI and C/A (13 May).",
        '0513': "The switch raised net PLN 0.95bn and bonds rallied 15-20bp; risks: final CPI and the current account (13 May), core CPI (16 May), Q1 GDP (17 May).",
        '0516': "CPI 12.4% confirmed, bonds rallied on KPO news; risks: core CPI (16 May), Q1 GDP flash (17 May), the BGK FPC tender (18 May), April wages/industry (19-20 May).",
        '0517': "Bonds rallied 10-16bp on KPO hopes and a firmer zloty; risks: Q1 GDP flash (17 May), the BGK FPC tender (18 May), April wages/industry (20 May), the credit-holiday bill.",
        '0518': "Core CPI 7.7% and GDP 8.5% beat forecasts yet bonds extended the rally; risks: the BGK FPC tender and the MoF EUR benchmark (18 May), industry/wages (20 May), global risk-off.",
        '0519': "MoF sold EUR 2bn of 10Y bonds and BGK PLN 1.3bn of FPC paper; risks: global risk-off (Nasdaq -5%), industry/wages/PPI (20 May), the credit-holiday bill.",
        '0520': "Bonds firm, 10Y ~6.5%; risks: industry, wages and PPI (20 May), retail (23 May), the 26 May MoF sale (PLN 3-7bn), KPO news.",
        '0523': "Industry missed, wages and PPI beat; WZ May/Nov lines reset to 6.68%; risks: retail (23 May), the MoF offer (24 May), the 26 May sale, the Sejm votes on the Supreme Court and credit-holiday bills.",
        '0524': "Glapiński signals more hikes; risks: M3 and the MoF offer (24 May), the 26 May sale (PLN 3-7bn), FOMC minutes (25 May), the zloty near 4.60.",
        '0525': "EUR/PLN broke below 4.60 for the first time since the invasion; risks: the 26 May sale (PLN 4-7bn offered), FOMC minutes (25 May), KPO news.",
        '0526': "New retail bonds at 5.25-5.50% compete with deposits and short POLGBs; risks: the MoF sale today (PLN 4-7bn), the Sejm vote on the Supreme Court bill, May CPI flash (31 May).",
        '0527': "The sale raised PLN 5.78bn incl. the additional sale and bonds sold off 6-8bp after it; risks: May CPI flash and Q1 GDP detail (31 May), the June supply plan, the 8 Jun MPC.",
        '0530': "Bonds weaker (+7-12bp) despite the KPO progress; risks: May CPI flash (31 May, 13.6-14.0% expected), the June plan, the TBSP change (OK0724 enters after 31 May), the 8 Jun MPC.",
        '0531': "EC approval of the KPO is expected on 1 Jun; risks: May CPI flash (today 10:00, 13.6-14.0% expected), the June MoF plan, the 8 Jun MPC (75-100bp debated).",
}

NBP_STANCE = {'0429': "Hiking; 75-100bp expected on 5 May", '0502': "Hiking; +100bp expected on 5 May after CPI 12.3%",
              '0506': "Hiking; smaller 75bp step", '0509': "Hiking; no end in sight (Glapiński)", '0516': "Hiking; some members urge a slower pace"}
ECB_STANCE = {'0429': "On hold; APP to end in Q3, a July hike debated", '0510': "On hold; July lift-off openly discussed (Villeroy, Schnabel)",
              '0512': "On hold; Lagarde: APP ends early Q3, a hike weeks later"}
FED_STANCE = {'0429': "Hiking; 50bp expected on 4 May", '0505': "Hiking; 50bp steps at the next couple of meetings, QT from 1 June",
              '0516': "Hiking; Powell: 50bp at each of the next two meetings",
              '0517': "Hiking; core CPI 7.7% keeps pressure on", '0524': "Hiking; more hikes in coming months (Glapiński)",
              '0524': "On hold; Lagarde: July lift-off, out of negative rates by end-Q3",
              '0518': "Hiking; Powell: will not hesitate to go beyond neutral", '0526': "Hiking; minutes: 50bp at the next couple of meetings",
}

# ---------------------------------------------------------------- fiscal / financing / ratings
FISCAL_BASE = "2022 budget act: deficit PLN 29.9bn, gross borrowing needs ~PLN 222bn; APK (26 Apr): GG deficit 4.3% of GDP in 2022, 3.7% in 2023, a budget amendment planned for early summer"
FISCAL = {'0502': "; Soboń (29 Apr): the amendment keeps the GG deficit at 4.3% of GDP",
          '0510': "; MoF (9 May): budget accounts PLN 87.5bn, domestic marketable debt PLN 768.2bn, PLN 84.7bn left to redeem in 2022",
          '0513': "; MoF (9 May): accounts PLN 87.5bn, PLN 84.7bn left to redeem in 2022; Sejm passed the PIT cut to 12% from July (12 May)"}
FRISK = {'0429': "2022 gross borrowing needs ~61% financed at end-March (Skuza, 31 Mar); budget accounts ~PLN 89bn; April sales PLN 12.1bn incl. additional sales (12 and 21 Apr)",
         '0502': "2022 gross borrowing needs ~66% financed and accounts ~PLN 87bn at end-April (Skuza, 29 Apr); non-residents +PLN 3.0bn in March to 130.1bn",
         '0510': "2022 needs ~66% financed (29 Apr); accounts PLN 87.5bn, domestic marketable debt PLN 768.2bn (MoF, 9 May); non-residents held 130.1bn at end-March"}
SUPPLY_DONE = {'0513': "; 12 May switch: PLN 5.21bn sold vs 4.26bn bought back (net +0.95bn)"}
RAT = {'0429': "S&P A- stable (affirmed 1 Apr); Fitch A- stable (18 Feb); Moody's A2 stable - its scheduled review is on Fri 29 Apr (after the close).",
       '0502': "S&P A- stable (1 Apr); Fitch A- stable (18 Feb); Moody's A2 stable (affirmed 29 Apr); no further review scheduled before H2.",
          '0517': "; Soboń (16 May): no 2022 financing problem, large prefinancing; EC spring forecast GG deficit 4.0% of GDP in 2022",
          '0525': "; Rzeczkowska (24 May): central budget surplus ~PLN 9.2bn after April; 2021 deficit PLN 26.4bn (budget report)",
         '0519': "2022 needs ~66% financed (29 Apr); MoF priced a EUR 2bn 10Y bond (18 May, 2.85%, book >EUR 4bn); budget FX accounts EUR 3.88bn at end-April",
         '0523': "2022 needs ~66% financed (29 Apr); EUR 2bn 10Y bond priced 18 May; State Treasury debt ~PLN 1,153.8bn at end-April (MoF estimate)",
               '0527': "; 12 May switch net +0.95bn; 26 May sale PLN 5.53bn + 0.25bn additional",
       '0525': "S&P A- stable (1 Apr); Fitch A- stable (18 Feb); Moody's A2 stable (29 Apr); R&I affirmed A stable (24 May).",
       '0531': "S&P A- stable; Fitch A- stable; Moody's A2 stable (30 May: the Disciplinary Chamber bill is credit positive); R&I A stable (24 May).",
}

# ---------------------------------------------------------------- calendar
PLAN_Q2 = ("MoF Q2 plan (31 Mar): 4-5 sale auctions with PLN 20-35bn, 1-2 switch auctions buying back 2022-23 maturities; April: two sales (12 Apr PLN 4.58bn and 21 Apr 7.54bn"
           " incl. additional sales). The May plan is due ~29 Apr.")
PLAN_MAY = ("MoF May plan (29 Apr): one switch on 12 May (settle 16 May) selling OK0724, PS0527, WZ1127, WZ1131, DS0432 (+ possibly others) and buying back OK0722, WS0922,"
            " WZ1122, PS0123, OK0423; one sale on 26 May (settle 30 May) of PLN 3-7bn in the same series; no T-bills.")
PLAN_ADD = {'0511': "Switch offer (10 May): sells OK0724, PS0527, WZ1127, WS0428, WZ1131, DS0432; buys back OK0722, WS0922, WZ1122, PS0123, OK0423.",
            '0513': ("12 May switch: PLN 5.21bn sold (demand 6.12bn; WZ1127 1.73bn, DS0432 1.53bn at 6.765%, WS0428 1.06bn at 6.980%, PS0527 0.79bn at 7.120%,"
                     " OK0724 0.08bn at 6.888%) vs 4.26bn bought back (OK0722 1.45bn, WS0922 1.25bn, WZ1122 1.15bn, PS0123 0.35bn, OK0423 0.05bn)."),
            '0502': "BGK May calendar (29 Apr): one optional FPC tender on 18 May (no FPC tender held in 2022 so far)."}
PLAN_ADD_UNTIL = {'0511': '0513'}
TIMING = {'0429': "April supply was heavy (PLN 12.1bn sold); the May plan, due 29 Apr, sets the next switch and sale.",
          '0502': "May supply: the 12 May switch and the 26 May sale (PLN 3-7bn); 2022 needs ~66% financed, so supply pressure is moderate.",
          '0513': "May supply: the switch is done (net +0.95bn); the 26 May sale (PLN 3-7bn) remains; 2022 needs ~66% financed.",
            '0518': "OK0724/PS0527/WZ1127/WZ1131/DS0432 PLN 0.36bn issued outside auctions (17 May; non-market transfer, not an auction).",
            '0519': "MoF priced a EUR 2bn 10Y bond (18 May; MS+110bp, yield 2.85%). BGK FPC tender (18 May): PLN 1.26bn sold (FPC0328 0.52bn, FPC0631 0.71bn) + 0.06bn additional.",
            '0525': "Sale offer (24 May): OK0724, PS0527, WZ1127, WS0428, WZ1131, DS0432 for PLN 4-7bn on 26 May (settlement 30 May).",
            '0527': ("26 May sale: PLN 5.53bn sold (demand 7.03bn; PS0527 1.51bn at 6.755%, DS0432 1.38bn at 6.574%, OK0724 0.38bn at 6.479%, WS0428 0.12bn at 6.606%,"
                     " WZ1127 1.57bn, WZ1131 0.58bn) + 0.25bn additional (WZ1127/WZ1131)."),
            '0530': "GPWB TBSP change effective after the 31 May session (27 May): OK0724 enters (17 bonds); DS0432 +1.58m, WS0428 +1.06m, PS0527 +0.90m units.",
            '0531': "No June plan by the info cut-off.",
                  '0525': '0527',
          '0525': "May supply: the switch is done (net +0.95bn); the 26 May sale offers PLN 4-7bn; 2022 needs ~66% financed and the EUR 2bn bond adds funding.",
          '0527': "May supply is done (switch net +0.95bn, sale PLN 5.78bn); the June plan is due at the end of May; retail ROR/DOR sales start in June.",
}


def events(R, ge):
    A = lambda d, ty, ti, no='', sd='': dict(date=d, type=ty, title=ti, note=no, source_date=sd)
    ev = [A('2022-04-29', 'Data', 'GUS April flash CPI', '11.3-11.5% expected.', 'GUS calendar'),
          A('2022-04-29', 'Index', 'TBSP.Index periodic change (effective after the session)', 'No entries or exits; 16 bonds.', 'GPW Benchmark, 27 Apr'),
          A('2022-04-29', 'Rating', "Moody's review of Poland (A2 stable)", 'After the close.', 'PAP weekly, 25 Apr'),
          A('2022-05-02', 'Data', 'Manufacturing PMI (April)', '', 'S&P Global'),
          A('2022-05-04', 'CB', 'FOMC decision (3-4 May)', '+50bp expected.', 'Fed calendar'),
          A('2022-05-05', 'MPC', 'MPC decision', '+100bp consensus.' if ge(R, '0502') else '75-100bp expected.', 'NBP 2022 schedule'),
          A('2022-05-05', 'CB', 'BoE and CNB decisions', '', 'BoE/CNB calendars'),
          A('2022-05-06', 'MPC', 'Glapiński press conference', '15:00.', 'PAP, 2 May') if ge(R, '0504') else None,
          A('2022-05-06', 'Data', 'US payrolls (April)', '', 'BLS'),
          A('2022-05-11', 'Data', 'US CPI (April)', '', 'BLS'),
          A('2022-05-12', 'Auction', 'MoF switch auction', 'Sells OK0724, PS0527, WZ1127, WS0428, WZ1131, DS0432; buys back OK0722, WS0922, WZ1122, PS0123, OK0423.' if ge(R, '0511')
            else 'Lines in the May plan.', 'MoF offer, 10 May' if ge(R, '0511') else 'MoF May plan, 29 Apr') if ge(R, '0502') else None,
          A('2022-05-13', 'Data', 'GUS final April CPI; NBP current account (March)', '', 'GUS/NBP calendars'),
          A('2022-05-16', 'Data', 'NBP core inflation (April)', '', 'NBP calendar'),
          A('2022-05-17', 'Data', 'GUS Q1 GDP flash', '', 'GUS calendar'),
          A('2022-05-18', 'Auction', 'BGK optional FPC tender', 'Optional.', 'BGK, 29 Apr') if ge(R, '0502') else None,
          A('2022-05-18', 'Data', 'UK and euro-area CPI (April)', '', 'ONS/Eurostat'),
          A('2022-05-19', 'Data', 'GUS April wages, employment, industry, PPI', '', 'GUS calendar'),
          A('2022-05-23', 'Data', 'GUS April retail sales; NBP M3', '', 'GUS/NBP calendars'),
          A('2022-05-25', 'Cash flow', 'WZ May/Nov coupon reset', 'WIBOR 6M-based; MoF notice ~20 May.', 'bond terms'),
          A('2022-05-25', 'CB', 'FOMC minutes (3-4 May)', '', 'Fed calendar'),
          A('2022-05-26', 'Auction', 'MoF sale auction', 'PLN 3-7bn.', 'MoF May plan, 29 Apr') if ge(R, '0502') else None,
          A('2022-05-31', 'Data', 'GUS May flash CPI; Q1 GDP structure', '', 'GUS calendar'),
          A('2022-05-31', 'Index', 'TBSP.Index periodic change (effective after the session)', '', 'GPW Benchmark rules'),
          A('2022-05-31', 'CB', 'MNB decision', '', 'MNB calendar'),
          A('2022-06-08', 'MPC', 'MPC decision', '', 'NBP 2022 schedule'),
          A('2022-06-09', 'CB', 'ECB decision', '', 'ECB calendar')]
    ev = [e for e in ev if e and not any(e['date'] == d and e['title'] == t for md, d, t in EV_DROP if ge(R, md))]
    ev += [A(*e) for md, e in EV_ADD if ge(R, md)]
    return sorted(ev, key=lambda e: (e['date'], e['type']))


EV_ADD = [('0517', ('2022-05-17', 'Data', 'GUS Q1 GDP flash', '8.1% expected.', 'GUS calendar')),
          ('0525', ('2022-05-26', 'Auction', 'MoF sale auction', 'Offers OK0724, PS0527, WZ1127, WS0428, WZ1131, DS0432 for PLN 4-7bn.', 'MoF offer, 24 May')),
          ('0530', ('2022-05-31', 'Index', 'TBSP.Index periodic change (effective after the session)', 'OK0724 enters; 17 bonds.', 'GPW Benchmark, 27 May')),
          ('0526', ('2022-06-01', 'Retail', 'New retail bonds ROR (1Y) and DOR (2Y) on sale', 'ROR at the reference rate, DOR +0.25%.', 'MoF, 25 May'))]
EV_DROP = [('0517', '2022-05-17', 'GUS Q1 GDP flash'), ('0525', '2022-05-26', 'MoF sale auction'), ('0530', '2022-05-31', 'TBSP.Index periodic change (effective after the session)')]

# ---------------------------------------------------------------- quasi
SUP = {'0429': "<b>Supply:</b> no BGK FPC tender held in 2022 so far (the optional 27 Apr tender was cancelled on 25 Apr); 2022 FPC issuance cap PLN 22.2bn; no PFR activity. NBP purchases of guaranteed bonds stopped in November 2021.",
       '0502': "<b>Supply:</b> BGK's May calendar (29 Apr) has one optional FPC tender on 18 May; no FPC sale in 2022 so far; NBP purchases suspended.",
       '0519': "<b>Supply:</b> BGK sold PLN 1.26bn of FPC bonds on 18 May (FPC0328 0.52bn, FPC0631 0.71bn; demand ~1.46bn) + 0.06bn additional - the first FPC sale of 2022; NBP purchases suspended.",
}

# ---------------------------------------------------------------- audit
AUCT_ASOF = {'0429': "21 Apr 2022 sale (+ additional sale)", '0513': "12 May 2022 switch"}
AUCT_PUB = {'0429': "auction days (21 Apr: ISBnews 12:15)", '0513': "12 May 2022 (ISBnews 12:20)"}
AUCT_NOTE = {'0429': "Sales on 12 and 21 Apr 2022 with additional sales.", '0513': "12 May switch: PLN 5.21bn sold vs 4.26bn bought back."}
FIN_PUB = {'0429': "31 Mar", '0502': "29 Apr", '0510': "29 Apr, 9 May"}
TBSP_MAY = "The 31 May change (27 May: OK0724 enters, 17 bonds) takes effect after the 31 May session, i.e. in no May report."
TBSP_MAY_R = "0530"
WZ_ASOF = {'0429': "May/Nov lines 2.02% from 25 Nov 2021; Jan/Jul lines (WZ0124, WZ0126) 3.21% from 25 Jan 2022"}
WZ_PUB = {'0429': "20 Jan 2022 (gov.pl page date)"}
WZ_NOTE = {'0429': "Next reset of the May/Nov lines on 25 May 2022 (MoF notice ~20 May; WIBOR 6M ~6.6%).",
             '0527': "26 May 2022 sale (+ additional sale)",
            '0527': "26 May 2022 (PAP 11:34; additional sale 15:03)",
             '0518': "12 May switch: PLN 5.21bn sold vs 4.26bn bought back. The non-market issue of 17 May (PLN 0.36bn) stays in the file but is not an auction.",
             '0527': "12 May switch (net +0.95bn); 26 May sale PLN 5.53bn + 0.25bn additional. The non-market issue of 17 May stays in the file but is not an auction.",
           '0525': "29 Apr, 9 May, 24 May",
          '0523': "May/Nov lines 6.68% from 25 May 2022 (notice 20 May); Jan/Jul lines (WZ0124, WZ0126) 3.21% from 25 Jan 2022",
          '0523': "20 May 2022 (gov.pl page date; PDF 11:11)",
           '0523': "May/Nov lines reset to 6.68% for 25 May-25 Nov 2022 (WIBOR 6M 6.67/6.68/6.69 on 18-20 May).",
}

# MoF rows from the 2022 master by first dated mention: (MMDD of R, master date, ops)
OPS_PLACEMENT = [('0513', '2022-05-12', ('AZ', 'ZG')), ('0518', '2022-05-17', ('OB',)), ('0527', '2022-05-26', ('AS', 'SD'))]
