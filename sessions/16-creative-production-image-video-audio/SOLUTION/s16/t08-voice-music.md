# t08 — write prose first, then direct with tags

The spoken line from mission 7, for Eleven v4. The rule: the script reads as plain prose first — punctuation, sentence length, and context carry most of the performance already — and the audio tags are added only where the words alone are not enough.

## 1. The prose version (zero tags)

```
A father opens the refrigerator in a bright kitchen. The cold air rolls out over the counter.
He looks at the camera and says: cold that holds for years. Then he calls to the kids in the
other room: dinner is ten minutes away. The door swings shut.
```

## 2. The directed version (same words, tags added)

```
[door pops] A father opens the refrigerator in a bright kitchen. [refrigerator hum] The cold
air rolls out over the counter. He looks at the camera and says, [calm] cold that holds for
years. Then, [calling out] dinner is ten minutes away. [kitchen ambience] The door swings shut.
```

Five tags, each one a direction: the door pop, the hum under the line, the calm read, the call to the other room, the room tone that closes the scene.

## 3. The tag count, counted by a script

```
$ sed -n "/\[door pops\] A father/,/swings shut/p" s16/t08-voice-music.md \
    | grep -oE "\[[a-z ]+\]" | sort | uniq -c
   1 [calling out]
   1 [calm]
   1 [door pops]
   1 [kitchen ambience]
   1 [refrigerator hum]
```

5 distinct tags in the directed block (the sed range lifts the block out so the count is not polluted by this listing itself; the prose block holds none). The same count, machine-checked by the session scorer.

## 4. The three model decisions

- **The narration engine: Eleven v4.** This is made content — a produced ad with narration and a character — which is exactly the v4 lane (narration, characters, voice over, dubbing, in Creative and via the API). **v4 Turbo stays for real-time work and voice agents**, which this is not: v4 buys the wider expressive range, better voice control, and steadier long-form consistency.
- **The music model: Suno v6 Wild first.** Real users report v6 generations have come out more generic, and the guess is a smaller training pool of songs — so the exploration model goes first to escape the generic sound, and the **flagship Suno v6** runs only when the idea is final and clear. v6 Mini stays what it is: the free plan's faster model, for drafts without a budget.
- **The commercial fallback: ElevenLabs Music v2.5.** The licensed branch — built in partnership with artists and the music industry — is the safe path for anything commercial, and it is strongest at dance genres. A paid ad does not ship on an unlicensed generation; the licensed model is not the creative ceiling, it is the legal floor.
