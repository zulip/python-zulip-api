# GIPHY bot

The GIPHY bot replies with a GIF from [GIPHY](https://giphy.com/) that
matches the words you send it.

## Setup

1. Create a GIPHY account, then click **Create an API Key** on the
   [developer dashboard](https://developers.giphy.com/dashboard/), and copy
   the key.
2. Save it in a file named `giphy.conf`:

    ```
    [giphy]
    key = <your GIPHY API key>
    ```

3. Run the bot as described in
   [Running a bot](https://zulip.com/help/running-bots#running-a-bot),
   passing that file with `--bot-config-file`:

    ```
    zulip-run-bot giphy --config-file ~/path/to/zuliprc --bot-config-file ~/path/to/giphy.conf
    ```

When it starts, the bot checks the key with GIPHY, and exits with an error
if GIPHY rejects it.

A Zulip server with embedded bots enabled (`EMBEDDED_BOTS_ENABLED`) can
also run it as an embedded bot. The server asks for the key when you add
the bot, and checks it the same way.

## Usage

In a channel, start your message with a mention of the bot, followed by the
words:

```
@giphy <words>
```

In a direct message with the bot, leave out the mention: an embedded bot
reads it as part of the text. `giphy` stands for the bot's name: use the
name you gave it.

### Example

```
@giphy hello
```

The bot replies with a link to a GIF, which Zulip shows as a preview, and
the "Powered by GIPHY" mark.

## Notes

* The bot uses GIPHY's translate endpoint, which picks one GIF for the
  words you send.
* A mention with no words gets a random GIF.
* If GIPHY has no GIF for the words, the bot replies `Sorry, I don't have a
  GIF for "<words>"!`. If it can't reach GIPHY, it says it can't process
  the request right now.
* New GIPHY keys are limited to 100 requests an hour; see GIPHY's
  [API docs](https://developers.giphy.com/docs/api/) for upgrading a key.
