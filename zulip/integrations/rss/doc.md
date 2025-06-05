# Zulip RSS integration

Get updates from RSS and Atom feeds in Zulip!

!!! tip ""

    [The Zapier integration][zapier] is usually a simpler way to
    integrate RSS with Zulip.

[zapier]: /integrations/zapier

### Create Zulip bot for RSS notifications

{start_tabs}

1.  {!create-an-incoming-webhook.md!}

1.  [Download your bot's `zuliprc` file][download-zuliprc]. Either save it
    as `.zuliprc` in your `~/` directory, or use the `--config-file` option
    to specify the path to your bot's `zuliprc`.

1.  [Subscribe the bot][subscribe-channels] to the Zulip channel where RSS
    notifications should be sent.

{end_tabs}

[download-zuliprc]: /api/api-keys#download-a-zuliprc-file
[subscribe-channels]: /help/manage-user-channel-subscriptions#subscribe-a-user-to-a-channel

### Set up the RSS integration script

{start_tabs}

1.  {!download-python-bindings.md!}

1.  {!install-requirements.md!}

1.  Create a file containing RSS or Atom feed URLs, with one URL per line,
    at `~/.cache/zulip-rss/rss-feeds`, creating the `~/.cache/zulip-rss`
    directory if it doesn't exist. To use a different location, pass the
    `--feed-file` [option](#configuration-options) to the integration
    script.

1.  Run the integration script to send summaries of RSS entries from your
    favorite feeds, with the command:

    `{{ integration_path }}/rss-bot`

1.  _(optional)_ To configure the script, pass command-line arguments.

    ```
    {{ integration_path }}/rss-bot \
    --stream="news" \
    --max-batch-size=5 \
    --earliest-entry-age=7 \
    --unwrap --math
    ```

    See [configuration options](#configuration-options) for the list of
    available options.

1.  The integration script checks your feeds once per run. To check them
    regularly, add a crontab entry for it with `crontab -e`.

    This sample crontab entry processes feeds stored in the default
    location every 10 minutes, and posts at most one new entry from each
    feed to the **#news** channel each time:

    `*/10 * * * * {{ integration_path }}/rss-bot --stream="news" --max-batch-size=1`

{end_tabs}

{!congrats.md!}

![RSS bot message](/static/images/integrations/rss/001.png)

### Configuration options

The integration script accepts the following command-line arguments:

- `--feed-file`: The path to the file containing the RSS feed URLs. The
  default location is `~/.cache/zulip-rss/rss-feeds`.

- `--data-dir`: The directory where the integration keeps track of the
  entries it has already sent, and writes its log file, `rss-bot.log`. The
  default location is `~/.cache/zulip-rss`.

- `--stream`: The name of the Zulip channel you want to receive
  notifications in. By default, notifications are sent to the **#rss**
  channel.

- `--topic`: The name of the topic to which the RSS entries will be posted.
  By default, for each RSS feed URL specified, the feed's title, or the URL
  if the feed has no title, is used for the topic name.

- `--max-batch-size`: The maximum number of notifications you'd like to
  receive from each of your feeds in a single run. If a feed has more new
  entries, the most recent ones are sent. By default, up to three
  notifications are sent.

- `--earliest-entry-age`: The maximum age, in days, of the oldest
  entries you'd like to receive notifications for. The default value is
  30 days.

- `--unwrap`: This option converts word-wrapped paragraphs in the
  notification content into single lines.

- `--math`: This option converts `$` in the notification content to `$$`,
  for KaTeX processing.

### Related documentation

- [Configuring the Python bindings](/api/configuring-python-bindings)
- [feedparser's list of supported feed formats][feedparser]

[feedparser]: https://feedparser.readthedocs.io/en/latest/introduction/
