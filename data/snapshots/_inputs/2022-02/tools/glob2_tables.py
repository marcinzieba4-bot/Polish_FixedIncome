# Tables for write_facts_feb.py built from facts_global_1/2.json (exec'd there; uses ge/latest). Sources and Warsaw times: notes_global1.md, notes_global2.md.
def MNB(R):
    if ge(R, '0223'):
        return (3.4, "hiked 22 Feb 2022 (+50bp to 3.40%; 1W deposit rate set weekly above it)", "22 Mar 2022",
                "1W deposit 4.60% (24 Feb tender)" if ge(R, '0225') else "1W deposit 4.30% (17 Feb tender)", "22 Feb")
    return (2.9, "hiked 25 Jan 2022 (+50bp to 2.90%; 1W deposit rate set weekly above it)", "22 Feb 2022", "1W deposit 4.30% (27 Jan tender)", "25 Jan")


def UKCPI(R):
    return dict(v=5.5, m="Jan (core 4.4)") if ge(R, '0217') else dict(v=5.4, m="Dec (core 4.2)")


def CZCPI(R):
    return dict(v=9.9, m="Jan") if ge(R, '0215') else dict(v=6.6, m="Dec")


def ROCPI(R):
    return dict(v=8.19, m="Dec")


def REGIME(R):
    return latest({'0131': "a hawkish Fed (March lift-off signalled) and Russian troops massed at Ukraine's borders",
                   '0204': "global tightening (BoE 5-4 hike, a hawkish ECB turn) and Russia-Ukraine tension",
                   '0211': "US CPI 7.5% and a 50bp March Fed hike priced, with Russia-Ukraine tension",
                   '0214': "US warnings that a Russian invasion of Ukraine could come any moment and fast Fed repricing",
                   '0216': "a war scare (some Russian troops reported returning to base) and fast Fed repricing",
                   '0218': "renewed escalation fears (the US calls Russia's pullback claim 'false'; shelling in Donbas) and fast Fed repricing",
                   '0221': "the US says Putin has decided to invade Ukraine; the West threatens unprecedented sanctions",
                   '0222': "escalation: Russia recognised the Donetsk and Luhansk 'republics' (21 Feb evening)",
                   '0223': "escalation: Russian troops sent into Donbas, first Western sanctions, Nord Stream 2 halted",
                   '0225': "war: Russia launched a full-scale invasion of Ukraine on 24 Feb (energy prices up, flight to core bonds, CEE FX sell-off)",
                   '0228': "war in Ukraine and sweeping sanctions (SWIFT exclusions, a freeze of Bank of Russia reserves announced 26 Feb)"}, R)
