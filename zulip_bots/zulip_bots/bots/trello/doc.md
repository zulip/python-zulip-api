# Trello bot

The Trello bot shows your [Trello](https://trello.com/) boards in Zulip: the
boards themselves, a board's lists and cards, and a card's checklists.

## Setup

1. Get an API key and a token for your Trello account, as described in
   Trello's
   [API introduction](https://developer.atlassian.com/cloud/trello/guides/rest-api/api-introduction/):
   create a Power-Up, generate an API key for it, then click the **Token**
   link next to the key and allow access. The token can read and change
   your whole Trello account, and anyone who can message the bot can see
   what it lists.
2. Note your Trello username, shown in your Trello profile.
3. Save these in a file named `trello.conf`:

    ```
    [trello]
    api_key = <your API key>
    access_token = <your token>
    user_name = <your Trello username>
    ```

4. Run the bot as described in
   [Running a bot](https://zulip.com/help/running-bots#running-a-bot),
   passing that file with `--bot-config-file`:

    ```
    zulip-run-bot trello --config-file ~/path/to/zuliprc --bot-config-file ~/path/to/trello.conf
    ```

When it starts, the bot checks the key with Trello, and quits if Trello
says it's invalid.

## Usage

Start your message with a mention of the bot, followed by a command:

```
@trello <command>
```

`trello` stands for the bot's name: use the name you gave it.

| Command | What it does |
| ------- | ------------ |
| `help` | Describe the bot. |
| `list-commands` | List these commands. |
| `get-all-boards` | List your boards, with their IDs. |
| `get-all-lists <board_id>` | List the lists on a board. |
| `get-all-cards <board_id>` | List the cards on a board, with their IDs. |
| `get-all-checklists <card_id>` | List a card's checklists and their items. |

### Example

```
@trello get-all-boards
```

The bot replies with a numbered list of your boards. Each board's name
links to it in Trello, and is followed by its ID, which you can use with
`get-all-lists` and `get-all-cards`. In the same way, `get-all-cards`
gives the card IDs to use with `get-all-checklists`, which marks each
checklist item `[X]` if it's complete and `[-]` if not.

## Notes

* Commands that need an ID reply "Invalid Arguments." without one, and
  "Invalid Response. Please check configuration and parameters." if Trello
  doesn't accept it.
* For anything else, the bot replies "Command not supported".

## Adding a command

Add the command and its description to `supported_commands` in
`trello.py`, so that `list-commands` shows it, and update
`test_list_commands_command` in `test_trello.py`.
