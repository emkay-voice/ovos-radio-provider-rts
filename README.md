# <img src='https://raw.githubusercontent.com/emkay-voice/ovos-radio-provider-rts/main/icon.png' card_color='#880E4F' width='50' height='50' style='vertical-align:bottom'/> RTS radio, Switzerland

French-speaking Switzerland's public radio, RTS, for
[ovos-media-provider-radio](https://github.com/emkay-voice/ovos-media-provider-radio): RTS Première, Espace 2 and Option Musique
with today's programmes, and Couleur 3 without. Made for [Emkay](https://emkay.ai), works on any OpenVoiceOS.

To ask what is on, install [ovos-skill-radio](https://github.com/emkay-voice/ovos-skill-radio) too: the stations play without it.

This is an alpha. It is not made or approved by RTS.

## Examples

- "Mets RTS Première", "play Couleur 3"
- "Qu'y a-t-il sur Espace 2 ?", "what is on RTS Première tonight?"

## Only today

RTS asks programs not to read its pages for other days (its robots.txt), so tomorrow isn't known until it is there. Just after midnight the page
can still be yesterday's, and then nothing is known. Couleur 3's page doesn't tell its programmes. There are no recordings.

## Who is behind it

RTS is part of SRG SSR, Switzerland's public broadcaster, an association that is paid for mostly by the radio and television fee.

## How to use it

Install it, and turn it on in the control panel under *Library → Radio → Providers*.

## You turn it on yourself

[RTS' terms](https://www.rts.ch/entreprise/a-propos/8994021-conditions-generales.html) (2.1, in French) allow private use only. Anything else needs RTS' written permission. They don't mention programmes
like this one.

The provider is off until you have read that and turned it on. It

- reads one page for each station you have, at most once an hour and only when something asks for today's programmes,
- keeps the programmes on your device, for your own use,
- passes nothing on, and puts nothing on the net again.

The sound comes straight from RTS' own addresses. Whether all this is right for you is yours to judge. This is not legal advice.

## Without the control panel

This provider is turned on in the radio's settings, `~/.config/mycroft/media_providers/radio.json`,
by its name `rts` in `accepted`. It has no other settings.

First read [RTS' terms](https://www.rts.ch/entreprise/a-propos/8994021-conditions-generales.html) and [You turn it on yourself](#you-turn-it-on-yourself)
above. Turning it on means you have read and accept them:

```json
{
  "accepted": ["rts"]
}
```

Make the file if it isn't there. If it is, add your line inside its `{ }` and keep the rest. If there already is
an `accepted`, add the name to its list. Restart OpenVoiceOS afterwards. Take the name out of the list to turn it off again.

## In a browser

The programmes can't be read by other web pages. In Emkay in a browser the stations can be played, and the programmes are borrowed from the
radio skill in the house, when you have an Emkay Home.

## Languages

The programmes' names and texts are RTS' own, in French. The terms are explained in Emkay's 14 languages; everything except English and Danish is machine translated.

## Tags

#radio #radioguide #switzerland #emkay

## Questions and ideas

Ask or share an idea in [Store & Skills](https://github.com/orgs/emkay-voice/discussions/categories/store-skills) in Emkay's discussions – reading needs no account. Something that doesn't work goes in this repo's [issues](https://github.com/emkay-voice/ovos-radio-provider-rts/issues).

## License

Apache-2.0. Made by [emkay-voice](https://github.com/emkay-voice), maintained by Andreas Lorensen. That is the provider. The programmes and their names belong to RTS.
