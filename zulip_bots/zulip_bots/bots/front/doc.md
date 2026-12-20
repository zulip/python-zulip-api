# Front bot

The Front bot acts on [Front](https://front.com/) conversations from Zulip:
it can archive, delete, reopen or mark a conversation as spam, and add a
comment to it.

It works in topics named after a Front conversation, such as the topics the
[Front integration](https://zulip.com/integrations/front) creates, which
use the conversation's ID (like `cnv_kqatm2`) as the topic name.

## Setup

1. In Front, create an API token as described in
   [API tokens](https://dev.frontapp.com/docs/create-and-revoke-api-tokens)
   (**Settings** → **Developers** → **API Tokens**), with access to the
   inboxes whose conversations the bot should manage.
2. Save it in a file named `front.conf`:

    ```
    [front]
    api_key = <your API token>
    ```

3. Run the bot as described in
   [Running a bot](https://zulip.com/help/running-bots#running-a-bot),
   passing that file with `--bot-config-file`:

    ```
    zulip-run-bot front --config-file ~/path/to/zuliprc --bot-config-file ~/path/to/front.conf
    ```

## Usage

In a topic whose name contains a Front conversation ID, start your message
with a mention of the bot, followed by a command:

```
@front <command>
```

`front` stands for the bot's name: use the name you gave it.

| Command | What it does |
| ------- | ------------ |
| `help` | List these commands. |
| `archive` | Archive the conversation. |
| `delete` | Delete the conversation. |
| `spam` | Mark the conversation as spam. |
| `open` | Reopen the conversation. |
| `comment <text>` | Add `<text>` to the conversation as a comment. |

### Example

In the topic `cnv_kqatm2`:

```
@front comment @bender, I thought you were supposed to be cooking for this party.
```

The bot adds the comment to the conversation, and replies "Comment was
sent."

## Notes

* The bot finds the conversation ID by looking for `cnv_` followed by
  lowercase letters and digits anywhere in the topic name. If there isn't
  one, as in a direct message, it replies "No conversation ID found."
* Front attributes each comment to the teammate whose email address matches
  the Zulip account that sent the command.
* If Front rejects a request, the bot replies "Something went wrong."
