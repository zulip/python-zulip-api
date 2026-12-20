# Converter bot

The Converter bot converts a number from one unit to another: lengths,
areas, volumes, weights, temperatures and data sizes.

## Setup

Run the bot as described in
[Running a bot](https://zulip.com/help/running-bots#running-a-bot).

A Zulip server with embedded bots enabled (`EMBEDDED_BOTS_ENABLED`) can
also run it as an embedded bot.

## Usage

In a channel, start your message with a mention of the bot, followed by the
number and the two units:

```
@converter <number> <unit_from> <unit_to>
```

In a direct message with the bot, leave out the mention: an embedded bot
reads it as part of the text. `converter` stands for the bot's name: use
the name you gave it.

`<number>` can be any number, such as `12`, `13.05` or `0.002`. The units
must be from the same category in the table below, and can have a prefix
from the table after it. Send `help` to get a list of units in Zulip.

### Examples

| Message | Reply |
| ------- | ----- |
| `@converter 12 celsius fahrenheit` | 12 celsius = 53.600054 fahrenheit |
| `@converter 100 km mi` | 100 km = 62.137119 mi |
| `@converter 31.5 square-mile ha` | 31.5 square-mile = 8158.4625 ha |
| `@converter 0.002 kilomile millimeter` | 0.002 kilomile = 3218688.0 millimeter |
| `@converter 3 megabyte kilobit` | 3 megabyte = 24576.0 kilobit |

To convert several numbers in one message, start each conversion after the
first with the word `@convert`, typed as plain text rather than as a
mention:

```
@converter 2 m cm @convert 12 celsius fahrenheit
```

The bot numbers its answers:

```
1. conversion: 2 m = 200.0 cm
2. conversion: 12 celsius = 53.600054 fahrenheit
```

### Units

Each unit can be written in full or with the abbreviation in brackets.

| Category | Units |
| -------- | ----- |
| Length | centimeter (cm), decimeter (dm), meter (m), kilometer (km), inch (in), foot (ft), yard (y), mile (mi), nautical-mile (nmi) |
| Area | square-centimeter (cm^2, cm2), square-decimeter (dm^2, dm2), square-meter (m^2, m2), square-kilometer (km^2, km2), square-inch (in^2, in2), square-foot (ft^2, ft2), square-yard (y^2, y2), square-mile (mi^2, mi2), are (a), hectare (ha), acre (ac) |
| Volume | cubic-centimeter (cm^3, cm3), cubic-decimeter (dm^3, dm3), liter (l), cubic-meter (m^3, m3), cubic-inch (in^3, in3), fluid-ounce (fl-oz), cubic-foot (ft^3, ft3), cubic-yard (y^3, y3), teaspoon (tsp), tablespoon (tbsp), cup |
| Weight | gram (g), kilogram (kg), ton (t), ounce (oz), pound (lb) |
| Temperature | kelvin (k), celsius (c), fahrenheit (f) |
| Data | bit, byte |

Fluid ounce, teaspoon, tablespoon and cup are US customary measures: a cup
is 236.6 milliliters.

### Prefixes

A prefix goes in front of a unit's full name, as in `kilomile` or
`millimeter`; it doesn't work with abbreviations.

| Prefix | Factor |
| ------ | ------ |
| atto | 10<sup>-18</sup> |
| femto | 10<sup>-15</sup> |
| pico | 10<sup>-12</sup> |
| nano | 10<sup>-9</sup> |
| micro | 10<sup>-6</sup> |
| milli | 10<sup>-3</sup> |
| centi | 10<sup>-2</sup> |
| deci | 10<sup>-1</sup> |
| deca | 10<sup>1</sup> |
| hecto | 10<sup>2</sup> |
| kilo | 10<sup>3</sup> |
| mega | 10<sup>6</sup> |
| giga | 10<sup>9</sup> |
| tera | 10<sup>12</sup> |
| peta | 10<sup>15</sup> |
| exa | 10<sup>18</sup> |

For bits and bytes, each step of 10<sup>3</sup> counts as 1024 instead:
a kilobyte is 1024 bytes, and a megabyte 1048576 bytes.

## Notes

* Units and prefixes can be written in any case.
* Results are rounded to 7 significant digits. Fahrenheit conversions are
  slightly off, as the example shows: 12 celsius gives 53.600054
  fahrenheit rather than 53.6.
* If the units are from different categories, the bot says so: for
  example, `2 celsius kilometer` gets "`Meter` and `Celsius` are not from
  the same category."
