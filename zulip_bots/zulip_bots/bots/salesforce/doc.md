# Salesforce bot

The Salesforce bot finds accounts, contacts and opportunities in your
Salesforce organization, and shows the details of Salesforce records whose
links you send it.

## Setup

1. Create a Salesforce user for the bot. Anyone who can message the bot can
   look up records this user can read, so give it access only to the
   records the bot should show.
2. Get that user's security token, as described in
   [Reset your security token](https://help.salesforce.com/s/articleView?id=sf.user_security_token.htm&type=5).
3. Save the user's details in a file named `salesforce.conf`:

    ```
    [salesforce]
    username = <username>
    password = <password>
    security_token = <security token>
    ```

4. Install the library the bot uses:

    ```
    pip install simple-salesforce
    ```

5. Run the bot as described in
   [Running a bot](https://zulip.com/help/running-bots#running-a-bot),
   passing that file with `--bot-config-file`:

    ```
    zulip-run-bot salesforce --config-file ~/path/to/zuliprc --bot-config-file ~/path/to/salesforce.conf
    ```

When it starts, the bot logs in at `login.salesforce.com`, and quits if
Salesforce rejects the login.

## Usage

Start your message with a mention of the bot, followed by a command:

```
@salesforce <command>
```

`salesforce` stands for the bot's name: use the name you gave it.

| Command | What it does |
| ------- | ------------ |
| `find account <name>` | List accounts whose name contains `<name>`. |
| `find contact <name>` | List contacts whose name contains `<name>`. |
| `find opportunity <name>` | List opportunities whose name contains `<name>`. |
| `find top opportunities <number>` | List the `<number>` open opportunities with the largest amounts, largest first. |
| A link to a Salesforce record | Show the record's details. |
| `help` | List the commands and the object types the bot supports. |

`search` works in place of `find`.

After the name, you can add:

* `-limit <number>` to change how many records the bot lists (5 by
  default). For `find top opportunities`, the number after the command
  does this.
* `-show` to show each record's details, not just its name.

### Examples

```
@salesforce find opportunity united -show
```

The bot replies with up to five opportunities whose names contain
"united". Each one's name links to it in Salesforce, and below it are its
Amount, Probability, StageName and CloseDate.

```
@salesforce find top opportunities 3
```

The bot replies with the three largest open opportunities, numbered, with
each one's Amount.

When exactly one record matches, the bot always shows its details. When
none does, it replies "No records found."

## Notes

* For a link, the bot reads the record's 18-character ID from the link,
  and looks for it among accounts, contacts and opportunities. The message
  must start with the link.
* The details shown for each object type are:
  * Account: Phone, BillingStreet, BillingCity, BillingState
  * Contact: Phone, MobilePhone, Email
  * Opportunity: Amount, Probability, StageName, CloseDate

## Adding commands and object types

Commands and object types are defined in `utils.py`, in the `commands`
list and the `object_types` dictionary. To support another object type,
such as `Event`, add it to both. To show the details of links to it, only
the object type is needed.

To write queries, see Salesforce's
[SOQL and SOSL reference](https://developer.salesforce.com/docs/atlas.en-us.soql_sosl.meta/soql_sosl/sforce_api_calls_soql_sosl_intro.htm);
for callbacks, see the
[simple-salesforce documentation](https://pypi.org/project/simple-salesforce/).

### Commands

Each command is a dictionary with these keys:

| Key | Required | Type | Description | Default |
| --- | -------- | ---- | ----------- | ------- |
| `commands` | Yes | `list[str]` | The phrases a message can start with to run the command. | |
| `object` | Yes, unless there's a `callback` | `str` | The key of an entry in `object_types`. | |
| `description` | For `help` | `str` | What the command does. | |
| `template` | For `help` | `str` | How to use the command, such as `find contact <name>`; also used in the reply to the command with nothing after it. | |
| `query` | No | `str` | The SOQL query (see below). | `SELECT {} FROM {} WHERE Name LIKE '%{}%' LIMIT {}` |
| `rank_output` | No | `bool` | Number the records in the reply. | `False` |
| `force_keys` | No | `list[str]` | Fields to show for every record, even without `-show`. | `[]` |
| `exclude_keys` | No | `list[str]` | Fields never to show. | `[]` |
| `show_all_keys` | No | `bool` | Show every record's details, as `-show` does. | `False` |
| `callback` | No | callable | A function to handle the command instead of a query. | |

The query is filled in with four values, in order: the object type's
`fields`, its `table`, the text after the command, and the limit. A query
can use fewer, as long as it uses them in that order: the `find top
opportunities` query uses the text after the command as its limit.

A callback is called with the text after the command (`args: str`), the
Salesforce client (`sf: simple_salesforce.Salesforce`) and the command's
dictionary (`command: Dict[str, Any]`), and returns the reply.

### Object types

Each object type is a dictionary with these keys:

| Key | Description |
| --- | ----------- |
| `fields` | The fields to fetch, separated by commas. They must include `Id` and `Name`, which the bot uses for the link rather than showing them as fields. |
| `table` | The object's API name, as shown in Salesforce's Object Manager. |
