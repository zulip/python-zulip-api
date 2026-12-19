```
zulip-botserver --config-file <path to botserverrc> --hostname <address> --port <port>
```

Example: `zulip-botserver --config-file ~/botserverrc`

This program loads the bot configurations from the
config file (`botserverrc`, here) and loads the bot modules.
It then starts the server and fetches the requests to the
above loaded modules and returns the success/failure result.

The `--hostname` and `--port` arguments are optional, and default to
127.0.0.1 and 5002 respectively.

The format for a configuration file is:

    [helloworld]
    key=value
    email=helloworld-bot@zulip.com
    site=http://localhost
    token=abcd1234
    bot-config-file=helloworld.conf

Is passed `--use-env-vars` instead of `--config-file`, the
configuration can instead be provided via the `ZULIP_BOTSERVER_CONFIG`
environment variable.  This should be a JSON-formatted dictionary of
bot names to dictionary of their configuration; for example:

    ZULIP_BOTSERVER_CONFIG='{"helloworld":{"email":"helloworld-bot@zulip.com","key":"value","site":"http://localhost","token":"abcd1234"}}' \
      zulip-botserver --use-env-vars

## Running custom bot modules

In addition to built-in bots from `zulip_bots`, Botserver can load custom bot
modules in two ways:

1. **Via `PYTHONPATH` (or current working directory):** Name the bot module
   (e.g., `my_custom_bot` or `my_package.my_bot`) as the section header in
   `botserverrc` or key in `ZULIP_BOTSERVER_CONFIG`, and ensure the directory
   containing it is on `PYTHONPATH` (or run `zulip-botserver` from that
   directory):

       PYTHONPATH=/path/to/bot/dir zulip-botserver --config-file ~/botserverrc

2. **Via a `.py` file path:** Specify the path to the bot's `.py` file as the
   section header in `botserverrc`, key in `ZULIP_BOTSERVER_CONFIG`, or with
   `--bot-name`:

       [/path/to/my_custom_bot.py]
       key=value
       email=custom-bot@zulip.com
       site=http://localhost
       token=abcd1234

       zulip-botserver --config-file ~/zuliprc --bot-name /path/to/my_custom_bot.py
