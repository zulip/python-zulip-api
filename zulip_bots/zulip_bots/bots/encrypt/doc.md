# Encrypt bot

The Encrypt bot encodes messages with
[ROT13](https://en.wikipedia.org/wiki/ROT13), which replaces each letter
with the one 13 places further along the alphabet: A becomes N, and N
becomes A. Encoding text twice gives back the original, so the same bot
also decodes.

ROT13 hides text from a quick glance, such as a spoiler or the answer to
a puzzle, but it isn't real encryption: anyone can decode it. Don't use
it for anything secret.

## Setup

Run the bot as described in
[Running a bot](https://zulip.com/help/running-bots#running-a-bot).

A Zulip server with embedded bots enabled (`EMBEDDED_BOTS_ENABLED`) can
also run it as an embedded bot.

## Usage

In a channel, start your message with a mention of the bot, followed by
the text:

```
@encrypt <text>
```

In a direct message with the bot, leave out the mention: an embedded bot
reads it as part of the text. `encrypt` stands for the bot's name: use the
name you gave it.

The bot replies in the same conversation with `Encrypted/Decrypted text:`
followed by the encoded text. To decode text, send it to the bot in the
same way.

### Example

| Message | Reply |
| ------- | ----- |
| `@encrypt Meet me at 5pm!` | Encrypted/Decrypted text: Zrrg zr ng 5cz! |
| `@encrypt Zrrg zr ng 5cz!` | Encrypted/Decrypted text: Meet me at 5pm! |

## Notes

* Only the letters A to Z change, and each keeps its case. Digits,
  spaces, punctuation and other letters, such as `é`, stay as they are.
* The bot encodes the message's Markdown source, so link addresses,
  emoji names and mentions of other people come back encoded, and don't
  work until the text is decoded.
* In a channel, the bot only answers when its mention comes first: a
  message that mentions it later on gets no reply.
* There's no help command: `@encrypt help` replies with
  `Encrypted/Decrypted text: uryc`.
