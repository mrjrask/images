"""Prompt list for the modern weather icon set (one entry per images/WeatherKit name)."""
DAY = {
 "clear": "a bright golden sun with short rounded rays",
 "mostlyClear": "a bright golden sun with one tiny white cloud at its lower edge",
 "partlyCloudy": "a golden sun half hidden behind a fluffy white cloud",
 "mostlyCloudy": "two overlapping fluffy grey-white clouds with a small sliver of golden sun peeking out behind",
 "cloudy": "two overlapping fluffy soft grey clouds",
 "foggy": "a soft grey cloud above three horizontal rounded fog lines",
 "haze": "a pale yellow sun partly covered by three horizontal warm grey rounded bars",
 "smoky": "a dim orange sun partly covered by thick rounded dark grey smoke plumes",
 "blowingDust": "a sandy tan dust cloud with three bold curved brown wind lines sweeping across it",
 "breezy": "three flowing curved light blue wind lines",
 "windy": "three bold curved blue wind lines with curled ends",
 "drizzle": "a white cloud with a few small light blue droplets falling",
 "rain": "a grey cloud with several slanted blue raindrops falling",
 "heavyRain": "a dark grey cloud with many dense slanted blue rain streaks",
 "sunShowers": "a golden sun behind a white cloud with a few blue raindrops falling",
 "freezingDrizzle": "a white cloud with small icy light blue droplets and tiny ice crystals",
 "freezingRain": "a grey cloud with a row of light blue icicles hanging from its bottom edge and blue raindrops falling",
 "sleet": "a grey cloud with falling blue raindrops mixed with small white ice pellets",
 "hail": "a dark grey cloud with several large round white hailstones falling",
 "flurries": "a white cloud with three medium light blue and white snowflakes falling",
 "sunFlurries": "a golden sun behind a white cloud with three medium light blue and white snowflakes falling",
 "snow": "a grey cloud with five large light blue and white snowflakes falling",
 "heavySnow": "a grey cloud with many large white snowflakes falling",
 "blowingSnow": "three bold curved light blue wind lines with light blue and white snowflakes blowing sideways",
 "blizzard": "a dark grey cloud with many snowflakes driven sideways by bold curved light blue wind lines",
 "wintryMix": "a grey cloud with alternating blue raindrops and white snowflakes falling",
 "frigid": "a blue thermometer with a low reading next to a white snowflake",
 "hot": "a red thermometer with a high reading next to a golden sun",
 "isolatedThunderstorms": "a white cloud with one small yellow lightning bolt and a sliver of golden sun",
 "scatteredThunderstorms": "a golden sun behind a grey cloud with a yellow lightning bolt and a few raindrops",
 "thunderstorms": "a dark grey cloud with a bright yellow lightning bolt and blue raindrops",
 "strongStorms": "a very dark storm cloud with two bright yellow lightning bolts and heavy rain",
 "tornado": "a grey swirling tornado funnel",
 "tropicalStorm": "a blue and white swirling tropical storm spiral with rain",
 "hurricane": "a bold red and white hurricane spiral symbol",
}
NIGHT_SWAP = {
 "golden sun": "pale cream crescent moon",
 "sun ": "crescent moon ",
}
NO_NIGHT = {"hurricane", "tornado", "tropicalStorm"}

STYLE = ("A modern minimal weather app icon of {subject}. Clean flat vector illustration with subtle soft "
         "gradients, rounded friendly shapes, crisp edges, centered with generous padding, "
         "single isolated symbol, no text, no border, no frame, no tile, no shadow, "
         "on a plain solid flat magenta (#FF00FF) background.")

def night(subject: str) -> str:
    s = subject
    if "sun" not in s:
        return s + ", with a small pale cream crescent moon and two tiny stars"
    for a, b in NIGHT_SWAP.items():
        s = s.replace(a, b)
    return s.replace("golden ", "").replace("sun", "crescent moon") + " and two tiny stars"

NIGHT_OVERRIDE = {
 "clear": "a pale cream crescent moon with three tiny twinkling stars",
 "mostlyClear": "a pale cream crescent moon with one tiny white cloud at its lower edge and two tiny stars",
 "haze": "a pale yellow crescent moon partly covered by three horizontal warm grey rounded bars",
 "smoky": "a pale yellow crescent moon partly covered by thick rounded dark grey smoke plumes",
 "hot": "a red thermometer with a high reading next to a pale cream crescent moon",
 "frigid": "a blue thermometer with a low reading next to a white snowflake and a small crescent moon",
}

def all_prompts():
    out = {}
    for name, subj in DAY.items():
        out[name] = STYLE.format(subject=subj)
        if name not in NO_NIGHT:
            out[name + "_night"] = STYLE.format(subject=NIGHT_OVERRIDE.get(name) or night(subj))
    return out

if __name__ == "__main__":
    p = all_prompts()
    print(len(p))
    for k in ["clear_night", "hot_night", "rain_night", "partlyCloudy_night"]:
        print(k, "->", p[k][:160])
