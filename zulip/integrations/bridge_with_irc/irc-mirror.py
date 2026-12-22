#!/usr/bin/env python3
#
# EXPERIMENTAL
# IRC <=> Zulip mirroring bot
#

import argparse
import sys
import traceback

import zulip

usage = """%(prog)s --irc-server=ADDRESS --channel=CHANNEL --nick-prefix=NICK [optional args]

Example:

%(prog)s --irc-server=127.0.0.1 --channel='#test' --nick-prefix=username --stream='test' --topic='#mypy'

Specify your Zulip API credentials and server in a ~/.zuliprc file or using the options.
"""

if __name__ == "__main__":
    parser = argparse.ArgumentParser(usage=usage)
    # --provision only installs the dependencies, so it needs no other options.
    provisioning = "--provision" in sys.argv
    required = parser.add_argument_group("Required")
    required.add_argument(
        "--irc-server",
        help="IRC server address",
        metavar="ADDRESS",
        required=not provisioning,
    )
    required.add_argument(
        "--channel",
        help="IRC channel",
        required=not provisioning,
    )
    required.add_argument(
        "--nick-prefix",
        help='IRC nickname ("_zulip" will be appended)',
        metavar="NICK",
        required=not provisioning,
    )
    parser.add_argument(
        "--port",
        help="IRC server port (default: %(default)s)",
        type=int,
        default=6667,
    )
    parser.add_argument(
        "--stream",
        help="Zulip channel (default: %(default)s)",
        default="general",
    )
    parser.add_argument(
        "--topic",
        help="Zulip topic, within the specified Zulip channel (default: %(default)s)",
        default="IRC",
    )
    parser.add_argument(
        "--nickserv-pw",
        help="Password for IRC nickserv",
        metavar="PASS",
        default="",
    )
    parser.add_argument(
        "--sasl-password",
        help="Password for IRC SASL authentication",
        metavar="PASS",
        default=None,
    )

    parser = zulip.add_default_arguments(parser, allow_provisioning=True)

    options = parser.parse_args()
    # Setting the client to irc_mirror is critical for this to work
    options.client = "irc_mirror"
    zulip_client = zulip.init_from_options(options)
    try:
        from irc_mirror_backend import IRCBot
    except ImportError:
        traceback.print_exc()
        print(
            "You have unsatisfied dependencies. Install all missing dependencies with "
            f"{sys.argv[0]} --provision"
        )
        sys.exit(1)

    nickname = options.nick_prefix + "_zulip"
    bot = IRCBot(
        zulip_client,
        options.stream,
        options.topic,
        options.channel,
        nickname,
        options.irc_server,
        options.nickserv_pw,
        options.port,
        sasl_password=options.sasl_password,
    )
    bot.start()
