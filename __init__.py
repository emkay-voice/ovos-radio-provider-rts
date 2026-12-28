# Copyright 2026 emkay-voice
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""RTS, French-speaking Switzerland's public broadcaster, for ovos-media-provider-radio: RTS Première, Espace 2 and Option Musique
with today's programmes, and Couleur 3, whose page doesn't tell them.

The programmes are read from each station's own page at rts.ch, which has the day it is. The pages for other days are closed to
programs (robots.txt), so they are left alone. RTS' terms allow private use only and ask for written permission for anything
else, so this provider is off until the user has read them (`terms`).
"""
import datetime
import html
import json
import re
import time
from pathlib import Path
from zoneinfo import ZoneInfo

from ovos_media_provider_radio.provider import Programme, RadioProvider, Station, fetch

PAGE = "https://www.rts.ch/{station}/"
STREAM = "https://stream.srg-ssr.ch/m/{name}/mp3_128"
ZONE = ZoneInfo("Europe/Zurich")
MONTHS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre", "décembre"]
#: says who is asking
AGENT = {"User-Agent": "ovos-radio-provider-rts (+https://github.com/emkay-voice/ovos-radio-provider-rts)"}
#: {id: (name, its page, its stream, what else it is called)}
STATIONS = {
    "premiere": ("RTS Première", "rts-premiere", "la-1ere", ["rts la première", "la première rts", "rts 1ère"]),
    "espace2": ("Espace 2", "espace-2", "espace-2", ["rts espace 2", "espace deux"]),
    "couleur3": ("Couleur 3", "couleur3", "couleur3", ["rts couleur 3", "couleur trois"]),
    "optionmusique": ("Option Musique", "option-musique", "option-musique", ["rts option musique"])}

#: those whose page has the programmes
GUIDED = ("premiere", "espace2", "optionmusique")


def plain(markup):
    return " ".join(html.unescape(re.sub(r"<[^>]+>", " ", markup)).split())


def read_page(page, today):
    """[Programme] of the day a station's page is about. It says "lundi 28 décembre", so the year is the nearest one."""
    said = re.search(r'class="title-day">\s*\w+ (\d+)(?:er)? (\w+)', page)
    if not said or said[2].lower() not in MONTHS:
        raise ValueError("RTS' page looks different than it did")
    number, month = int(said[1]), MONTHS.index(said[2].lower()) + 1
    day = min((datetime.date(year, month, number) for year in (today.year - 1, today.year, today.year + 1)
               if (month, number) != (2, 29) or year % 4 == 0), key=lambda d: abs(d - today))
    rows = []
    for item in page.split('<article class="programme-item">')[1:]:
        clock, title = re.search(r'class="time">\s*(\d\d):(\d\d)', item), re.search(r'<h2 class="title">(.*?)</h2>', item, re.S)
        if not clock or not title or not plain(title[1]):
            continue
        hosts = re.search(r'<p class="animators">(.*?)</p>(?:\s*<p>(.*?)</p>)?', item, re.S)
        about = " – ".join(x for x in (plain(p or "") for p in (hosts.groups() if hosts else ())) if x)
        at = datetime.datetime.combine(day, datetime.time(int(clock[1]), int(clock[2])), ZONE)
        rows.append(Programme(int(at.timestamp()), plain(title[1]), None, about[:300]))
    if not rows:
        raise ValueError("RTS' page has no programmes")
    rows.sort(key=lambda p: p.start)
    midnight = int(datetime.datetime.combine(day + datetime.timedelta(days=1), datetime.time(), ZONE).timestamp())
    for p, end in zip(rows, [p.start for p in rows[1:]] + [midnight]):
        p.end = end
    return rows


class RTSProvider(RadioProvider):
    name, title = "rts", "RTS (Switzerland)"
    why = "Today's programme times from the stations' own public pages, for the household's own use; RTS' terms allow private use."
    terms = json.loads((Path(__file__).parent / "terms.json").read_text(encoding="utf-8"))
    days = 1
    browser = False
    get = staticmethod(lambda address: fetch(address, **AGENT).decode("utf-8", "replace"))

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._seen = {}

    def _today(self, station):
        """What the station's page says, read once an hour at most."""
        made, said = self._seen.get(station, (0, None))
        if time.time() - made > 3600:
            said = read_page(self.get(PAGE.format(station=STATIONS[station][1])), datetime.datetime.now(ZONE).date())
            self._seen[station] = (time.time(), said)
        return said

    def stations(self, lang, country):
        return [Station(id_, name, "Radio Télévision Suisse (RTS)", STREAM.format(name=stream), list(says), PAGE.format(station=page))
                for id_, (name, page, stream, says) in STATIONS.items()]

    def programmes(self, start, end, stations):
        wanted, out, wrong = [s for s in stations if s in GUIDED], {s: [] for s in stations if s in STATIONS and s not in GUIDED}, None
        if start > time.time() + 86400 or end < time.time() - 86400:
            return {**out, **{s: [] for s in wanted}}        # only today is known
        for station in wanted:
            try:
                out[station] = [p for p in self._today(station) if p.end > start and p.start < end]
            except Exception as e:  # noqa: BLE001 - the others may still answer
                wrong = e
        if wrong and not out:
            raise wrong
        return out
