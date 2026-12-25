# Mention bot

The Mention bot uses [Mention](https://mention.com/en/) to find recent web
pages that mention a keyword, and replies with links to them.

## Setup

1. Log in to [Mention's developer site](https://dev.mention.com/login) and
   create an app: enter its name, description, website and redirect URI
   (the bot uses neither of the last two), accept the agreement, and click
   **Create New App**. Copy the app's access token.
2. Save it in a file named `mention.conf`:

    ```
    [mention]
    access_token = <your access token>
    ```

3. Run the bot as described in
   [Running a bot](https://zulip.com/help/running-bots#running-a-bot),
   passing that file with `--bot-config-file`:

    ```
    zulip-run-bot mention --config-file ~/path/to/zuliprc --bot-config-file ~/path/to/mention.conf
    ```

When it starts, the bot checks the token with Mention, and quits if
Mention says it's invalid.

## Usage

Start your message with a mention of the bot, followed by the keyword:

```
@mention <keyword>
```

`mention` stands for the bot's name: use the name you gave it.

### Example

```
@mention Zulip
```

The bot replies with "The most recent mentions of `Zulip` on the web are:",
followed by one line for each page Mention found, with the page's title
linking to it.

## Notes

* Each query creates a new alert in your Mention account, named after the
  keyword, which looks for English-language web pages. Remove the alerts
  in Mention when you no longer need them.
* Send `help` to get a short description of the bot.
