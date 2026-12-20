# Weather bot

The Weather bot replies with the current weather in a city, from
[OpenWeatherMap](https://openweathermap.org/): the temperature in
Fahrenheit and Celsius, and a short description.

## Setup

1. Sign up at OpenWeatherMap, and copy an API key from your
   [API keys](https://home.openweathermap.org/api_keys) page.
2. Save it in a file named `weather.conf`:

    ```
    [weather]
    key = <your API key>
    ```

3. Run the bot as described in
   [Running a bot](https://zulip.com/help/running-bots#running-a-bot),
   passing that file with `--bot-config-file`:

    ```
    zulip-run-bot weather --config-file ~/path/to/zuliprc --bot-config-file ~/path/to/weather.conf
    ```

When it starts, the bot checks the key with OpenWeatherMap, and quits if
OpenWeatherMap rejects it.

## Usage

Start your message with a mention of the bot, followed by the city:

```
@weather <city>
```

`weather` stands for the bot's name: use the name you gave it.

To pick between cities with the same name, add a state or country after a
comma, as in `Portland, ME` or `Portland, AU`.

### Examples

| Message | Reply |
| ------- | ----- |
| `@weather New York` | Weather in New York, US:<br>71.33 F / 21.85 C<br>Mist |
| `@weather New Delhi, India` | Weather in New Delhi, IN:<br>80.33 F / 26.85 C<br>Mist |

## Notes

* OpenWeatherMap picks the place that best matches what you send, so a
  country's name, or a misspelled one, may still get the weather in some
  city: check the city and country in the reply. When nothing matches, the
  bot replies "Sorry, city not found".
* Temperatures are rounded down to a whole kelvin before they're
  converted, so they can be up to 1 °C (1.8 °F) too low.
* Send `help`, or mention the bot with nothing after it, to get a short
  description of the format.
