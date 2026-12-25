# Baremetrics bot

The Baremetrics bot shows data from your [Baremetrics](https://baremetrics.com/)
account in Zulip: your account details, and the sources, plans, customers
and subscriptions Baremetrics tracks. It can also create plans.

## Setup

1. Log in to Baremetrics, open the
   [API settings](https://app.baremetrics.com/settings/api), and copy your
   **Live API Key**.
2. Save it in a file named `baremetrics.conf`:

    ```
    [baremetrics]
    api_key = <your Live API Key>
    ```

3. Run the bot as described in
   [Running a bot](https://zulip.com/help/running-bots#running-a-bot),
   passing that file with `--bot-config-file`:

    ```
    zulip-run-bot baremetrics --config-file ~/path/to/zuliprc --bot-config-file ~/path/to/baremetrics.conf
    ```

When it starts, the bot checks the key with Baremetrics, and quits if
Baremetrics doesn't recognize it.

## Usage

Start your message with a mention of the bot, followed by a command:

```
@baremetrics <command>
```

`baremetrics` stands for the bot's name: use the name you gave it.

| Command | What it does |
| ------- | ------------ |
| `help` | Describe the bot. |
| `list-commands` | List these commands. |
| `account-info` | Show your account's ID, company and default currency. |
| `list-sources` | List your sources, with their IDs. |
| `list-plans <source_id>` | List a source's plans. |
| `list-customers <source_id>` | List a source's customers. |
| `list-subscriptions <source_id>` | List a source's subscriptions. |
| `create-plan <source_id> <oid> <name> <currency> <amount> <interval> <interval_count>` | Create a plan in a source. |

### Example

```
@baremetrics account-info
```

The bot replies:

```
Your account information:
Id: 376418
Company: NA
Default Currency: United States Dollar
```

## Notes

* If a command needs a source ID and you leave it out, the bot replies
  `Missing Params.`; for anything it doesn't know, it replies
  `Invalid Command.`
* `create-plan` takes exactly seven values, in the order shown, which the
  bot passes to the Baremetrics API as they are.

## Adding a command

Add the command and its description to `self.commands` and
`self.descriptions` in `baremetrics.py`, so that `list-commands` shows it,
and update `test_list_commands_command` in `test_baremetrics.py`.

## Links

* [Baremetrics API reference](https://developers.baremetrics.com/reference)
