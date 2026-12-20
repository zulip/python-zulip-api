# YouTube bot

The YouTube bot searches [YouTube](https://www.youtube.com/) and replies
with a link to the top video, or a list of videos, for the words you send
it.

## Setup

1. Get a YouTube Data API key, as described in Google's
   [YouTube Data API authentication](https://developers.google.com/youtube/data/guides/authentication)
   guide: in the [Google Cloud console](https://console.cloud.google.com/),
   create or select a project, enable the
   [YouTube Data API v3](https://console.cloud.google.com/apis/library/youtube.googleapis.com),
   then select **Create credentials** → **API key** on the project's
   **Credentials** page.
2. Save it in a file named `youtube.conf`, with the other two settings:

    ```
    [youtube]
    key = <your API key>
    number_of_results = 5
    video_region = US
    ```

    * `number_of_results` is how many videos the `list` command shows.
    * `video_region` is a two-letter country code, such as `US` or `IN`:
      the bot searches YouTube as viewers in that country see it.

3. Run the bot as described in
   [Running a bot](https://zulip.com/help/running-bots#running-a-bot),
   passing that file with `--bot-config-file`:

    ```
    zulip-run-bot youtube --config-file ~/path/to/zuliprc --bot-config-file ~/path/to/youtube.conf
    ```

When it starts, the bot runs a test search, and exits with an error if
YouTube rejects the key.

## Usage

Start your message with a mention of the bot, followed by the words to
search for:

```
@youtube <words>
```

`youtube` stands for the bot's name: use the name you gave it.

| Message | What the bot does |
| ------- | ----------------- |
| `@youtube <words>` | Link to the top video. |
| `@youtube top <words>` | The same. |
| `@youtube list <words>` | List the top videos, up to `number_of_results`. |
| `@youtube help` | Describe these commands. |

### Example

```
@youtube funny cats
```

The bot replies "Here is what I found for `funny cats`:", then the top
video's title and a "Watch now" link to it, which Zulip shows as a
preview. With `list`, each video gets a line with its title and a "Watch
now" link, without previews.

## Notes

* If YouTube finds no videos, the bot says it couldn't find any. If it
  can't reach YouTube, or YouTube returns an error, it says it couldn't
  process the request.
* By default, a Google project can make 100 YouTube searches a day, and
  each reply, like the bot's check when it starts, is one search. See
  Google's [quota costs](https://developers.google.com/youtube/data/determine_quota_cost).
