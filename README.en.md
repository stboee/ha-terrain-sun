# Terrain Sun

[Les denne veiledningen på norsk](README.md)

See when the Sun clears the terrain around you. Terrain Sun provides direct-sun entities and three dashboard cards. All calculations run locally in Home Assistant.

## Install in Home Assistant

Requires Home Assistant **2026.11.2** or later.

1. Open **Settings → Marketplace → Add from link**. Connect to GitHub if Home Assistant asks you to.
2. Enter `https://github.com/stboee/ha-terrain-sun` and install **Terrain Sun**.
3. Add **Terrain Sun** under **Settings → Devices & services**. Choose a profile name and upload a [PeakFinder ZIP export or horizon file](#horizon-file).
4. Reload the Home Assistant tab after setup. Edit the dashboard, open **Add card**, and search for **Terrain Sun**.

To try the cards, use the [example profile from Øyer, Norway](examples/horizon.txt), which uses angle data from PeakFinder. The example uses the location set in Home Assistant.

Marketplace downloads updates from GitHub Releases. Restart Home Assistant when prompted. The integration keeps your terrain profiles when you update.

## Terrain profiles

Go to **Settings → Devices & services → Terrain Sun → Reconfigure** to add a named profile, rename one, update its horizon file, or remove it.

- **Choose default profile** sets the profile shown by cards set to **Follow default profile**. You can also use the **Default profile for cards** entity (`select.terrain_sun_default_profile`). Find it under **Settings → Devices & services → Entities**, or add it to an **Entities** card.
- **Profile** and **Compare with** apply to the open card. To set starting values, use the visual card editor or enter profile IDs in YAML as `profile` and `compare_profile`.
- Each profile has its own device with sensors for the Sun, Moon, and terrain shade. A profile named Home can have entities such as `binary_sensor.terrain_sun_home_direct_sun` and `sensor.terrain_sun_home_direct_duration`. Renaming the profile keeps those IDs.

When upgrading from a version that supported one profile, Terrain Sun names the existing profile **Home**, or **Hjemme** if Home Assistant is set to Norwegian. Sensors receive profile-specific entity IDs. Update any references to the old IDs in automations and dashboards.

### Horizon file

#### Download from PeakFinder

1. Open [PeakFinder](https://www.peakfinder.com/) and select the viewpoint where you want to calculate the horizon.
2. Choose **Export → Horizon for Stellarium** and download the ZIP package.
3. Upload the whole ZIP to Terrain Sun. For an existing profile, choose **Edit profile / import terrain data** and select the profile. Review the counts for horizon points, peaks and panorama tiles before saving.
4. Open **Local horizon**. **Show peaks** and **Show panorama** appear when the profile has the corresponding data. Select a peak marker to see its name and angles. The panorama uses the calibration from `landscape.ini`. Comparison uses a separate chart for each profile when the panorama is enabled.

You can also upload `horizon.txt` on its own or add labels to an existing profile with a single `gazetteer.*.utf8` file. Use **Add profile** for a different viewpoint. The viewpoint's elevation above sea level can be recorded in the profile.

#### Export a profile

Choose **Reconfigure → Export profile as ZIP**, select a profile, then select **Download the profile as ZIP**. The archive contains `horizon.txt`, `profile.json` and any peak labels in `gazetteer.utf8`. Profiles with a panorama also include the PNG tiles and `landscape.ini` with the calibrated angles and attribution.

Upload the ZIP directly with **Add profile** or **Edit profile / import terrain data**. When adding a profile, leave the name blank to use the name from the ZIP. You can change the name on the confirmation screen. When importing into an existing profile, the ZIP replaces all terrain data and the viewpoint elevation. The export records the effective coordinates even if they originally came from Home Assistant.

Choose **Reconfigure → Export horizon file**, select a profile, then select **Download horizon.txt**. The file contains the angles used by the calculation, the viewpoint coordinates and any elevation entered for the profile.

#### Create your own `horizon.txt`

Save the file as plain UTF-8 text. Write the **azimuth first and the horizon elevation angle second**, both in degrees. Use one line per measurement, spaces or a tab between the numbers, and a decimal point. `#` starts a comment.

```text
# Azimuth  Elevation
0          8.0
90         3.5
180       12.0
270        5.0
```

- Azimuth runs clockwise from north (`0°`) via east (`90°`) and south (`180°`) to west (`270°`). `360°` is also north. If you include both `0°` and `360°`, use the same elevation angle for both.
- Elevation ranges from `−90°` to `90°`. `0°` is horizontal, and negative angles are below horizontal.
- Include at least three distinct directions, with less than `180°` between adjacent directions, including across north. Terrain Sun interpolates linearly between points.

Terrain Sun uses the viewpoint's coordinates if they appear on a comment line, for example `# 61.27 N, 10.41 E`. Without coordinates, the integration uses the location set in Home Assistant. All profiles use the Home Assistant time zone.

## Cards

| Card | What it shows | YAML type |
|---|---|---|
| **Sun and moon today** | Day timeline, periods of direct sun, daylight duration, terrain shade, light phases, and moon conditions for the selected date. The card opens on today's date with the current solar status and next transition. | `custom:terrain-sun-today` |
| **Local horizon** | Terrain profile, Sun and Moon paths, and angles. Choose **Detail**, **360°**, **Sun path**, or **Moon path**. | `custom:terrain-sun-horizon` |
| **Solar year** | Annual chart by clock time or duration, annual totals, upcoming solstices and equinoxes, the next date with a similar amount of direct sun, and evening sun at a selected time. | `custom:terrain-sun-year` |

Each card has a **Language** setting in its editor. **Auto** (`language: auto`) is the default. It uses Norwegian when your Home Assistant language is Norwegian and English otherwise. Choose **English** (`language: en`) or **Norwegian** (`language: nb`) to override the language per card. Integration menus and entity names follow the Home Assistant language.

**Compare with** uses the same date or year for both profiles. **Sun and moon today** shows two timelines against the same clock and the difference in direct-sun time. In **Detail** and **360°**, **Local horizon** overlays both terrain lines and shows the Sun's path for the main profile. **Sun path** and **Moon path** use two panels with identical axes. **Solar year** plots daily direct-sun duration for both profiles and compares their annual totals. On narrow cards, the profile values stack within each row.

**Sun and moon today** compares direct-sun duration with the day before, the day after, and the dates exactly seven days before and after the selected date. **Moon conditions** always displays the dates and local times of the next full moon and new moon after the selected calendar day. For dates other than today, it also shows the lunar phase and illuminated fraction at local noon, the periods above terrain, and the time of any full moon or new moon on that date. When comparing profiles, lunar periods are shown for both profiles.

**Moon conditions** also shows the Earth–Moon centre-to-centre distance, apparent diameter and relative brightness for every date. Today's values use the current time. Other dates use local noon. Diameter and brightness are compared with a reference distance of 384,400 km. The brightness value describes the effect of distance at the same lunar phase.

A full moon is labelled **Supermoon** when the distance is within the closest tenth of the range between the surrounding perigee and apogee. Its row shows the values at the instant of full moon and the time of closest approach. **Local horizon** shows the periods above terrain outside daylight, from local noon on the selected date to noon the next day, for the evening before and the evening of a supermoon. [Timeanddate definition](https://www.timeanddate.com/astronomy/moon/super-full-moon.html)

**Next day with this much sun** compares the selected day's direct-sun duration with the dates after the next solstice. It shows the date closest to the first return to roughly the same duration. If there is zero direct sun on the selected date, it shows the first upcoming day with direct sun within a year.

**Annual totals** cover the selected calendar year. Potential direct sun assumes clear skies. The terrain shade share is the time the terrain blocks the Sun divided by the time its upper limb is above a clear 0° horizon. Both calculations use the same refraction model. The chart marks the year's solstices and equinoxes. The countdown counts local calendar days from today to the next occurrence of each event. Astronomy Engine calculates the dates, which are displayed in the Home Assistant time zone.

You can also add cards using the YAML types in the table. Reload your Home Assistant tab after updating. The integration registers the card file automatically, including when you manage dashboard resources in YAML. You can keep an existing YAML entry for `/terrain_sun/terrain-sun.js` with `type: module`.

### Local horizon settings

| View | Chart extent |
|---|---|
| **Detail** | Terrain and the Sun's path around its highest point. |
| **360°** | Terrain and the Sun's path around the entire compass. The vertical axis fits the terrain and the Sun's highest point. |
| **Sun path** | The full path for the selected day, including the portion below the terrain. Both axes fit the path and the terrain visible in the chart. |
| **Moon path** | The Sun's path for the selected day and a continuous purple Moon path between two crossings of north. |

The Sun's path runs from one local midnight to the next. For today's date, **Moon path** shows the Moon's current circuit. For other dates, it shows the circuit that includes the start of the day. The curve can use positions from neighbouring days to cover the entire compass. An open ring shows the Moon's position at midnight on the plotted curve. Hover over the ring for the date and time. When the Moon's path covers only part of the compass, the chart shows its path for the selected day.

**Show twilight** is available in all four views. It draws the bands within the chart's existing elevation range. The axes and paths keep their scale and position when you toggle it. The Sun's path shows the centre of the solar disc. Direct-sun periods are calculated using the upper limb.

| Setting | YAML key | Default and behaviour |
|---|---|---|
| Chart height | `graph_height` | Tall (`tall`). Compact (`compact`) and Normal (`normal`) are also available. |
| Lower and upper elevation limits | `min_elevation`, `max_elevation` | Apply in **Detail** and **360°**. Leave blank for automatic scaling. Set both limits to compare dates at the same scale. |
| Initial view | `horizon_view` | Detail (`area`). The other options are 360° (`circle`), Sun path (`sun`), and Moon path (`moon`). Older cards with `fixed_sun: true` or `center_sun: true` open in **Sun path** when `horizon_view` is unset. |
| Show twilight | `show_twilight` | Off when the card opens. The bands use the same astronomical thresholds and colours as **Solar year**. |
| Show the Moon | `show_moon` | Off. Adds a marker for the Moon's current position on today's date when that position falls within the chart. **Moon path** is available independently of this setting. [Astronomy Engine](https://pypi.org/project/astronomy-engine/) calculates the lunar positions locally. |

When you view one profile with **Show the moon** or **Moon path**, today's view shows the Sun and Moon side by side. **Terrain elevation** is the angle to the terrain horizon at the azimuth in that column. **Above terrain now** indicates whether the upper limb reaches above the terrain in that direction.

For today's date, **Moon conditions** shows the illuminated fraction of the lunar disc, whether the Moon is waxing or waning and rising or setting, and when its upper limb is above the terrain. If a new or full moon occurs today, the card shows the time of the event.

### Screenshots

These Norwegian cards show the [example profile from Øyer](examples/horizon.txt) on 22 December 2026 at 11:00 local time. Solar year compares it with a test horizon of 15° in every direction at the same location.

#### Sun and moon today

<img src="docs/images/sol-i-dag.webp" width="600" alt="Direct sun, changes since the solstice and the next supermoon in Øyer">

#### Local horizon

<img src="docs/images/lokal-horisont.webp" width="600" alt="Height of the Sun and Moon above the terrain in Øyer">

#### Solar year

<img src="docs/images/solaret.webp" width="600" alt="Solar year with two daily direct-sun curves and annual totals for both profiles">

## Entities and calculations

### Shared astronomy

**Terrain Sun – Astronomy** provides one set of entities for the installation. The event instants are shared. Season names on this device follow the Home Assistant hemisphere. Cards use each profile's hemisphere. All dates use the Home Assistant time zone.

| Shared entities with prefix `sensor.terrain_sun_` | Value |
|---|---|
| `next_spring_equinox`, `next_summer_solstice`, `next_autumn_equinox`, `next_winter_solstice` | Next equinoxes and solstices with times |
| `next_full_moon`, `next_new_moon`, `next_supermoon` | Next full moon, new moon and supermoon |
| `next_perigee`, `next_apogee` | Next nearest and farthest approach of the Moon |
| `moon_distance`, `moon_diameter` | Distance in km and apparent diameter in arcminutes |
| `moon_illumination`, `moon_brightness` | Illuminated percentage and percentage change in brightness at equal phase relative to 384,400 km |

Timestamps advance when each event occurs. `binary_sensor.terrain_sun_supermoon_today` stays on for the whole local supermoon date. The shared lunar metrics update every 15 minutes and at events.

### Direct sun and events per profile

For a profile with ID `home`, the default prefix is `sensor.terrain_sun_home_`. Use your actual entity IDs if you have renamed them.

| Suffix | Value |
|---|---|
| `solar_clearance`, `moon_clearance` | Upper limb minus terrain elevation along the same bearing in degrees. A negative value means the entire disc is hidden. |
| `first_direct_sun`, `last_direct_sun` | Start of the first and end of the last direct-sun period within today's bounds. Unknown on sunless days. |
| `sun_period_count`, `remaining_direct_duration` | Number of daily periods and remaining minutes of direct sun, excluding gaps |
| `terrain_shade_percent` | Percentage of possible sunshine with a clear horizon blocked by terrain. Unknown if the denominator is zero. |
| `direct_change`, `direct_since_solstice`, `daylight_since_solstice` | Change in direct sun since yesterday, direct sun since the last solstice and daylight since the last solstice, in minutes |
| `today_events`, `next_events` | Today's events and all events on the next distinct event date |
| `next_event_date`, `days_to_next_event` | Next event date and local calendar days until then |
| `sunless_days` | Number of days without direct sun in the calendar year |

`binary_sensor.terrain_sun_home_sunless_today` covers the entire day. It can be off even if the terrain is currently blocking the Sun.

**Sun and moon today** compares the selected date with the most recent solstice date, including that day. Changes in first and last sun use local clock time. A dash means a time is missing. Remaining direct sun is live for today.

**Solar year** shows today's events and the next events below the graph. They follow today's date even when exploring another year. Annual totals and local milestones refer to the selected year. All four sections start open. Click each heading to toggle it. The card remembers the choice during date and profile changes while open. Select an equinox or solstice line to see the time for that year.

You can enable individual date sensors for each profile in **Settings → Devices & services → Entities**. These ten are disabled by default.

| Events | Suffixes and event codes |
|---|---|
| Least and most direct sun | `shortest_sun`, `longest_sun` |
| Earliest and latest start of direct sun | `earliest_first_sun`, `latest_first_sun` |
| Earliest and latest end of direct sun | `earliest_last_sun`, `latest_last_sun` |
| Largest change from the previous day | `largest_gain`, `largest_loss` |
| Last and first sunny days surrounding a sunless period | `last_before_winter`, `first_after_winter` |

Ties use the first occurrence. A continuous sunless period gives at most one minimum-duration event, at its start. If there are multiple gaps, the longest ones take priority for each boundary in the year. A period continuing past midnight does not create an extra sunrise. Missing events have no date.

**Automations** can read the `event_types` list independently of the display language. The `events` attribute includes codes, dates and optional times in Unix seconds. The lists also include `spring_equinox`, `summer_solstice`, `autumn_equinox` and `winter_solstice`. This condition detects the day the Sun returns.

```jinja
{{ 'first_after_winter' in (state_attr('sensor.terrain_sun_home_today_events', 'event_types') or []) }}
```

### Calculation and storage

Local positions update roughly once a minute and at calculated transitions. Daily values roll over at local midnight. Annual calculations run in the background, one profile at a time. Up to three years per profile persist locally across restarts. The horizon, coordinates, time zone and model version determine whether stored results can be reused. Annual values and distant transitions can be unknown while calculations are in progress.

- The entities use the profile's viewpoint and the current local date in Home Assistant, even when a card displays another date or profile. Daily durations cover the entire local calendar day.
- **Direct sun** is on when the apparent upper solar limb clears the terrain. **Next direct sun transition** gives the timestamp of the next change within the search window.
- **Next start of direct sun** and **Next end of direct sun** give the first upcoming transition in each direction as timestamp sensors. Use them directly in time triggers. [Home Assistant time triggers](https://www.home-assistant.io/triggers/time/)
- **Daylight in terrain shade now** is on during daylight with a clear horizon when terrain blocks the Sun. **Daylight in terrain shade today** totals these periods in minutes.
- **Moon above terrain now** follows the upper lunar limb. **Next Moon crossing above terrain** and **Next Moon crossing below terrain** give separate timestamps. **Moon duration above terrain today** totals the periods in minutes.
- The search for Sun and Moon crossings starts with today and tomorrow. When needed, it extends up to 366 days ahead. Solar crossings reuse annual results. Lunar crossings are calculated one day at a time and stored for reuse. An interval that continues across midnight is treated as one period. A transition outside the calculated time range is shown as **Unknown**.
- Sensors report today's direct-sun duration and daylight duration with a clear horizon in minutes, along with the Sun's geometric elevation, azimuth, and the terrain elevation in the Sun's direction. Live readings update roughly once per minute.
- Terrain angles are interpolated linearly around the compass. Solar position follows the NOAA/Meeus model. Direct sun uses the apparent upper limb with standard refraction and a solar radius of 0.26667°. Standard sunrise and sunset use a geometric solar elevation of −0.833°. Twilight thresholds are −6°, −12°, and −18°.
- The model looks for crossings at one-minute intervals and refines crossing times to the nearest second. Short intervals can occur between the samples. Total direct-sun duration sums all visible periods in a day. Times are displayed locally, and durations use elapsed time.
- Calculations describe terrain shade at the viewpoint. Permanent obstacles are included to the extent that they appear in the terrain profile. Observed sunshine also depends on cloud cover and local obstacles.

The solar calculation is based on the [NOAA Solar Calculator](https://gml.noaa.gov/grad/solcalc/calcdetails.html). Use a horizon profile for the viewpoint you want to model.

## Release notes

Add user-facing notes in `docs/releases/v<VERSION>.md` when updating `version` in the manifest. The release workflow uses the same text for the Git tag and the GitHub release. [Published releases](https://github.com/stboee/ha-terrain-sun/releases)
