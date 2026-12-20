import logging
from typing import Dict, Union

import requests
from requests.exceptions import ConnectionError, HTTPError

from zulip_bots.custom_exceptions import ConfigValidationError
from zulip_bots.lib import AbstractBotHandler

GIPHY_TRANSLATE_API = "http://api.giphy.com/v1/gifs/translate"
GIPHY_RANDOM_API = "http://api.giphy.com/v1/gifs/random"


class GiphyHandler:
    """
    This plugin posts a GIF in response to the keywords provided by the user.
    Images are provided by Giphy, through the public API.
    The bot looks for messages starting with @mention of the bot
    and responds with a message with the GIF based on provided keywords.
    It also responds to private messages.
    """

    def usage(self) -> str:
        return """
            This plugin allows users to post GIFs provided by Giphy.
            Users should preface keywords with the Giphy-bot @mention.
            The bot responds also to private messages.
            """

    @staticmethod
    def validate_config(config_info: Dict[str, str]) -> None:
        query = {"s": "Hello", "api_key": config_info["key"]}
        try:
            data = requests.get(GIPHY_TRANSLATE_API, params=query)
            data.raise_for_status()
        except ConnectionError as e:
            raise ConfigValidationError(str(e)) from e
        except HTTPError as e:
            error_message = str(e)
            if data.status_code == 403:
                error_message += (
                    "This is likely due to an invalid key.\n"
                    "To set an API key, follow the instructions at "
                    "https://github.com/zulip/python-zulip-api/blob/main/zulip_bots/zulip_bots/bots/giphy/doc.md"
                )
            raise ConfigValidationError(error_message) from e

    def initialize(self, bot_handler: AbstractBotHandler) -> None:
        self.config_info = bot_handler.get_config_info("giphy")

    def handle_message(self, message: Dict[str, str], bot_handler: AbstractBotHandler) -> None:
        bot_response = get_bot_giphy_response(message, bot_handler, self.config_info)
        bot_handler.send_reply(message, bot_response)


class GiphyNoResultError(Exception):
    pass


def get_url_gif_giphy(keyword: str, api_key: str) -> Union[int, str]:
    # Return a URL for a Giphy GIF based on keywords given.
    # In case of error, e.g. failure to fetch a GIF URL, it will
    # return a number.
    query = {"api_key": api_key}
    if len(keyword) > 0:
        query["s"] = keyword
        url = GIPHY_TRANSLATE_API
    else:
        url = GIPHY_RANDOM_API

    try:
        data = requests.get(url, params=query)
    except requests.exceptions.ConnectionError:  # Usually triggered by bad connection.
        logging.exception("Bad connection")
        raise
    data.raise_for_status()

    try:
        gif_url = data.json()["data"]["images"]["original"]["url"]
    except (TypeError, KeyError) as e:  # Usually triggered by no result in Giphy.
        raise GiphyNoResultError from e
    return gif_url


def get_bot_giphy_response(
    message: Dict[str, str], bot_handler: AbstractBotHandler, config_info: Dict[str, str]
) -> str:
    # Each exception has a specific reply should "gif_url" return a number.
    # The bot will post the appropriate message for the error.
    keyword = message["content"]
    try:
        gif_url = get_url_gif_giphy(keyword, config_info["key"])
    except requests.exceptions.ConnectionError:
        return (
            "Uh oh, sorry :slightly_frowning_face:, I "
            "cannot process your request right now. But, "
            "let's try again later! :grin:"
        )
    except GiphyNoResultError:
        return f'Sorry, I don\'t have a GIF for "{keyword}"! :astonished:'
    return (
        f"[Click to enlarge]({gif_url})"
        "[](/static/images/interactive-bot/giphy/powered-by-giphy.png)"
    )


handler_class = GiphyHandler
