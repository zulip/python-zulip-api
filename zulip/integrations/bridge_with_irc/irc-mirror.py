#!/usr/bin/env python3
#
# EXPERIMENTAL
# IRC <=> Zulip mirroring bot
#

import argparse
import sys
import traceback

import zulip


class WideFormatter(argparse.HelpFormatter):
    def __init__(self, prog: str):
        super().__init__(prog, max_help_position=80)


usage = """%(prog)s --irc-server=ADDRESS --channel=CHANNEL --nick-prefix=NICK [optional args]

Examples:
  %(prog)s --irc-server=127.0.0.1 --channel='#test' --nick-prefix=username --stream='test' --topic='#mypy'
  %(prog)s --irc-server=127.0.0.1 --irc-channel='#test' --nick-prefix=username --zulip-channel='test' --zulip-topic='#mypy'

Specify your Zulip API credentials and server in a ~/.zuliprc file or using the options.
"""

if __name__ == "__main__":
    parser = argparse.ArgumentParser(usage=usage, formatter_class=WideFormatter)
    required = parser.add_argument_group("Required")
    required.add_argument(
        "--irc-server",
        help="IRC server address",
        metavar="ADDRESS",
        required=True,
    )
    required.add_argument(
        "--irc-channel",
        "--channel",
        help="IRC channel",
        dest="channel",
        metavar="CHANNEL",
        required=True,
    )
    required.add_argument(
        "--nick-prefix",
        help='IRC nickname ("_zulip" will be appended)',
        metavar="NICK",
        required=True,
    )
    parser.add_argument(
        "--irc-port",
        "--port",
        help="IRC server port (default: 6667)",
        dest="port",
        default=6667,
    )
    parser.add_argument(
        "--zulip-channel",
        "--stream",
        help="Zulip server channel (default: general)",
        dest="stream",
        default="general",
    )
    parser.add_argument(
        "--zulip-topic",
        "--topic",
        help="Zulip server topic, in channel (default: IRC)",
        dest="topic",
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
