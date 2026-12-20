# Zulip xkcd integration

Get [xkcd](https://xkcd.com/) comics in Zulip! For each comic, the bot
posts its number, title and image, along with its alt text.

{start_tabs}

1. {!create-a-generic-bot.md!}
   [Download the bot's `zuliprc` file][download-zuliprc].

1. Install the `zulip_bots` package:

    ```
    pip install zulip_bots
    ```

1. Run the xkcd bot, using the `zuliprc` file you downloaded:

    ```
    zulip-run-bot xkcd --config-file ~/path/to/zuliprc
    ```

1. Mention the bot at the start of a message, followed by a
   [command](#commands), such as `@xkcd latest`.

{end_tabs}

{!congrats.md!}

![xkcd bot message](/static/images/integrations/xkcd/001.png)

### Commands

- `latest`: Posts the latest comic.
- `random`: Posts a random comic.
- `<number>`: Posts the comic with that number, such as `1234`.
- `help`: Lists these commands.

### Related documentation

- [Running interactive bots](/help/running-bots)

[download-zuliprc]: /api/api-keys#download-a-zuliprc-file
