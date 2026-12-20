# Define bot

The Define bot looks up an English word with the OwlBot dictionary API, and
replies with each of its definitions, its part of speech and an example
sentence.

## Setup

Run the bot as described in
[Running a bot](https://zulip.com/help/running-bots#running-a-bot).

## Usage

Start your message with a mention of the bot, followed by the word:

```
@define <word>
```

`define` stands for the bot's name: use the name you gave it.

### Example

```
@define cat
```

The bot replies:

```
cat:

* (noun) a small domesticated carnivorous mammal with soft fur, a short
  snout, and retractile claws. It is widely kept as a pet or for catching
  mice, and many breeds have been developed.
  their pet cat
```

A word with several meanings gets one bullet for each.

## Notes

* Send one word at a time. A message with more than one word gets
  "Definitions for phrases are not available."
* The word can only contain the letters A to Z. Anything else, such as a
  hyphen, an apostrophe, a digit or an accented letter, gets "Definitions
  of words with symbols are not possible."
* If the dictionary has no entry for the word, or can't be reached, the bot
  replies with the word and "Could not load definition."
* A definition without an example sentence shows "No example available."
