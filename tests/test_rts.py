"""RTS' station pages, from made-up ones."""
import datetime
import time
from zoneinfo import ZoneInfo

import pytest
from ovos_radio_provider_rts import MONTHS, RTSProvider, read_page
from ovos_media_provider_radio.provider import fits

LANGS = ["ca-ES", "da-DK", "de-DE", "en-US", "es-ES", "eu-ES", "fr-FR", "gl-ES", "it-IT", "nb-NO", "nl-NL", "pt-BR", "pt-PT", "sv-SE"]


def at(*when):
    return int(datetime.datetime(*when, tzinfo=ZoneInfo("Europe/Zurich")).timestamp())


def item(clock, title, host="", about=""):
    about = f"<p>{about}</p>" if about else ""
    return f'''<article class="programme-item"> <a href="x"> <span class="time">{clock}</span> <h2 class="title">{title}</h2>
        <p class="animators">{host}</p> {about}<div class="music-tracks"><h4>Programme musical</h4><p>no</p></div></a></article>'''


def page(day, *items):
    number = "1er" if day.day == 1 else day.day
    return f'<h4 class="title-day">lundi {number} {MONTHS[day.month - 1]}</h4>' + "".join(items or (item("00:03", "CQFD", "Anne", "L&#39;eau"), item("22:03", "Vacarme")))


def test_a_day():
    first, last = read_page(page(datetime.date(2026, 12, 31)), datetime.date(2027, 1, 1))        # the page can be a day behind
    assert (first.title, first.start, first.end, first.about) == ("CQFD", at(2026, 12, 31, 0, 3), at(2026, 12, 31, 22, 3), "Anne – L'eau")
    assert (last.end, last.about) == (at(2027, 1, 1), "")
    assert read_page(page(datetime.date(2027, 1, 1)), datetime.date(2026, 12, 31))[0].start == at(2027, 1, 1, 0, 3)
    for wrong in ("<html></html>", page(datetime.date(2027, 1, 1), " ")):
        with pytest.raises(ValueError):
            read_page(wrong, datetime.date(2027, 1, 1))


def test_only_today_is_asked_for():
    p, asked, now = RTSProvider(), [], time.time()
    today = datetime.datetime.now(ZoneInfo("Europe/Zurich")).date()
    p.get = lambda address: asked.append(address) or (page(today) if "espace" in address else "<html></html>")
    midnight = at(today.year, today.month, today.day)
    told = p.programmes(midnight, midnight + 86400, ["espace2", "optionmusique", "couleur3", "unknown"])
    assert [r.title for r in told["espace2"]] == ["CQFD", "Vacarme"] and told == {"couleur3": [], "espace2": told["espace2"]}        # the other one failed
    assert p.programmes(now + 2 * 86400, now + 3 * 86400, ["espace2"]) == {"espace2": []}
    assert asked == ["https://www.rts.ch/espace-2/", "https://www.rts.ch/option-musique/"] and not any("date" in a for a in asked)
    with pytest.raises(ValueError):
        p.programmes(midnight, midnight + 86400, ["optionmusique"])


def test_it_is_off_until_its_terms_are_read():
    assert sorted(RTSProvider.terms) == LANGS and all("rts.ch" in t and "RTBF" not in t and "KEXP" not in t for t in RTSProvider.terms.values())


def test_stations():
    stations = RTSProvider().stations("fr-FR", "CH")
    assert len({s.id for s in stations}) == len(stations) == 4 and not any(fits(s) for s in stations) and all(s.main and s.url.startswith("https://") for s in stations)
