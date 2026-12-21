/* Terrain Sun dashboard cards. Chart geometry is based on the server model. */
const TYPES = {
  "terrain-sun-today": ["Sol og måne i dag", "Sun and moon today"],
  "terrain-sun-horizon": ["Lokal horisont", "Local horizon"],
  "terrain-sun-year": ["Solåret", "Solar year"],
};
const WORDS = {
  no: {
    title: "Tittel", graphHeight: "Grafhøyde", compact: "Kompakt", normal: "Normal", tall: "Høy",
    language: "Språk", norwegian: "Norsk", followHomeAssistant: "Auto (følg Home Assistant)",
    profileChoice: "Profil", compareProfile: "Sammenlign med", followDefault: "Følg standardprofil", noComparison: "Ingen",
    directDifference: "Forskjell i direkte soltid", sameDuration: "Samme soltid", transition: "Neste overgang", dailySun: "Direkte sol per dag (timer)",
    minElevation: "Nedre gradgrense", maxElevation: "Øvre gradgrense", autoElevation: "La feltet stå tomt for automatisk skalering.",
    horizonView: "Startvisning", viewMode: "Grafvisning", invalidView: "Velg en gyldig startvisning.",
    moonPath: "Månebane", moonMidnight: "Månen ved midnatt", showTwilight: "Vis skumring", showMoon: "Vis månen", moon: "Månen",
    showPeaks: "Vis topper", showPanorama: "Vis panorama", panoramaFailed: "Kunne ikke laste panoramaet.",
    sunColumn: "sol", moonColumn: "måne", sunAndMoon: "Sol og måne nå", moonDetails: "Måneforhold",
    upperLimb: "Høyde, øvre rand", aboveTerrain: "Over terrenget nå", yes: "Ja", no: "Nei",
    moonPhase: "Månefase nå", moonPhaseAtNoon: "Månefase kl. 12", illuminated: "belyst",
    waxing: "Tiltakende", waning: "Avtakende", moonMovement: "Månens bevegelse", rising: "Stiger", setting: "Synker",
    moonPeriods: "Måneperioder over terrenget", noMoonPeriods: "Ingen", new_moon: "Nymåne", full_moon: "Fullmåne",
    nextNewMoon: "Neste nymåne", nextFullMoon: "Neste fullmåne",
    moonSampleTime: "Beregnet kl.", moonDistance: "Måneavstand", moonDiameter: "Tilsynelatende diameter",
    moonBrightness: "Relativ lysstyrke ved samme fase", moonReference: "Sammenlignet med 384 400 km",
    supermoon: "Supermåne", lunarPerigee: "Nærmest jorda", supermoonNight: "Over terrenget fra kveld til morgen",
    sunCenter: "solsentrum", invalidHeight: "Velg Kompakt, Normal eller Høy.",
    invalidLimits: "Gradgrensene må være mellom −90° og 90°, med nedre grense under øvre grense.",
    direct: "Direkte sol", terrain_shade: "Dagslys i terrengskygge", daylight: "Dagslengde ved fri horisont",
    daylight_phase: "Dagslys", civil: "Borgerlig skumring", nautical: "Nautisk skumring",
    astronomical: "Astronomisk skumring", night: "Natt", golden: "Gyllen time",
    nextSun: "Neste direkte sol", nextShade: "Sola forsvinner",
    shortest_sun: "Korteste direkte soltid",
    longest_sun: "Lengste direkte soltid",
    earliest_first_sun: "Tidligste morgensol",
    latest_first_sun: "Seneste morgensol",
    earliest_last_sun: "Tidligste slutt på kveldssol",
    latest_last_sun: "Seneste slutt på kveldssol",
    largest_gain: "Største økning i soltid",
    largest_loss: "Største reduksjon i soltid",
    last_before_winter: "Siste soldag før solfri periode",
    first_after_winter: "Første soldag etter solfri periode",
    clearance: "Høyde over terreng",
    sinceSolstice: "Siden siste solverv",
    earlier: "tidligere",
    later: "senere",
    firstSun: "Første direkte sol",
    lastSun: "Siste direkte sol",
    remaining: "Gjenstående direkte soltid",
    sunlessDays: "Dager uten direkte sol",
    localEvents: "Lokale merkedager",
    todayEvents: "Dagens hendelser",
    nextEvents: "Neste hendelse",
    none: "Ingen",
    daylightChange: "Endring i dagslengde",
    sunChange: "Endring i direkte soltid",
    noChange: "Ingen overgang funnet",
    searching: "Søker videre …",
    noSun: "Ingen direkte sol", sunNow: "Direkte sol nå", behind: "Sola er under terrenghorisonten",
    periods: "Solperioder", phases: "Lysfaser", fromYesterday: "Endring fra i går", toTomorrow: "Endring til i morgen",
    fromPreviousDay: "Endring fra dagen før", toFollowingDay: "Endring til neste dag",
    lastWeek: "Endring siste 7 dager", nextWeek: "Endring neste 7 dager",
    similarSun: "Neste gang det er så lyst", nextSunDate: "Neste dato med direkte sol", noMatch: "Ingen tilsvarende dato funnet",
    noSunFound: "Ingen dato med direkte sol funnet", lookupFailed: "Kunne ikke beregne datoen",
    yearTotals: "Årssummer", annualSun: "Mulig direkte sol", annualDaylight: "Mulig soltid ved fri horisont",
    seasons: "Neste solverv og jevndøgn", solstices: "Solverv", equinoxes: "Jevndøgn", eveningSun: "Kveldssol",
    spring_equinox: "Vårjevndøgn", summer_solstice: "Sommersolverv", autumn_equinox: "Høstjevndøgn", winter_solstice: "Vintersolverv",
    daySingle: "dag", dayPlural: "dager",
    evening: "Klokkeslett for kveldssol", lastEvening: "Siste dato med direkte sol på dette klokkeslettet",
    elevation: "Øvre solrand", terrain: "Terrenghøyde", bearing: "Azimut", profile: "Terrengprofil",
    sunPath: "Solbane", area: "Utsnitt", circle: "360°", clock: "Klokkeslett", duration: "Varighet",
    year: "År", date: "Dato", graph: "Årsgraf", dayTrack: "Døgnstripe", hour: "t", minute: "min",
    loading: "Beregner …", unavailable: "Data er utilgjengelige. Kontroller at Terrain Sun er satt opp.",
    retry: "Prøv igjen", prev: "Forrige dag", next: "Neste dag", today: "I dag", directions: ["N", "Ø", "S", "V", "N"],
  },
  en: {
    title: "Title", graphHeight: "Chart height", compact: "Compact", normal: "Normal", tall: "Tall",
    language: "Language", norwegian: "Norwegian", followHomeAssistant: "Auto (follow Home Assistant)",
    profileChoice: "Profile", compareProfile: "Compare with", followDefault: "Follow default profile", noComparison: "None",
    directDifference: "Difference in direct sun", sameDuration: "Same duration", transition: "Next transition", dailySun: "Direct sun per day (hours)",
    minElevation: "Lower elevation limit", maxElevation: "Upper elevation limit", autoElevation: "Leave blank for automatic scaling.",
    horizonView: "Initial view", viewMode: "Chart view", invalidView: "Choose a valid initial view.",
    moonPath: "Moon path", moonMidnight: "Moon at midnight", showTwilight: "Show twilight", showMoon: "Show the moon", moon: "Moon",
    showPeaks: "Show peaks", showPanorama: "Show panorama", panoramaFailed: "Could not load the panorama.",
    sunColumn: "sun", moonColumn: "moon", sunAndMoon: "Sun and moon now", moonDetails: "Moon conditions",
    upperLimb: "Upper limb elevation", aboveTerrain: "Above terrain now", yes: "Yes", no: "No",
    moonPhase: "Moon phase now", moonPhaseAtNoon: "Moon phase at noon", illuminated: "illuminated",
    waxing: "Waxing", waning: "Waning", moonMovement: "Moon movement", rising: "Rising", setting: "Setting",
    moonPeriods: "Moon periods above terrain", noMoonPeriods: "None", new_moon: "New moon", full_moon: "Full moon",
    nextNewMoon: "Next new moon", nextFullMoon: "Next full moon",
    moonSampleTime: "Calculated at", moonDistance: "Moon distance", moonDiameter: "Apparent diameter",
    moonBrightness: "Relative brightness at the same phase", moonReference: "Compared with 384,400 km",
    supermoon: "Supermoon", lunarPerigee: "Closest approach", supermoonNight: "Above terrain from evening to morning",
    sunCenter: "solar centre", invalidHeight: "Choose Compact, Normal, or Tall.",
    invalidLimits: "Elevation limits must be between −90° and 90°, with the lower limit below the upper limit.",
    direct: "Direct sun", terrain_shade: "Daylight in terrain shade", daylight: "Daylight duration with a clear horizon",
    daylight_phase: "Daylight", civil: "Civil twilight", nautical: "Nautical twilight",
    astronomical: "Astronomical twilight", night: "Night", golden: "Golden hour",
    nextSun: "Next direct sun", nextShade: "Sun drops below terrain",
    shortest_sun: "Least direct sun",
    longest_sun: "Most direct sun",
    earliest_first_sun: "Earliest first sun",
    latest_first_sun: "Latest first sun",
    earliest_last_sun: "Earliest last sun",
    latest_last_sun: "Latest last sun",
    largest_gain: "Largest gain in direct sun",
    largest_loss: "Largest loss of direct sun",
    last_before_winter: "Last day before a sunless period",
    first_after_winter: "First day after a sunless period",
    clearance: "Height above terrain",
    sinceSolstice: "Since last solstice",
    earlier: "earlier",
    later: "later",
    firstSun: "First direct sun",
    lastSun: "Last direct sun",
    remaining: "Direct sun remaining",
    sunlessDays: "Days without direct sun",
    localEvents: "Local milestones",
    todayEvents: "Today’s events",
    nextEvents: "Next event",
    none: "None",
    daylightChange: "Change in daylight",
    sunChange: "Change in direct sun",
    noChange: "No transition found",
    searching: "Searching further…",
    noSun: "No direct sun", sunNow: "Direct sun now", behind: "Sun is below the terrain horizon",
    periods: "Sun periods", phases: "Light phases", fromYesterday: "Change since yesterday", toTomorrow: "Change by tomorrow",
    fromPreviousDay: "Change from previous day", toFollowingDay: "Change to following day",
    lastWeek: "Change over the past 7 days", nextWeek: "Change over the next 7 days",
    similarSun: "Next day with this much sun", nextSunDate: "Next date with direct sun", noMatch: "No matching date found",
    noSunFound: "No date with direct sun found", lookupFailed: "Could not calculate the date",
    yearTotals: "Annual totals", annualSun: "Potential direct sun", annualDaylight: "Potential sun with a clear horizon",
    seasons: "Upcoming solstices and equinoxes", solstices: "Solstices", equinoxes: "Equinoxes", eveningSun: "Evening sun",
    spring_equinox: "Spring equinox", summer_solstice: "Summer solstice", autumn_equinox: "Autumn equinox", winter_solstice: "Winter solstice",
    daySingle: "day", dayPlural: "days",
    evening: "Evening sun at", lastEvening: "Last date with direct sun at this time",
    elevation: "Upper solar limb", terrain: "Terrain elevation", bearing: "Azimuth", profile: "Terrain profile",
    sunPath: "Sun path", area: "Detail", circle: "360°", clock: "Clock times", duration: "Duration",
    year: "Year", date: "Date", graph: "Annual chart", dayTrack: "Day timeline", hour: "h", minute: "min",
    loading: "Calculating …", unavailable: "Data is unavailable. Check that Terrain Sun is set up.",
    retry: "Retry", prev: "Previous day", next: "Next day", today: "Today", directions: ["N", "E", "S", "W", "N"],
  },
};

const STYLES = /* css */ `
  :host {display:block;min-width:0;container-type:inline-size}
  ha-card {
    --ts-sun:#f5ba4c;--ts-day:#a3cbd5;--ts-civil:#709bab;--ts-nautical:#507382;
    --ts-astronomical:#365260;--ts-night:#223742;--ts-moon:#9664ce;--ts-compare:#bc5265;
    --ts-line:var(--divider-color,#d7dfe3);--ts-muted:var(--secondary-text-color,#56636b);
    --ts-ink:var(--primary-text-color,#243139);--ts-accent:var(--primary-color,#007c8c);
    color:var(--ts-ink);overflow:hidden;
  }
  * {box-sizing:border-box}
  .body {padding:16px 18px 18px}
  header {display:flex;align-items:baseline;justify-content:space-between;flex-wrap:wrap;gap:5px 12px;margin-bottom:12px}
  h2 {margin:0;font-size:1.2rem;font-weight:650;line-height:1.3;letter-spacing:-.01em}
  .date {font-size:.82rem;color:var(--ts-muted)}
  .status {display:flex;align-items:center;gap:8px;font-size:.92rem;font-weight:600;margin:0 0 10px}
  .status span {width:9px;height:9px;border-radius:50%;background:var(--ts-nautical);flex:none}
  .status.sun span {background:var(--ts-sun)}
  dl {margin:9px 0 0}
  .row {display:flex;justify-content:space-between;align-items:baseline;gap:5px 12px;padding:7px 0;border-bottom:1px solid var(--ts-line);font-size:.85rem}
  .row:last-child {border:0}
  .row dt {color:var(--ts-muted)}
  .row dd {margin:0;font-weight:550;text-align:end;font-variant-numeric:tabular-nums}
  details {margin-top:10px;border-top:1px solid var(--ts-line);font-size:.84rem}
  summary {cursor:pointer;padding:10px 0 2px;color:var(--ts-muted)}
  .statusbox {font-size:.9rem;color:var(--ts-muted);min-height:38px;margin:7px 0}
  button, input, select {font:inherit;color:inherit}
  button, input, select {border:1px solid var(--ts-line);border-radius:7px;background:var(--card-background-color,var(--ha-card-background,#fff));padding:5px 9px;min-height:33px}
  button {cursor:pointer}
  button:disabled {opacity:.4;cursor:default}
  button[aria-pressed="true"] {color:var(--ts-accent);border-color:var(--ts-accent);font-weight:625}
  :focus-visible {outline:2px solid var(--ts-accent);outline-offset:2px}
  .controls {display:flex;align-items:center;gap:6px;flex-wrap:wrap;font-size:.82rem;margin:0 0 9px}
  .controls .view-modes {display:flex;flex-wrap:wrap;gap:6px;margin-inline-end:6px;min-width:0}
  .controls .spacer {flex:1}
  .controls label {display:flex;align-items:center;gap:5px}
  .profile-controls {column-gap:12px}
  .profile-controls label, .profile-controls select {min-width:0;max-width:100%}
  .profile-label {font-size:.82rem;color:var(--ts-muted);margin:0 0 8px;overflow-wrap:anywhere}
  .profile-heading {margin:8px 0 2px;font-size:.86rem;font-weight:600;overflow-wrap:anywhere}
  .compare-table {color:var(--ts-ink);width:100%;border-collapse:collapse;margin-top:9px;table-layout:fixed;font-size:.85rem}
  .compare-table th, .compare-table td {padding:7px 5px;text-align:start;vertical-align:top;overflow-wrap:anywhere;border-bottom:1px solid var(--ts-line)}
  .compare-table th:first-child {width:42%;padding-inline-start:0}
  .compare-table thead th {font-weight:650}
  .compare-table th[scope="row"] {font-weight:400;color:var(--ts-muted)}
  .compare-table td {font-weight:550;font-variant-numeric:tabular-nums}
  .compare-label {display:none}
  .year-plot, .horizon-plot {width:100%;height:auto;display:block;overflow:visible}
  .axis {fill:var(--ts-muted);font:13px system-ui,sans-serif}
  .grid {stroke:var(--ts-line);stroke-width:1;vector-effect:non-scaling-stroke}
  .year-plot .hit {touch-action:pan-y;cursor:crosshair;fill:transparent}
  .season-line {stroke:var(--ts-ink);stroke-width:1.1;opacity:.85;filter:drop-shadow(0 0 1px #fff);vector-effect:non-scaling-stroke}
  .season-line.equinox {stroke-dasharray:3 4}
  .cursor {stroke:#fff;stroke-width:1.8;vector-effect:non-scaling-stroke;filter:drop-shadow(1px 0 #233942)}
  .sun-line {stroke:var(--ts-sun);stroke-width:2.5;fill:none;vector-effect:non-scaling-stroke}
  .shade-line {stroke:var(--ts-nautical);stroke-width:1.7;stroke-dasharray:4 3;fill:none;vector-effect:non-scaling-stroke}
  .panorama {pointer-events:none}
  .horizon-plot.has-panorama .sun-line {filter:drop-shadow(0 0 1px #40321e)}
  .horizon-plot.dark-panorama .terrain-line, .horizon-plot.dark-panorama .shade-line {stroke:#9dc3d4}
  .horizon-plot.dark-panorama .moon-line, .horizon-plot.dark-panorama .moon-midnight-ring {stroke:#c5a9ed}
  .panorama-ground {fill:#262626}
  .moon-event-values {display:block;color:var(--ts-muted);font-size:.86em;margin-top:3px}
  .panorama-credit, .peak-description {margin:4px 0 0;color:var(--ts-muted);font-size:.75rem}
  .peak {cursor:pointer;fill:var(--ts-ink);stroke:var(--card-background-color,#fff);stroke-width:1.5}
  .horizon-plot.single-profile .peak, .peak.secondary {fill:var(--ts-compare)}
  .peak:hover, .peak:focus-visible {stroke:var(--ts-sun);stroke-width:2.5}
  .terrain-fill {fill:var(--ts-civil);opacity:.24}
  .terrain-line {stroke:var(--ts-nautical);stroke-width:1.6;fill:none;vector-effect:non-scaling-stroke}
  .terrain-line.secondary, .annual-line.secondary {stroke:var(--ts-compare);stroke-dasharray:5 3}
  .annual-line {stroke:var(--ts-nautical);stroke-width:2;fill:none;vector-effect:non-scaling-stroke}
  .legend .profile-key {width:14px;height:0;border-top:2px solid var(--ts-nautical);border-radius:0}
  .legend .profile-key.secondary {border-color:var(--ts-compare);border-top-style:dashed}
  .horizon-pair {display:grid;gap:10px}
  .twilight-band {fill-opacity:.44}
  .twilight-over-panorama .twilight-band {fill-opacity:.27}
  .moon-line {stroke:var(--ts-moon);stroke-width:2;stroke-linecap:round;fill:none;vector-effect:non-scaling-stroke}
  .moon-midnight-ring {fill:none;stroke:var(--ts-moon);stroke-width:1.5;vector-effect:non-scaling-stroke;pointer-events:all}
  .moon-marker {fill:#eef2f5;stroke:#435864;stroke-width:1.4;vector-effect:non-scaling-stroke}
  .strip {position:relative;margin-top:9px;height:22px;border-radius:5px;overflow:hidden;background:var(--ts-night)}
  .strip span {position:absolute;height:100%;top:0;display:block}
  .strip i {position:absolute;width:2px;height:100%;background:#fff;box-shadow:0 0 0 1px #21364190}
  .strip-labels {display:flex;justify-content:space-between;color:var(--ts-muted);font-size:.69rem;margin:3px 0 1px;font-variant-numeric:tabular-nums}
  .legend {display:flex;flex-wrap:wrap;column-gap:12px;row-gap:5px;margin:8px 0;color:var(--ts-muted);font-size:.74rem}
  .legend span {display:inline-flex;align-items:center;gap:5px}
  .legend i {display:inline-block;width:9px;height:9px;border-radius:2px}
  .legend .moon-key {display:none}
  .body:has(.moon-marker) .moon-key {display:inline-flex}
  .legend .moon-key i {background:#eef2f5;border:1px solid #435864;border-radius:50%}
  .legend .moon-path-key {width:12px;height:2px;background:var(--ts-moon)}
  .legend .season-key {width:12px;height:0;border-top:1px solid var(--ts-ink);border-radius:0}
  .legend .season-key.equinox {border-top-style:dashed}
  .year-section summary {font-size:.92rem;font-weight:625;color:var(--ts-ink);padding:12px 0 3px}
  .year-section summary::marker {color:var(--ts-muted)}
  .year-section dl {margin-top:4px}
  .year-section .row dd {flex-shrink:0;max-width:61%}
  .event-date {display:block;font-size:.8rem;font-weight:400;color:var(--ts-muted);margin-top:3px}
  .year-section summary:hover {color:var(--ts-accent)}
  .year-section .row,.compare-table td {overflow-wrap:anywhere}
  .year-events .row dt {flex-shrink:0;max-width:40%}
  .tone-direct {fill:var(--ts-sun);background:var(--ts-sun)}
  .tone-daylight {fill:#d5e5e9;background:#d5e5e9}
  .tone-terrain_shade {fill:var(--ts-day);background:var(--ts-day)}
  .tone-civil {fill:var(--ts-civil);background:var(--ts-civil)}
  .tone-nautical {fill:var(--ts-nautical);background:var(--ts-nautical)}
  .tone-astronomical {fill:var(--ts-astronomical);background:var(--ts-astronomical)}
  .tone-night {fill:var(--ts-night);background:var(--ts-night)}
  @container (max-width:470px) { .axis {font-size:18px} }
  @container (max-width:420px) {
    .compare-table thead {position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%)}
    .compare-table tbody, .compare-table tr, .compare-table th, .compare-table td {display:block}
    .compare-table th:first-child {width:auto}
    .compare-table th[scope="row"] {border:0;padding-bottom:3px}
    .compare-table td {display:flex;justify-content:space-between;gap:8px;padding:3px 0}
    .compare-table td:not(:last-child) {border:0}
    .compare-label {display:inline;flex:0 0 auto;max-width:42%;font-weight:400;color:var(--ts-muted)}
    .compare-table td > span:last-child {text-align:end}
  }
  @container (min-width:780px) { .horizon-pair {grid-template-columns:repeat(2,minmax(0,1fr))} }
  @container (max-width:360px) { .body {padding-inline:12px} }
`;

const phaseOrder = ["night", "astronomical", "nautical", "civil", "daylight"];
const legendOrder = ["direct", "terrain_shade", "daylight", "civil", "nautical", "astronomical", "night"];
const horizonHeights = {
  compact: { plot: 171, card: 5 }, normal: { plot: 255, card: 6 }, tall: { plot: 342, card: 7 },
};
const horizonViews = { area: "area", circle: "circle", sun: "sunPath", moon: "moonPath" };
const f = value => Number(value).toFixed(2);
const row = (label, value) => `<div class="row"><dt>${label}</dt><dd>${value}</dd></div>`;
const toggler = (action, label, selected) =>
  `<button type="button" data-action="${action}" aria-pressed="${selected}">${label}</button>`;
const tone = (phase, direct, shade) => direct ? "direct" : (shade ?? (phase === "daylight")) ? "terrain_shade" : phase;
const normalize = value => ((value % 360) + 360) % 360;
const isNorwegian = language => /^(nb|nn|no)(-|$)/i.test(language);
const pickerLanguage = () =>
  document.querySelector("home-assistant")?.hass?.locale?.language ?? navigator.language;
const pickerWords = () => WORDS[isNorwegian(pickerLanguage()) ? "no" : "en"];
const nameOrder = language => new Intl.Collator(language, { sensitivity: "base" }).compare;
const escape = value => String(value).replace(/[&<>"']/g, c =>
  ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]);

function request(hass, view, options = {}) {
  return hass.callWS({ type: "terrain_sun/data", view, ...options });
}

function offsetDate(value, days) {
  const day = new Date(value + "T12:00:00Z");
  day.setUTCDate(day.getUTCDate() + days);
  return day.toISOString().slice(0, 10);
}

function localDate(stamp, zone) {
  return new Intl.DateTimeFormat("sv-SE", { dateStyle: "short", timeZone: zone }).format(stamp);
}

class SolarCard extends HTMLElement {
  static getConfigForm() {
    const words = pickerWords();
    const states = document.querySelector("home-assistant")?.hass?.states ?? {};
    const profiles = Object.values(states).find(state => state.attributes.terrain_sun_profiles)?.attributes.terrain_sun_profiles;
    const compareNames = nameOrder(pickerLanguage());
    const options = Object.entries(profiles ?? {})
      .sort(([a], [b]) => compareNames(a, b)).map(([label, value]) => ({ label, value }));
    const schema = [
      { name: "title", selector: { text: {} } },
      {
        name: "language", default: "auto", selector: { select: { mode: "dropdown", options: [
          { value: "auto", label: words.followHomeAssistant },
          { value: "en", label: "English" },
          { value: "nb", label: words.norwegian },
        ] } },
      },
    ];
    if (options.length > 1) {
      schema.push(...[["profile", words.followDefault], ["compare_profile", words.noComparison]].map(([name, label]) => ({
        name, selector: { select: { mode: "dropdown", options: [{ value: "", label }, ...options] } },
      })));
    }
    const labels = { title: words.title, language: words.language, profile: words.profileChoice, compare_profile: words.compareProfile };
    return {
      schema,
      computeLabel: field => labels[field.name],
    };
  }

  constructor() {
    super();
    this.attachShadow({ mode: "open" });
    this.shadowRoot.addEventListener("click", event => this.handleClick(event));
    this.shadowRoot.addEventListener("change", event => this.handleChange(event));
  }

  setConfig(config) {
    const changed = this.config?.profile !== config.profile || this.config?.compare_profile !== config.compare_profile;
    if (changed) {
      this.profileOverride = undefined;
      this.compareOverride = undefined;
    }
    this.config = config;
    this.draw();
    if (this.isConnected && (changed || !this.data)) this.refresh();
  }

  set hass(hass) {
    const changed = this._hass?.connection !== hass.connection;
    const selector = this.catalogue?.selector;
    const profilesChanged = selector && this._hass?.states?.[selector] !== hass.states?.[selector];
    const previousLanguage = this.lang;
    const themeChanged = this._hass?.themes?.darkMode !== hass.themes?.darkMode;
    this._hass = hass;
    if (this.isConnected && (changed || profilesChanged || (!this.data && !this.pending && !this.error))) this.refresh();
    else if (previousLanguage !== this.lang || themeChanged) this.draw();
  }

  get lang() {
    const language = this.config?.language;
    if (language === "en") return "en";
    if (language === "nb") return "no";
    return isNorwegian(this._hass?.locale?.language ?? this._hass?.language ?? pickerLanguage()) ? "no" : "en";
  }

  get l() { return WORDS[this.lang]; }
  get locale() { return this.lang === "no" ? "nb-NO" : "en-GB"; }

  connectedCallback() {
    this.draw();
    this.refresh();
  }

  disconnectedCallback() {
    clearInterval(this.timer);
    this.timer = undefined;
  }

  handleClick(event) {
    if (event.target.dataset.action === "retry") this.refresh();
  }

  handleChange(event) {
    const { dataset, value } = event.target;
    if (dataset.field === "profile") this.profileOverride = value;
    else if (dataset.field === "compare") this.compareOverride = value;
    else return;
    this.refresh();
  }

  async load() {}

  async loadProfiles(view, args) {
    const catalogue = await request(this._hass, "profiles");
    const requested = this.profileOverride ?? this.config.profile ?? "";
    const compare = this.compareOverride ?? this.config.compare_profile ?? "";
    const primary = catalogue.profiles.find(profile => profile.id === requested)
      ?? catalogue.profiles.find(profile => profile.id === catalogue.default_profile);
    const secondary = catalogue.profiles.find(profile => profile.id === compare && profile.id !== primary.id);
    if (secondary && (view === "now" || view === "horizon") && !args.date) args = { ...args, date: catalogue.today };
    if (secondary && view === "year" && !args.year) args = { ...args, year: Number(catalogue.today.slice(0, 4)) };
    const { moon_details, ...params } = args;
    const includeMoonDetails = moon_details && (view !== "horizon"
      || (!secondary && (!params.date || params.date === catalogue.today)));
    const read = profile => request(this._hass, view, {
      ...params, profile_id: profile.id,
      ...(includeMoonDetails && { moon_details }),
    });
    const [data, comparison] = await Promise.all([read(primary), secondary ? read(secondary) : null]);
    return { data, comparison, catalogue, primary, secondary, followsDefault: primary.id !== requested };
  }

  applyData(result) {
    Object.assign(this, result);
  }

  async refresh() {
    if (!this._hass || !this.config) return;
    this.refreshVersion = (this.refreshVersion ?? 0) + 1;
    if (this.pending) return;
    this.pending = true;
    this.error = false;
    this.draw();
    let version;
    do {
      version = this.refreshVersion;
      try {
        const result = await this.load();
        if (version === this.refreshVersion) this.applyData(result);
      } catch (error) {
        if (version === this.refreshVersion) this.error = true;
      }
    } while (version !== this.refreshVersion);
    this.pending = false;
    this.draw();
  }

  get title() {
    return escape(this.config?.title || TYPES[this.localName][this.lang === "no" ? 0 : 1]);
  }

  profileControls() {
    if (this.catalogue.profiles.length === 1) return `<p class="profile-label">${escape(this.primary.name)}</p>`;
    const options = (current, profiles) => profiles.map(profile =>
      `<option value="${escape(profile.id)}" ${profile.id === current ? "selected" : ""}>${escape(profile.name)}</option>`).join("");
    const compareNames = nameOrder(this.locale);
    const profiles = this.catalogue.profiles.toSorted((a, b) => compareNames(a.name, b.name));
    const available = profiles.filter(profile => profile.id !== this.primary.id);
    const defaultName = this.catalogue.profiles.find(profile => profile.id === this.catalogue.default_profile).name;
    return `<div class="controls profile-controls">
      <label>${this.l.profileChoice} <select data-field="profile"><option value="" ${this.followsDefault ? "selected" : ""}>${this.l.followDefault} (${escape(defaultName)})</option>
        ${options(this.followsDefault ? "" : this.primary.id, profiles)}</select></label>
      <label>${this.l.compareProfile} <select data-field="compare"><option value="">${this.l.noComparison}</option>
        ${options(this.secondary?.id, available)}</select></label>
    </div>`;
  }

  comparisonTable(rows, label = this.l.compareProfile, headings = [this.primary.name, this.secondary.name]) {
    const names = headings.map(escape);
    return `<table class="compare-table" aria-label="${label}"><thead><tr><th scope="col" aria-label="${label}"></th>${names.map(name =>
      `<th scope="col">${name}</th>`).join("")}</tr></thead><tbody>${rows.map(([heading, a, b]) =>
      `<tr><th scope="row">${heading}</th>${[a, b].map((value, index) =>
        `<td><span class="compare-label" aria-hidden="true">${names[index]}</span><span>${value}</span></td>`).join("")}</tr>`).join("")}
    </tbody></table>`;
  }

  profileLegend() {
    return `<div class="legend"><span><i class="profile-key"></i>${escape(this.primary.name)}</span>
      <span><i class="profile-key secondary"></i>${escape(this.secondary.name)}</span></div>`;
  }

  formatClock(timestamp, zone, end) {
    if (timestamp === end) return "24:00";
    return new Intl.DateTimeFormat(this.locale, {
      hour: "2-digit", minute: "2-digit", hourCycle: "h23", timeZone: zone,
    }).format(timestamp * 1000);
  }

  formatDate(value, includeYear = false) {
    return new Intl.DateTimeFormat(this.locale, {
      day: "numeric", month: "short", year: includeYear ? "numeric" : undefined, timeZone: "UTC",
    }).format(new Date(value + "T12:00:00Z"));
  }

  dateControls(date, min, max, showToday = true) {
    return `<div class="controls">
      <button type="button" data-action="prev" aria-label="${this.l.prev}" ${date === min ? "disabled" : ""}>‹</button>
      <label><input type="date" data-field="day" aria-label="${this.l.date}" value="${date}" min="${min}" max="${max}"></label>
      <button type="button" data-action="next" aria-label="${this.l.next}" ${date === max ? "disabled" : ""}>›</button>
      ${showToday ? `<button type="button" data-action="today">${this.l.today}</button>` : ""}
    </div>`;
  }

  formatDuration(value) {
    const minutes = Math.round(Math.abs(value) / 60);
    const prefix = value < 0 && minutes ? "−" : "";
    const hours = Math.floor(minutes / 60);
    return hours
      ? `${prefix}${hours} ${this.l.hour} ${String(minutes % 60).padStart(2, "0")} ${this.l.minute}`
      : `${prefix}${minutes} ${this.l.minute}`;
  }

  formatDelta(value) {
    if (value && Math.abs(value) < 60) return `${value > 0 ? "+" : "−"}${Math.abs(value)} s`;
    return (Math.round(value / 60) > 0 ? "+" : "") + this.formatDuration(value);
  }

  formatPeriods(periods, day, zone) {
    return periods.map(([start, end]) =>
      `${this.formatClock(start, zone)}–${this.formatClock(end, zone, day.end)}`).join(" · ") || "—";
  }

  legend(comparison = false) {
    return `<div class="legend">${comparison ? "" : legendOrder.map(key =>
      `<span><i class="tone-${key}"></i>${key === "daylight" ? this.l.daylight_phase : this.l[key]}</span>`).join("")}
      <span><i class="season-key"></i>${this.l.solstices}</span><span><i class="season-key equinox"></i>${this.l.equinoxes}</span></div>`;
  }

  timeline(day, zone, now = null, showClock = true) {
    const duration = day.end - day.start;
    if (!duration) return "";
    const spans = day.bands.map(([start, end, phase, direct, , , shade]) => {
      const kind = tone(phase, direct, shade);
      const label = this.l[kind === "daylight" ? "daylight_phase" : kind];
      return `<span class="tone-${kind}" style="left:${f((start - day.start) / duration * 100)}%;width:${f((end - start) / duration * 100)}%" title="${escape(label)} ${this.formatClock(start, zone)}–${this.formatClock(end, zone, day.end)}"></span>`;
    }).join("");
    const marker = now >= day.start && now < day.end
      ? `<i style="left:${f((now - day.start) / duration * 100)}%"></i>` : "";
    const labels = [0, .25, .5, .75, 1].map(fraction =>
      `<span>${this.formatClock(day.start + duration * fraction, zone, day.end)}</span>`).join("");
    return `<div class="strip" aria-label="${this.l.dayTrack}">${spans}${marker}</div>${showClock ? `<div class="strip-labels">${labels}</div>` : ""}`;
  }

  draw() {
    if (!this.isConnected || !this.config) return;
    const content = this.error
      ? `<p class="statusbox">${this.l.unavailable}</p><button data-action="retry">${this.l.retry}</button>`
      : this.data ? this.renderData() : `<p class="statusbox">${this.l.loading}</p>`;
    this.shadowRoot.innerHTML = `<style>${STYLES}</style><ha-card lang="${this.locale}"><div class="body">${content}</div></ha-card>`;
  }
}

class DatedCard extends SolarCard {
  selectedDate = null;

  connectedCallback() {
    super.connectedCallback();
    this.timer = setInterval(() => this.refresh(), 60000);
  }

  dateBounds() {
    const year = Number(this.data.today.slice(0, 4));
    return [`${year - 5}-01-01`, `${year + 5}-12-31`];
  }

  formatMoonDateTime(stamp, zone) {
    return `${this.formatDate(localDate(stamp * 1000, zone), true)} · ${this.formatClock(stamp, zone)}`;
  }

  formatMoonPhase({ illuminated, waxing }) {
    const percent = new Intl.NumberFormat(this.locale, { style: "percent", maximumFractionDigits: 1 }).format(illuminated);
    return `${waxing ? this.l.waxing : this.l.waning} · ${percent} ${this.l.illuminated}`;
  }

  formatMoonPeriods({ day, zone, moon_details: { periods } }) {
    return periods.length ? this.formatPeriods(periods, day, zone) : this.l.noMoonPeriods;
  }

  async selectDate(date, action) {
    const selected = date === this.data.today ? null : date;
    if (selected === this.selectedDate) return;
    this.selectedDate = selected;
    await this.refresh();
    if (action && selected === this.selectedDate && !this.shadowRoot.activeElement) {
      this.shadowRoot.querySelector(`[data-action="${action}"]`)?.focus();
    }
  }

  handleClick(event) {
    const { action } = event.target.dataset;
    if (action === "prev" || action === "next") {
      const date = offsetDate(this.selectedDate ?? this.data.today, action === "prev" ? -1 : 1);
      const [min, max] = this.dateBounds();
      if (date >= min && date <= max) this.selectDate(date, action);
    } else if (action === "today") {
      this.selectDate(this.data.today, action);
    } else super.handleClick(event);
  }

  handleChange(event) {
    const input = event.target;
    if (input.dataset.field === "day") {
      if (input.value && input.validity.valid) this.selectDate(input.value);
    } else super.handleChange(event);
  }
}

class TodayCard extends DatedCard {
  getCardSize() { return 5; }

  async load() {
    return this.loadProfiles("now", {
      ...(this.selectedDate && { date: this.selectedDate }),
      moon_details: true,
    });
  }

  dailyRows(data) {
    const { day, direct, next, zone, today, yesterday_delta, tomorrow_delta, last_week_delta, next_week_delta } = data;
    const isToday = day.date === today;
    const nextDate = next ? localDate(next * 1000, zone) : null;
    const nextLabel = next
      ? (nextDate === today ? "" : this.formatDate(nextDate) + " · ") + this.formatClock(next, zone)
      : data.search_pending ? this.l.searching : this.l.noChange;
    const transitionLabel = direct ? this.l.nextShade : this.l.nextSun;
    return [
      ...(isToday ? [this.comparison ? [this.l.transition, next ? `${transitionLabel} · ${nextLabel}` : nextLabel]
        : [transitionLabel, nextLabel]] : []),
      [this.l.periods, day.direct.length ? this.formatPeriods(day.direct, day, zone) : this.l.noSun],
      [this.l.direct, this.formatDuration(day.totals.direct)],
      ...(isToday && data.remaining != null ? [[this.l.remaining, this.formatDuration(data.remaining)]] : []),
      [this.l.daylight, this.formatDuration(day.totals.daylight)],
      [this.l.terrain_shade, this.formatDuration(day.totals.terrain_shade)],
      [isToday ? this.l.fromYesterday : this.l.fromPreviousDay, this.formatDelta(yesterday_delta)],
      [isToday ? this.l.toTomorrow : this.l.toFollowingDay, this.formatDelta(tomorrow_delta)],
      [this.l.lastWeek, this.formatDelta(last_week_delta)],
      [this.l.nextWeek, this.formatDelta(next_week_delta)],
    ];
  }

  solsticeSection() {
    const delta = this.data.since_solstice;
    if (!delta) return "";
    const change = value => {
      if (value == null) return "—";
      const time = Math.abs(value) < 60 && value ? Math.abs(value) + " s" : this.formatDuration(Math.abs(value));
      return value ? `${time} ${value < 0 ? this.l.earlier : this.l.later}` : time;
    };
    const rows = [
      [this.l.daylightChange, d => this.formatDelta(d.daylight)],
      [this.l.sunChange, d => this.formatDelta(d.direct)],
      [this.l.firstSun, d => change(d.first)],
      [this.l.lastSun, d => change(d.last)],
    ];
    const other = this.comparison?.since_solstice;
    const title = `${this.l.sinceSolstice} · ${this.formatDate(delta.date, true)}`;
    const values = other ? this.comparisonTable(rows.map(([key, fmt]) => [key, fmt(delta), fmt(other)]), title)
      : `<dl>${rows.map(([key, fmt]) => row(key, fmt(delta))).join("")}</dl>`;
    return `<section><h3 class="profile-heading">${title}</h3>${values}</section>`;
  }

  phaseRows({ day, zone }) {
    const phases = phaseOrder.map(phase => {
      const periods = [];
      for (const [start, end, name] of day.bands) {
        if (name !== phase) continue;
        if (periods.at(-1)?.[1] === start) periods.at(-1)[1] = end;
        else periods.push([start, end]);
      }
      return [this.l[phase === "daylight" ? "daylight_phase" : phase], this.formatPeriods(periods, day, zone)];
    });
    return [...phases, [this.l.golden, this.formatPeriods(day.golden, day, zone)]];
  }

  formatMoonMetrics(metrics) {
    const distance = new Intl.NumberFormat(this.locale, { maximumFractionDigits: 0 });
    const diameter = new Intl.NumberFormat(this.locale, { minimumFractionDigits: 1, maximumFractionDigits: 1 });
    const relative = new Intl.NumberFormat(this.locale, {
      style: "percent", maximumFractionDigits: 1, signDisplay: "exceptZero",
    });
    return {
      distance: `${distance.format(metrics.distance_km)} km`,
      diameter: `${diameter.format(metrics.diameter_arcmin)}′ (${relative.format(metrics.diameter_delta)})`,
      brightness: relative.format(metrics.brightness_delta),
    };
  }

  formatFullMoon(fullMoon, dateTime, zone) {
    if (!fullMoon?.supermoon) return dateTime;
    const { distance, diameter, brightness } = this.formatMoonMetrics(fullMoon);
    const perigee = this.formatMoonDateTime(fullMoon.perigee_time, zone);
    return `${dateTime} · ${this.l.supermoon}
      <span class="moon-event-values" title="${this.l.moonReference}">${distance} · ${diameter}</span>
      <span class="moon-event-values" title="${this.l.moonReference}">${this.l.moonBrightness} · ${brightness}</span>
      <span class="moon-event-values">${this.l.lunarPerigee} · ${perigee}</span>`;
  }

  renderMoonDetails() {
    const { day, today, zone, moon_details } = this.data;
    if (!moon_details?.upcoming) return "";
    const { event, metrics, next_full_moon, noon, upcoming } = moon_details;
    const rows = [];
    if (metrics) {
      const { distance, diameter, brightness } = this.formatMoonMetrics(metrics);
      rows.push(
        row(this.l.moonSampleTime, this.formatClock(metrics.time, zone)),
        row(this.l.moonDistance, distance),
        row(this.l.moonDiameter, `<span title="${this.l.moonReference}">${diameter}</span>`),
        row(this.l.moonBrightness, `<span title="${this.l.moonReference}">${brightness}</span>`),
      );
    }
    let comparisonPeriods = "";
    if (event && (day.date !== today || event.supermoon)) {
      const time = this.formatClock(event.time, zone);
      rows.push(row(this.l[event.kind], this.formatFullMoon(event, time, zone)));
    }
    if (day.date !== today) {
      rows.push(row(this.l.moonPhaseAtNoon, this.formatMoonPhase(noon)));
      const periods = this.formatMoonPeriods(this.data);
      if (this.comparison?.moon_details?.periods) {
        comparisonPeriods = this.comparisonTable([
          [this.l.moonPeriods, periods, this.formatMoonPeriods(this.comparison)],
        ], this.l.moonPeriods);
      } else rows.push(row(this.l.moonPeriods, periods));
    }
    const nextFull = this.formatMoonDateTime(upcoming.full_moon, zone);
    rows.push(
      row(this.l.nextFullMoon, this.formatFullMoon(next_full_moon, nextFull, zone)),
      row(this.l.nextNewMoon, this.formatMoonDateTime(upcoming.new_moon, zone)),
    );
    return `<section><h3 class="profile-heading">${this.l.moonDetails}</h3>
      ${metrics ? `<p class="profile-label">${this.l.moonReference}</p>` : ""}
      <dl>${rows.join("")}</dl>${comparisonPeriods}</section>`;
  }

  renderData() {
    const { day, today } = this.data;
    const opened = this.shadowRoot.querySelector("details")?.open;
    const chart = (data, profile, showClock) => `${this.comparison ? `<h3 class="profile-heading">${escape(profile.name)}</h3>` : ""}
      ${data.day.date === data.today ? `<p class="status ${data.direct ? "sun" : ""}"><span></span>${data.direct ? this.l.sunNow : this.l.behind}</p>` : ""}
      ${this.timeline(data.day, data.zone, data.time ?? null, showClock)}`;
    const daily = this.dailyRows(this.data);
    const phases = this.phaseRows(this.data);
    const other = this.comparison;
    let values = `<dl>${daily.map(args => row(...args)).join("")}</dl>`;
    let phaseValues = `<dl>${phases.map(args => row(...args)).join("")}</dl>`;
    if (other) {
      const otherDaily = this.dailyRows(other);
      const otherPhases = this.phaseRows(other);
      const delta = other.day.totals.direct - day.totals.direct;
      const difference = Math.round(Math.abs(delta) / 60)
        ? `${escape(this.secondary.name)} ${this.formatDelta(delta)}` : this.l.sameDuration;
      const dailyValues = new Map(daily), otherValues = new Map(otherDaily);
      const labels = new Set([...dailyValues.keys(), ...otherValues.keys()]);
      values = this.comparisonTable([...labels].map(label => [label, dailyValues.get(label) ?? "—", otherValues.get(label) ?? "—"]))
        + `<dl>${row(this.l.directDifference, difference)}</dl>`;
      phaseValues = this.comparisonTable(phases.map(([label, value], i) => [label, value, otherPhases[i][1]]), this.l.phases);
    }
    return `<header><h2>${this.title}</h2><span class="date">${this.formatDate(day.date)}</span></header>
      ${this.profileControls()}
      ${this.dateControls(this.selectedDate ?? today, ...this.dateBounds())}
      ${chart(this.data, this.primary, !other)}${other ? chart(other, this.secondary, true) : ""}
      ${values}${this.solsticeSection()}<details ${opened ? "open" : ""}><summary>${this.l.phases}</summary>${phaseValues}</details>
      ${this.renderMoonDetails()}`;
  }
}

function horizonElevation(profile, azimuth) {
  azimuth = normalize(azimuth);
  const index = profile.findIndex(point => point[0] > azimuth);
  const [left, right] = [profile[index - 1], profile[index]];
  return left[1] + (right[1] - left[1]) * (azimuth - left[0]) / (right[0] - left[0]);
}

const bearingDelta = (from, to) => normalize(to - from + 180) - 180;

function pathBearingRange(path) {
  // Track the swept arc, including crossings of north or changes of direction.
  let unwrapped = path[0][1];
  let low = unwrapped, high = unwrapped;
  for (let i = 1; i < path.length; i++) {
    unwrapped += bearingDelta(path[i - 1][1], path[i][1]);
    low = Math.min(low, unwrapped);
    high = Math.max(high, unwrapped);
  }
  const start = normalize(low);
  return [start, start + high - low];
}

function fitBearingRanges(ranges) {
  const occupied = ranges.map(([begin, end]) => [normalize(begin), end - begin]);
  // Try a cut at the start of each occupied arc and keep the tightest enclosure.
  let best = [0, 360];
  for (const [start] of occupied) {
    const span = Math.max(...occupied.map(([begin, length]) => normalize(begin - start) + length));
    if (span < best[1] - best[0]) best = [start, start + span];
  }
  return best;
}

function horizonArc(profile, start, stop, bearing) {
  const arc = [[start, horizonElevation(profile, start)], [stop, horizonElevation(profile, stop)]];
  for (const [angle, height] of profile) {
    if (angle === 360) continue;
    const projected = bearing(angle);
    if (projected > start && projected < stop) arc.push([projected, height]);
  }
  return arc.sort((a, b) => a[0] - b[0]);
}

function moonCompassPath({ moon_path, day, today, time, moon }) {
  const reference = day.date === today ? time ?? day.start : day.start;
  // Use the same position for the marker and the curve at the live timestamp.
  const samples = moon && time !== undefined
    ? [...moon_path.filter(([stamp]) => stamp !== time), [time, moon.azimuth, moon.elevation]]
      .sort(([a], [b]) => a - b)
    : moon_path;
  let opening, closing;
  for (let i = 1; i < samples.length; i++) {
    const [fromTime, fromAz, fromAltitude] = samples[i - 1];
    const [toTime, toAz, toAltitude] = samples[i];
    if (Math.abs(toAz - fromAz) <= 180) continue;
    const sweep = bearingDelta(fromAz, toAz);
    const direction = Math.sign(sweep);
    const fraction = ((direction > 0 ? 360 : 0) - fromAz) / sweep;
    const time = fromTime + fraction * (toTime - fromTime);
    const altitude = fromAltitude + fraction * (toAltitude - fromAltitude);
    const crossing = { time, altitude, direction, index: i };
    if (time <= reference) opening = crossing;
    else {
      closing = crossing;
      break;
    }
  }
  // Crossings in the same direction enclose one full turn. Opposite crossings
  // describe a path that turns back across north.
  if (!opening || !closing || opening.direction !== closing.direction) {
    return samples.filter(([time]) => time >= day.start && time <= day.end);
  }
  const [start, stop] = opening.direction > 0 ? [0, 360] : [360, 0];
  const inner = samples.slice(opening.index, closing.index)
    .filter(([time]) => time > opening.time && time < closing.time);
  return [[opening.time, start, opening.altitude], ...inner, [closing.time, stop, closing.altitude]];
}

function pathSegments(path, bearing, start, stop) {
  const segments = [];
  for (let index = 1; index < path.length; index++) {
    const [fromTime, fromAz, fromAltitude] = path[index - 1];
    const [toTime, toAz, toAltitude] = path[index];
    const sweep = bearingDelta(fromAz, toAz);
    const time = (fromTime + toTime) / 2;
    // Clip each copy at the chart edges, including paths across the 0°/360° seam.
    for (const turn of [-360, 0, 360]) {
      const az = bearing(fromAz) + turn;
      if (sweep === 0) {
        if (az >= start && az < stop) segments.push([time, az, fromAltitude, az, toAltitude]);
        continue;
      }
      const edges = [(start - az) / sweep, (stop - az) / sweep];
      const first = Math.max(0, Math.min(...edges));
      const last = Math.min(1, Math.max(...edges));
      if (first >= last) continue;
      const rise = toAltitude - fromAltitude;
      segments.push([time, az + first * sweep, fromAltitude + first * rise, az + last * sweep, fromAltitude + last * rise]);
    }
  }
  return segments;
}

class HorizonCard extends DatedCard {
  panoramas = new Map();
  showPeaks = false;
  showPanorama = false;

  constructor() {
    super();
    this.shadowRoot.addEventListener("keydown", event => {
      if (event.target.matches("[data-peak]") && (event.key === "Enter" || event.key === " ")) {
        event.preventDefault();
        this.handleClick(event);
      }
    });
  }

  disconnectedCallback() {
    super.disconnectedCallback();
    for (const key of this.panoramas.keys()) this.releasePanorama(key);
  }

  releasePanorama(key) {
    this.panoramas.get(key)?.value?.urls.forEach(url => URL.revokeObjectURL(url));
    this.panoramas.delete(key);
  }

  applyData(result) {
    super.applyData(result);
    const ids = [this.data?.panorama_id, this.comparison?.panorama_id];
    for (const key of this.panoramas.keys()) {
      if (!ids.includes(key)) this.releasePanorama(key);
    }
    this.loadPanoramas();
  }

  loadPanoramas(retry = false) {
    if (!this.showPanorama || !this.isConnected) return;
    for (const [data, profile] of [[this.data, this.primary], [this.comparison, this.secondary]]) {
      const key = data?.panorama_id;
      if (!key) continue;
      if (retry && this.panoramas.get(key)?.error) this.releasePanorama(key);
      if (this.panoramas.has(key)) continue;
      const state = {};
      this.panoramas.set(key, state);
      request(this._hass, "panorama", { profile_id: profile.id, panorama_id: key }).then(panorama => {
        if (this.panoramas.get(key) !== state) return;
        if (!panorama?.tiles?.length) throw new Error("Panorama is unavailable");
        const urls = panorama.tiles.map(tile => {
          const bytes = Uint8Array.from(atob(tile), character => character.charCodeAt(0));
          return URL.createObjectURL(new Blob([bytes], { type: "image/png" }));
        });
        state.value = { ...panorama, tiles: undefined, urls };
      }).catch(() => {
        state.error = true;
      }).finally(() => {
        if (this.showPanorama && this.panoramas.get(key) === state) this.draw();
      });
    }
  }

  panoramaImages(panorama, geometry) {
    if (!panorama) return "";
    const { start, stop, x, y } = geometry;
    const { urls, bottom, top } = panorama;
    const width = 360 / urls.length;
    const images = [];
    for (let index = 0; index < urls.length; index += 1) {
      const angle = panorama.start + index * width;
      let left = angle + Math.floor((start - angle) / 360) * 360;
      if (left + width <= start) left += 360;
      for (; left < stop; left += 360) {
        images.push(`<image class="panorama" href="${urls[index]}" x="${f(x(left))}" y="${f(y(top))}" width="${f(x(left + width) - x(left))}" height="${f(y(bottom) - y(top))}" preserveAspectRatio="none"/>`);
      }
    }
    return images.join("");
  }

  peakMarkers(data, geometry, index) {
    if (!this.showPeaks || !data.peaks) return "";
    const { start, stop, low, high, x, y, bearing } = geometry;
    return data.peaks.map(([azimuth, altitude, name]) => {
      const angle = bearing(azimuth);
      if (angle < start || angle > stop || altitude < low || altitude > high) return "";
      const label = `${name} · ${azimuth}° / ${altitude}°`;
      return `<circle class="peak${index ? " secondary" : ""}" cx="${f(x(angle))}" cy="${f(y(altitude))}" r="4.5" tabindex="0" role="button" aria-label="${escape(label)}" data-peak="${escape(label)}"><title>${escape(label)}</title></circle>`;
    }).join("");
  }

  static getConfigForm() {
    const { schema, computeLabel } = super.getConfigForm();
    const words = pickerWords();
    const labels = {
      title: words.title, graph_height: words.graphHeight, min_elevation: words.minElevation,
      max_elevation: words.maxElevation, horizon_view: words.horizonView,
      show_twilight: words.showTwilight, show_moon: words.showMoon,
    };
    const elevation = { number: { min: -90, max: 90, step: 0.1, mode: "box", unit_of_measurement: "°" } };
    const heights = Object.keys(horizonHeights).map(value => ({ value, label: words[value] }));
    const views = Object.entries(horizonViews).map(([value, label]) => ({ value, label: words[label] }));
    return {
      schema: [
        ...schema,
        { name: "graph_height", selector: { select: { options: heights, mode: "dropdown" } } },
        { name: "min_elevation", selector: elevation },
        { name: "max_elevation", selector: elevation },
        { name: "horizon_view", selector: { select: { options: views, mode: "dropdown" } } },
        { name: "show_twilight", selector: { boolean: {} } },
        { name: "show_moon", selector: { boolean: {} } },
      ],
      computeLabel: field => labels[field.name] ?? computeLabel(field),
      computeHelper: field => field.selector?.number ? words.autoElevation : undefined,
    };
  }

  get view() { return "horizon"; }
  get graphSize() { return horizonHeights[this.config?.graph_height ?? "tall"]; }
  get wantsMoonPath() { return this.mode === "moon"; }
  get wantsMoonDetails() { return this.config.show_moon || this.wantsMoonPath; }
  getCardSize() { return this.graphSize.card; }

  setConfig(config) {
    const graph_height = config.graph_height ?? "tall";
    if (!Object.hasOwn(horizonHeights, graph_height)) throw new Error(pickerWords().invalidHeight);
    const min_elevation = config.min_elevation === "" ? null : config.min_elevation ?? null;
    const max_elevation = config.max_elevation === "" ? null : config.max_elevation ?? null;
    const low = min_elevation ?? -90;
    const high = max_elevation ?? 90;
    if (!Number.isFinite(low) || !Number.isFinite(high) || low < -90 || high > 90 || low >= high) {
      throw new Error(pickerWords().invalidLimits);
    }
    const show_moon = config.show_moon === true;
    const moonChanged = this.config?.show_moon !== show_moon;
    const legacyView = (config.fixed_sun ?? config.center_sun) === true ? "sun" : "area";
    const horizon_view = config.horizon_view === "" ? legacyView : config.horizon_view ?? legacyView;
    if (!Object.hasOwn(horizonViews, horizon_view)) throw new Error(pickerWords().invalidView);
    const hadMoonPath = this.wantsMoonPath;
    if (this.config?.horizon_view !== horizon_view) this.mode = horizon_view;
    const show_twilight = config.show_twilight === true;
    if (this.config?.show_twilight !== show_twilight) this.showTwilight = show_twilight;
    super.setConfig({ ...config, graph_height, min_elevation, max_elevation, show_moon, horizon_view, show_twilight });
    if (this.isConnected && (moonChanged || (!hadMoonPath && this.wantsMoonPath))) this.refresh();
  }

  async load() {
    return this.loadProfiles(this.view, {
      ...(this.selectedDate && { date: this.selectedDate }),
      moon: this.config.show_moon,
      ...(this.wantsMoonPath && { moon_path: true, moon_round: true }),
      ...(this.wantsMoonDetails && { moon_details: true }),
    });
  }

  handleClick(event) {
    const peak = event.target.closest("[data-peak]");
    if (peak) {
      this.shadowRoot.querySelector(".peak-description").textContent = peak.dataset.peak;
      return;
    }
    const { action } = event.target.dataset;
    if (action === "show-peaks" || action === "show-panorama") {
      if (action === "show-peaks") this.showPeaks = !this.showPeaks;
      else {
        this.showPanorama = !this.showPanorama;
        this.loadPanoramas(true);
      }
      this.draw();
      return;
    }
    const modeButton = Object.hasOwn(horizonViews, action);
    if (modeButton || action === "show-twilight") {
      if (modeButton) {
        if (action === this.mode) return;
        this.mode = action;
      } else this.showTwilight = !this.showTwilight;
      const waitingForMoon = !this.data.moon_path || (this.comparison ? !this.comparison.moon_path
        : this.data.day.date === this.data.today && !this.data.moon_details);
      if (modeButton && this.wantsMoonPath && waitingForMoon) this.refresh();
      else this.draw();
    } else super.handleClick(event);
  }

  draw() {
    const action = this.shadowRoot.activeElement?.dataset.action;
    super.draw();
    if (Object.hasOwn(horizonViews, action) || ["show-twilight", "show-peaks", "show-panorama"].includes(action)) {
      requestAnimationFrame(() => {
        if (!this.shadowRoot.activeElement) this.shadowRoot.querySelector(`[data-action="${action}"]`)?.focus();
      });
    }
  }

  chartGeometry(datasets) {
    const { min_elevation, max_elevation } = this.config;
    const fitPath = this.mode === "sun" || this.wantsMoonPath;
    const left = 39, right = 606, top = 12, bottom = top + this.graphSize.plot;
    const solar = datasets.map(data => data.day.path.map(([time, az, , altitude]) => [time, az, altitude]));
    const lunar = this.wantsMoonPath ? datasets.map(moonCompassPath) : [];
    const summits = solar.map(path => path.reduce((best, sample) => sample[2] > best[2] ? sample : best));
    const ranges = fitPath ? [...solar, ...lunar].map(pathBearingRange) : solar.map((path, index) => {
      const [, center, height] = summits[index];
      const active = path.filter(point => point[2] >= Math.min(-4, height - 1)).map(([, az]) => center + bearingDelta(center, az));
      return [Math.min(...active), Math.max(...active)];
    });
    const [leftmost, rightmost] = fitBearingRanges(ranges);
    const zoomMin = Math.floor((leftmost - 18) / 30) * 30;
    const zoomMax = Math.ceil((rightmost + 18) / 30) * 30;
    const full = this.mode === "circle" || zoomMax - zoomMin >= 360;
    const [start, stop] = full ? [0, 360] : [zoomMin, zoomMax];
    const bearing = angle => start + normalize(angle - start);
    const arcs = datasets.map(data => horizonArc(data.profile, start, stop, bearing));
    const profileHeights = arcs.flatMap(arc => arc.map(point => point[1]));
    const pathHeights = fitPath ? [...solar, ...lunar].flatMap(path => path.map(point => point[2])) : summits.map(point => point[2]);
    const lowHeights = fitPath ? [...profileHeights, ...pathHeights] : profileHeights;
    const autoLow = Math.max(-90, Math.min(-8, Math.floor((Math.min(...lowHeights) - 2) / 5) * 5));
    const autoHigh = Math.min(90, Math.max(10, Math.ceil((Math.max(...pathHeights, ...profileHeights) + 2) / 5) * 5));
    const low = fitPath ? autoLow
      : min_elevation ?? Math.min(autoLow, Math.max(-90, (max_elevation ?? 90) - 5));
    const high = fitPath ? autoHigh : max_elevation ?? Math.max(autoHigh, Math.min(90, low + 5));
    const x = angle => left + (angle - start) / (stop - start) * (right - left);
    const y = altitude => bottom - (altitude - low) / (high - low) * (bottom - top);
    return { start, stop, low, high, left, right, top, bottom, x, y, bearing, fitPath, arcs, solar, lunar };
  }

  chart(twilight, geometry, index = 0, overlay = false) {
    const data = index ? this.comparison : this.data;
    const { day, azimuth, elevation, direct, today, time, zone, phase_limits, moon } = data;
    const { start, stop, low, high, left, right, top, bottom, x, y, bearing, fitPath, arcs, solar, lunar } = geometry;
    const path = solar[index], lunarPath = lunar[index] ?? [];
    const arcLine = arc => arc.map(([az, ele], point) => `${point ? "L" : "M"}${f(x(az))},${f(y(ele))}`).join("");
    const line = arcLine(arcs[index]);
    const otherLine = overlay ? arcLine(arcs[1]) : "";
    const grid = [];
    const span = high - low;
    const verticalStep = span > (fitPath ? 80 : 45) ? 20 : span > 20 ? 10 : span > 8 ? 5 : span >= 3 ? 2 : 1;
    const ticks = [];
    for (let height = Math.ceil(low / verticalStep) * verticalStep; height <= high; height += verticalStep) {
      ticks.push(height);
    }
    for (const height of ticks.length > 1 ? ticks : [low, high]) {
      grid.push(`<path class="grid" d="M${left},${f(y(height))}H${right}"/><text class="axis" x="${left - 6}" y="${f(y(height) + 4)}" text-anchor="end">${height}°</text>`);
    }
    const horizontalStep = stop - start >= 240 ? 60 : 30;
    for (let angle = Math.ceil(start / horizontalStep) * horizontalStep; angle <= stop; angle += horizontalStep) {
      const cardinal = normalize(angle) % 90 === 0 ? this.l.directions[normalize(angle) / 90] : "";
      const label = cardinal || `${normalize(angle)}°`;
      grid.push(`<path class="grid" d="M${f(x(angle))},${top}V${bottom}"/><text class="axis" x="${f(x(angle))}" y="${bottom + 21}" text-anchor="middle">${label}</text>`);
    }
    const paths = { sun: [], shade: [] };
    const drawSegment = (a, aAltitude, b, bAltitude) => `M${f(x(a))},${f(y(aAltitude))}L${f(x(b))},${f(y(bAltitude))}`;
    for (const [time, a, aAltitude, b, bAltitude] of pathSegments(path, bearing, start, stop)) {
      if (aAltitude < low && bAltitude < low) continue;
      const shown = day.direct.some(([from, to]) => from <= time && time < to);
      paths[shown ? "sun" : "shade"].push(drawSegment(a, aAltitude, b, bAltitude));
    }
    const fullMoonPath = Math.abs(lunarPath[0]?.[1] - lunarPath.at(-1)?.[1]) === 360;
    const lunarLine = fullMoonPath
      ? arcLine(lunarPath.map(([, az, altitude]) => [az, altitude]))
      : pathSegments(lunarPath, bearing, start, stop).map(([, ...segment]) => drawSegment(...segment)).join("");
    const bands = twilight ? phaseOrder.slice(0, -1).map((phase, index) => {
      const bandBottom = Math.max(low, phase_limits[index - 1] ?? low);
      const bandTop = Math.min(high, phase_limits[index]);
      return bandTop > bandBottom ? `<rect class="twilight-band tone-${phase}" x="${left}" y="${f(y(bandTop))}" width="${right - left}" height="${f(y(bandBottom) - y(bandTop))}"><title>${this.l[phase]}</title></rect>` : "";
    }).join("") : "";
    const inView = (az, altitude) => az >= start && az <= stop && altitude >= low && altitude <= high;
    const now = bearing(azimuth);
    const sunMarker = day.date === today && inView(now, elevation)
      ? `<circle class="sun-marker" cx="${f(x(now))}" cy="${f(y(elevation))}" r="5.7" fill="var(${direct ? "--ts-sun" : "--ts-nautical"})" stroke="#fff" stroke-width="1.3"/>` : "";
    const moonPoint = lunarPath.find(([stamp]) => stamp === time);
    const moonBearing = fullMoonPath && moonPoint ? moonPoint[1] : bearing(moon?.azimuth);
    const moonAltitude = day.date === today && this.config.show_moon ? moon?.elevation : undefined;
    const moonMarker = inView(moonBearing, moonAltitude)
      ? `<circle class="moon-marker" cx="${f(x(moonBearing))}" cy="${f(y(moonAltitude))}" r="7"><title>${this.l.moon}</title></circle>` : "";
    const midnight = lunarPath.find(([stamp]) => stamp === day.start)
      ?? lunarPath.find(([stamp]) => stamp === day.end);
    let midnightMarker = "", midnightLabel = "";
    if (midnight) {
      const [stamp, angle, altitude] = midnight;
      const midnightBearing = fullMoonPath ? angle : bearing(angle);
      const date = this.formatDate(localDate(stamp * 1000, zone), true);
      midnightLabel = `${this.l.moonMidnight} · ${date} · ${this.formatClock(stamp, zone)}`;
      midnightMarker = `<circle class="moon-midnight-ring" cx="${f(x(midnightBearing))}" cy="${f(y(altitude))}" r="5"><title>${midnightLabel}</title></circle>`;
    }
    const panorama = this.showPanorama ? this.panoramas.get(data.panorama_id)?.value : null;
    const peaks = this.peakMarkers(data, geometry, index)
      + (overlay ? this.peakMarkers(this.comparison, geometry, 1) : "");
    const clip = `horizon-clip-${index}`;
    const terrainFill = `${line}V${bottom}H${left}Z`;
    const tintPanorama = Boolean(panorama && bands);
    const skyClip = `twilight-sky-${index}`;
    const terrainClip = `twilight-terrain-${index}`;
    const panoramaTone = `panorama-tone-${index}`;
    const groundClip = `panorama-ground-${index}`;
    const imageBottom = panorama ? y(panorama.bottom) : bottom;
    const showGround = imageBottom < bottom;
    // Let the ground reach one SVG unit into the image to cover its antialiased edge.
    const groundTop = Math.max(top, imageBottom - 1);
    // PeakFinder draws light contours over an almost uniform #262626 base.
    // Expand the 38–58 luminance range before mapping it to the theme palette.
    const darkPanorama = panorama && this._hass?.themes?.darkMode;
    const contourTones = darkPanorama ? "0.28 0.54 0.75 0.88 0.94" : "0.97 0.72 0.54 0.43 0.36";
    const panoramaClass = darkPanorama ? " has-panorama dark-panorama" : panorama ? " has-panorama" : "";
    const name = escape((index ? this.secondary : this.primary).name);
    return `<svg class="horizon-plot${this.comparison ? "" : " single-profile"}${panoramaClass}" viewBox="0 0 620 ${bottom + 32}" role="img" aria-label="${name} · ${this.l.profile} · ${this.l.sunPath}${lunarLine ? ` · ${this.l.moonPath}` : ""}${moonMarker ? ` · ${this.l.moon}` : ""}${midnightLabel ? ` · ${midnightLabel}` : ""}">
      <defs>
        <clipPath id="${clip}"><rect x="${left}" y="${top}" width="${right - left}" height="${bottom - top}"/></clipPath>
        ${panorama ? `<filter id="${panoramaTone}" filterUnits="userSpaceOnUse" x="${left}" y="${top}" width="${right - left}" height="${bottom - top}" color-interpolation-filters="sRGB">
          <feColorMatrix type="saturate" values="0"/>
          <feComponentTransfer>
            <feFuncR type="linear" slope="12.75" intercept="-1.9"/>
            <feFuncG type="linear" slope="12.75" intercept="-1.9"/>
            <feFuncB type="linear" slope="12.75" intercept="-1.9"/>
          </feComponentTransfer>
          <feComponentTransfer>
            <feFuncR type="table" tableValues="${contourTones}"/>
            <feFuncG type="table" tableValues="${contourTones}"/>
            <feFuncB type="table" tableValues="${contourTones}"/>
          </feComponentTransfer>
          ${darkPanorama ? `<feMorphology operator="dilate" radius="1"/>
            <feComposite in2="SourceAlpha" operator="in"/>` : ""}
        </filter>` : ""}
        ${showGround ? `<clipPath id="${groundClip}"><rect x="${left}" y="${f(groundTop)}" width="${right - left}" height="${f(bottom - groundTop)}"/></clipPath>` : ""}
        ${tintPanorama ? `<clipPath id="${skyClip}"><path d="${line}V${top}H${left}Z"/></clipPath>
          <clipPath id="${terrainClip}"><path d="${terrainFill}"/></clipPath>` : ""}
      </defs>
      <g clip-path="url(#${clip})">
        ${panorama ? `<g filter="url(#${panoramaTone})">
          ${showGround ? `<path class="panorama-ground" clip-path="url(#${groundClip})" d="${terrainFill}"/>` : ""}
          ${this.panoramaImages(panorama, geometry)}
        </g>` : ""}
        ${tintPanorama ? `<g clip-path="url(#${skyClip})">${bands}</g>
          <g class="twilight-over-panorama" clip-path="url(#${terrainClip})">${bands}</g>` : bands}
      </g>
      ${grid.join("")}
      <g clip-path="url(#${clip})">
        ${panorama ? "" : `<path class="terrain-fill" d="${terrainFill}"/>`}
        <path class="terrain-line" d="${line}"/>
        ${otherLine ? `<path class="terrain-line secondary" d="${otherLine}"/>` : ""}
        <path class="shade-line" d="${paths.shade.join("")}"/>
        <path class="sun-line" d="${paths.sun.join("")}"/>
        ${lunarLine ? `<path class="moon-line" d="${lunarLine}"/>` : ""}
        ${sunMarker}
        ${moonMarker}
        ${peaks}
      </g>
      ${midnightMarker}
    </svg>`;
  }

  renderConditions() {
    const { day, today, moon_details } = this.data;
    if (day.date !== today) return "";
    const format = new Intl.NumberFormat(this.locale, { maximumFractionDigits: 1, minimumFractionDigits: 1 });
    const degrees = value => format.format(value) + "°";
    const signed = new Intl.NumberFormat(this.locale, { minimumFractionDigits: 2, maximumFractionDigits: 2, signDisplay: "exceptZero" });
    const angles = data => [degrees(data.azimuth), degrees(data.upper_limb), degrees(data.terrain),
      signed.format(data.upper_limb - data.terrain) + "°"];
    const solar = angles(this.data);
    const moon = this.wantsMoonDetails && moon_details?.current;
    if (moon && !this.comparison) {
      const lunar = angles(moon);
      const answer = above => above ? this.l.yes : this.l.no;
      return this.comparisonTable([
        ...[this.l.bearing, this.l.upperLimb, this.l.terrain, this.l.clearance].map((label, i) => [label, solar[i], lunar[i]]),
        [this.l.aboveTerrain, answer(this.data.direct), answer(moon.above_terrain)],
      ], this.l.sunAndMoon, [this.l.sunColumn, this.l.moonColumn].map(body => `${this.primary.name} – ${body}`));
    }
    const rows = [this.l.bearing, this.l.elevation, this.l.terrain, this.l.clearance];
    if (this.comparison) {
      const other = angles(this.comparison);
      return this.comparisonTable(rows.map((label, i) => [label, solar[i], other[i]]));
    }
    return `<dl>${rows.map((label, i) => row(label, solar[i])).join("")}</dl>`;
  }

  renderMoonDetails() {
    const { day, today, zone, moon_details } = this.data;
    if (day.date !== today || this.comparison || !this.wantsMoonDetails || !moon_details?.current) return "";
    const { current, event } = moon_details;
    return `<section><h3 class="profile-heading">${this.l.moonDetails}</h3><dl>
      ${row(this.l.moonPhase, this.formatMoonPhase(current))}
      ${row(this.l.moonMovement, current.rising ? this.l.rising : this.l.setting)}
      ${row(this.l.moonPeriods, this.formatMoonPeriods(this.data))}
      ${event ? row(this.l[event.kind], this.formatClock(event.time, zone)) : ""}
    </dl></section>`;
  }

  renderSupermoonNight() {
    const { supermoon_night, zone } = this.data;
    if (!supermoon_night) return "";
    const format = night => night?.periods.length
      ? night.periods.map(([start, end]) => `${this.formatClock(start, zone)}–${this.formatClock(end, zone)}`).join(" · ")
      : this.l.noMoonPeriods;
    const values = this.comparison
      ? this.comparisonTable([[
        this.l.supermoonNight, format(supermoon_night), format(this.comparison.supermoon_night),
      ]], this.l.supermoonNight)
      : `<dl>${row(this.l.supermoonNight, format(supermoon_night))}</dl>`;
    return `<section><h3 class="profile-heading">${this.l.supermoon} · ${this.formatMoonDateTime(supermoon_night.time, zone)}</h3>${values}</section>`;
  }

  renderData() {
    const { day, today, phase_limits } = this.data;
    const other = this.comparison;
    const twilight = this.showTwilight && Array.isArray(phase_limits);
    const waitingForMoon = this.wantsMoonPath && (!this.data.moon_path || (other && !other.moon_path));
    const panoramas = [this.data.panorama_id, other?.panorama_id].filter(Boolean);
    const pairedPaths = other && (this.mode === "sun" || this.wantsMoonPath || (this.showPanorama && panoramas.length));
    const hasPeaks = this.data.peaks?.length || other?.peaks?.length;
    const overlay = other && !pairedPaths;
    const legend = `<div class="legend"><span><i class="tone-direct"></i>${this.l.direct}</span>${overlay ? "" : `<span><i class="tone-nautical"></i>${this.l.profile}</span>`}
      <span>${this.l.sunPath} (${this.l.sunCenter})${overlay ? ` · ${escape(this.primary.name)}` : ""}</span>
      ${this.wantsMoonPath ? `<span><i class="moon-path-key"></i>${this.l.moonPath}</span>` : ""}
      ${this.config.show_moon ? `<span class="moon-key"><i></i>${this.l.moon}</span>` : ""}
      ${twilight ? phaseOrder.slice(0, -1).reverse().map(phase =>
        `<span><i class="tone-${phase}"></i>${this.l[phase]}</span>`).join("") : ""}</div>`;
    let plot = `<p class="statusbox" role="status">${this.l.loading}</p>`;
    if (!waitingForMoon) {
      const geometry = this.chartGeometry(other ? [this.data, other] : [this.data]);
      plot = pairedPaths ? `<div class="horizon-pair">${[this.primary, this.secondary].map((profile, i) =>
        `<section><h3 class="profile-heading">${escape(profile.name)}</h3>${this.chart(twilight, geometry, i)}</section>`).join("")}</div>`
        : this.chart(twilight, geometry, 0, overlay);
      plot += legend + (overlay ? this.profileLegend() : "");
    }
    const credits = new Set();
    if (this.showPanorama) {
      for (const id of panoramas) {
        const panorama = this.panoramas.get(id)?.value;
        if (!panorama?.attribution) continue;
        const license = /CC BY 4\.0/i.test(panorama.license)
          ? ' · <a href="https://creativecommons.org/licenses/by/4.0/" target="_blank" rel="noopener noreferrer">CC BY 4.0</a>'
          : panorama.license ? ` · ${escape(panorama.license)}` : "";
        credits.add(escape(panorama.attribution) + license);
      }
    }
    const panoramaFailed = this.showPanorama && panoramas.some(id => this.panoramas.get(id)?.error);
    return `<header><h2>${this.title}</h2><span class="date">${this.formatDate(day.date)}</span></header>
      ${this.profileControls()}
      <div class="controls"><div class="view-modes" role="group" aria-label="${this.l.viewMode}">
        ${Object.entries(horizonViews).map(([mode, label]) => toggler(mode, this.l[label], mode === this.mode)).join("")}</div>
        ${toggler("show-twilight", this.l.showTwilight, this.showTwilight)}
        ${hasPeaks ? toggler("show-peaks", this.l.showPeaks, this.showPeaks) : ""}
        ${panoramas.length ? toggler("show-panorama", this.l.showPanorama, this.showPanorama) : ""}</div>
      ${this.dateControls(this.selectedDate ?? today, ...this.dateBounds())}
      ${plot}
      ${this.showPeaks && hasPeaks ? '<p class="peak-description" aria-live="polite"></p>' : ""}
      ${credits.size ? `<p class="panorama-credit">${[...credits].join(" · ")}</p>` : ""}
      ${panoramaFailed ? `<p class="panorama-credit" role="status">${this.l.panoramaFailed}</p>` : ""}
      ${this.renderConditions()}
      ${this.renderMoonDetails()}
      ${this.renderSupermoonNight()}`;
  }
}

class YearCard extends SolarCard {
  // Save before every draw, including the loading view when switching years.
  sections = new Map();

  draw() {
    for (const section of this.shadowRoot.querySelectorAll("details[data-section]")) {
      this.sections.set(section.dataset.section, section.open);
    }
    super.draw();
  }

  section(key, title, content) {
    return `<details class="year-section" data-section="${key}" ${this.sections.get(key) === false ? "" : "open"}>
      <summary>${title}</summary>${content}</details>`;
  }

  mode = "clock";
  evening = "20:00";
  getGridOptions() { return { columns: 12, min_columns: 6, rows: "auto" }; }
  getCardSize() { return 10; }

  connectedCallback() {
    super.connectedCallback();
    this.timer = setInterval(() => {
      if (!this.data || this.pending) return;
      const today = localDate(Date.now(), this.data.zone);
      if (today === this.today) return;
      if (this.data.days[this.index].date === this.today) this.year = Number(today.slice(0, 4));
      this.refresh();
    }, 60000);
  }

  async load() {
    return this.loadProfiles("year", this.year ? { year: this.year } : {});
  }

  applyData(result) {
    const selected = this.data?.days[this.index]?.date;
    const followsToday = !selected || selected === this.today;
    super.applyData(result);
    this.year = this.data.year;
    this.today = this.data.today;
    this.index = Math.max(0, this.data.days.findIndex(day => day.date === (followsToday ? this.today : selected)));
    this.similar = null;
    this.updateSimilarDay();
  }

  handleClick(event) {
    const action = event.target.dataset.action;
    if (action === "clock" || action === "duration") {
      this.mode = action;
      this.draw();
      this.shadowRoot.querySelector(`[data-action="${action}"]`)?.focus();
    } else if (action === "prev" || action === "next") {
      this.select(this.index + (action === "prev" ? -1 : 1));
      this.shadowRoot.querySelector(`[data-action="${action}"]`)?.focus();
    } else if (action === "today") {
      this.select(this.data.days.findIndex(day => day.date === this.today));
    } else if (action === "season") {
      this.select(Number(event.target.dataset.index));
    } else if (action === "day-plot") {
      const plot = event.target.getBoundingClientRect();
      if (plot.width) this.select(Math.floor((event.clientX - plot.left) / plot.width * this.data.days.length));
    } else super.handleClick(event);
  }

  handleChange(event) {
    if (event.target.dataset.field === "year") {
      this.year = Number(event.target.value);
      this.data = null;
      this.refresh();
    } else if (event.target.dataset.field === "evening") {
      if (event.target.value) this.evening = event.target.value;
      this.draw();
      this.shadowRoot.querySelector('[data-field="evening"]')?.focus();
    } else if (event.target.dataset.field === "day") {
      const selected = this.data.days.findIndex(day => day.date === event.target.value);
      if (selected !== -1) this.select(selected);
    } else super.handleChange(event);
  }

  select(index) {
    this.index = Math.max(0, Math.min(this.data.days.length - 1, index));
    this.updateSimilarDay();
    this.draw();
  }

  async updateSimilarDay() {
    const day = this.data.days[this.index];
    const key = `${day.date}:${this.primary.id}:${this.secondary?.id ?? ""}`;
    if (this.similar?.key === key && !this.similar.lookups.some(lookup => lookup.error)) return;
    const profiles = [[this.primary, day]];
    if (this.comparison) profiles.push([this.secondary, this.comparison.days[this.index]]);
    const batch = { key, lookups: profiles.map(([, value]) => ({ dark: value.totals.direct === 0 })) };
    this.similar = batch;
    await Promise.all(profiles.map(async ([profile], i) => {
      const lookup = batch.lookups[i];
      try {
        lookup.result = await request(this._hass, "similar_sun", { date: day.date, profile_id: profile.id });
      } catch (error) {
        lookup.error = true;
      }
      const output = this.shadowRoot.querySelector(`[data-similar-result="${i}"]`);
      if (batch === this.similar && output) output.textContent = this.similarDayValue(i);
    }));
  }

  similarDayValue(index = 0) {
    const { error, result, dark } = this.similar.lookups[index];
    if (error) return this.l.lookupFailed;
    if (result === undefined) return this.l.loading;
    if (!result) return dark ? this.l.noSunFound : this.l.noMatch;
    const label = this.comparison && dark ? `${this.l.nextSunDate} · ` : "";
    return `${label}${this.formatDate(result.date, true)} · ${this.formatDuration(result.duration)}`;
  }

  chart() {
    const { days } = this.data;
    const compared = this.comparison?.days;
    const left = 39, right = 606, top = 10, bottom = 404;
    const width = (right - left) / days.length;
    const max = compared ? 14400 * Math.max(1, Math.ceil(Math.max(...days.concat(compared).map(day => day.totals.direct)) / 14400))
      : this.mode === "duration" ? Math.max(86400, ...days.map(day => day.end - day.start)) : 86400;
    const y = seconds => bottom - seconds / max * (bottom - top);
    const paths = Object.fromEntries(legendOrder.map(key => [key, []]));
    const section = (index, begin, end, color) => {
      if (end <= begin) return;
      const x1 = f(left + index * width), x2 = f(left + (index + 1) * width);
      const y1 = f(y(begin)), y2 = f(y(end));
      paths[color].push(`M${x1},${y1}H${x2}V${y2}H${x1}Z`);
    };
    if (!compared) days.forEach((day, index) => {
      if (this.mode === "clock") {
        for (const [,, phase, direct, clockStart, clockEnd, shade] of day.bands) {
          section(index, clockStart, clockEnd, tone(phase, direct, shade));
        }
      } else {
        const sums = Object.fromEntries(legendOrder.map(phase => [phase, 0]));
        for (const [start, end, phase, direct, , , shade] of day.bands) {
          sums[tone(phase, direct, shade)] += end - start;
        }
        let baseline = 0;
        for (const key of [...phaseOrder, "terrain_shade", "direct"]) {
          section(index, baseline, baseline + sums[key], key);
          baseline += sums[key];
        }
      }
    });
    const grids = [];
    for (let hour = 0; hour <= Math.floor(max / 3600); hour += 4) {
      const v = f(y(hour * 3600));
      grids.push(`<path class="grid" d="M${left},${v}H${right}"/><text class="axis" x="${left - 6}" y="${Number(v) + 4}" text-anchor="end">${String(hour).padStart(2, "0")}</text>`);
    }
    const months = [];
    const useEveryMonth = (this.getBoundingClientRect().width || 600) >= 490;
    days.forEach((day, index) => {
      const month = Number(day.date.slice(5, 7));
      if (!day.date.endsWith("-01") || (!useEveryMonth && month % 2 === 0)) return;
      const label = new Intl.DateTimeFormat(this.locale, {
        month: "short", timeZone: "UTC",
      }).format(new Date(day.date + "T12:00:00Z"));
      months.push(`<text class="axis" x="${f(left + index * width + 2)}" y="${bottom + 20}">${escape(label)}</text>`);
    });
    const seasons = this.data.seasons.map(event => {
      const index = days.findIndex(day => day.date === event.date);
      const mark = f(left + (index + .5) * width);
      const kind = event.kind.endsWith("_equinox") ? "equinox" : "solstice";
      return `<path class="season-line ${kind}" d="M${mark},${top}V${bottom}"/>
        <rect class="hit" x="${mark - 3}" y="${top}" width="6" height="${bottom - top}" data-index="${index}" data-action="season">
          <title>${this.l[event.kind]} · ${this.eventTime(event)}</title></rect>`;
    });
    const cursor = f(left + (this.index + .5) * width);
    const directLine = (series, index) => `<path class="annual-line${index ? " secondary" : ""}" d="${series.map((day, i) =>
      `${i ? "L" : "M"}${f(left + (i + .5) * width)},${f(y(day.totals.direct))}`).join("")}"/>`;
    const series = compared ? [days, compared].map(directLine).join("")
      : legendOrder.slice().reverse().map(key => `<path class="tone-${key}" d="${paths[key].join("")}"/>`).join("");
    return `<svg class="year-plot" viewBox="0 0 620 ${bottom + 35}" aria-label="${compared ? `${this.l.graph} · ${this.l.direct}` : this.l.graph}">
      ${grids.join("")}
      ${series}
      <path class="cursor" d="M${cursor},${top}V${bottom}"/>
      ${months.join("")}
      <rect class="hit" x="${left}" y="${top}" width="${right - left}" height="${bottom - top}" data-action="day-plot"/>
      ${seasons.join("")}
    </svg>`;
  }

  eventTime(event) {
    const date = this.formatDate(event.date, true);
    return event.time == null ? date : `${date} · ${this.formatClock(event.time, this.data.zone)}`;
  }

  countdown(days) {
    return days === 0 ? this.l.today : `${days} ${days === 1 ? this.l.daySingle : this.l.dayPlural}`;
  }

  yearRows(rows, label) {
    if (this.comparison) return this.comparisonTable(
      rows.map(([key, fmt]) => [key, fmt(this.data), fmt(this.comparison)]), label);
    return `<dl>${rows.map(([key, fmt]) => row(key, fmt(this.data))).join("")}</dl>`;
  }

  eventHighlights(similar) {
    if (!this.data.events) return "";
    const names = list => list.map(event => this.l[event.kind] + (event.time && !("value" in event)
      ? " · " + this.formatClock(event.time, this.data.zone) : "")).join(" · ") || this.l.none;
    const rows = [
      [this.l.todayEvents, data => names(data.events.today_events)],
      [this.l.nextEvents, ({ events }) => {
        if (!events.next_event_date) return "—";
        return `${names(events.next_events)}<span class="event-date">${this.formatDate(events.next_event_date, true)}
          · ${this.countdown(events.days_to_next_event)}</span>`;
      }],
    ];
    if (this.comparison) rows.push([this.l.similarSun, data => similar(data === this.data ? 0 : 1)]);
    return `<div class="year-events">${this.yearRows(rows, this.l.nextEvents)}</div>`;
  }

  milestones() {
    const keys = ["shortest_sun", "longest_sun", "earliest_first_sun", "latest_first_sun",
      "earliest_last_sun", "latest_last_sun", "largest_gain", "largest_loss",
      "last_before_winter", "first_after_winter"];
    const format = (event, data) => {
      if (!event) return "—";
      const value = event.time != null
        ? this.formatClock(event.time, data.zone, data.days.find(day => day.date === event.date)?.end)
        : event.kind.startsWith("largest_") ? this.formatDelta(event.value) : this.formatDuration(event.value);
      return `${this.formatDate(event.date)} · ${value}`;
    };
    const rows = keys.filter(key => this.data.records?.[key] || this.comparison?.records?.[key])
      .map(key => [this.l[key], data => format(data.records[key], data)]);
    return rows.length ? this.yearRows(rows, this.l.localEvents) : `<p>${this.l.noSun}</p>`;
  }

  renderData() {
    const { days, next_seasons } = this.data;
    const compared = this.comparison;
    const day = days[this.index];
    const [hour, minute] = this.evening.split(":").map(Number);
    const time = hour * 3600 + minute * 60;
    const lastEvening = series => {
      const match = series.findLast(item => item.bands.some(([,,, direct, start, end]) => direct && start <= time && time < end));
      return match ? this.formatDate(match.date) : "—";
    };
    const currentYear = Number(this.today.slice(0, 4));
    const yearOptions = [currentYear - 1, currentYear, currentYear + 1]
      .map(year => `<option ${year === this.year ? "selected" : ""}>${year}</option>`).join("");
    const numbers = new Intl.NumberFormat(this.locale, { maximumFractionDigits: 1 });
    const hours = seconds => `${numbers.format(seconds / 3600)} ${this.l.hour}`;
    const percent = new Intl.NumberFormat(this.locale, {
      style: "percent", maximumFractionDigits: 1,
    });
    const shade = data => {
      const reference = data.clear_horizon ?? data.daylight;
      return hours(data.terrain_shade) + (reference > 0 ? ` · ${percent.format(data.terrain_shade / reference)}` : "");
    };
    const annualRows = [
      [this.l.annualSun, data => hours(data.totals.direct)],
      [this.l.annualDaylight, data => hours(data.totals.clear_horizon ?? data.totals.daylight)],
      [this.l.terrain_shade, data => shade(data.totals)],
      [this.l.sunlessDays, data => String(data.sunless_days ?? "—")],
    ];
    const annual = this.yearRows(annualRows, this.l.yearTotals);
    const seasons = `<dl>${next_seasons.map(event => row(this.l[event.kind],
      `${this.eventTime(event)}<span class="event-date">${this.countdown(event.days)}</span>`)).join("")}</dl>`;
    const evening = `<dl>${row(this.l.evening, `<input type="time" data-field="evening" aria-label="${this.l.evening}" value="${this.evening}">`)}
        ${compared ? "" : row(this.l.lastEvening, lastEvening(days))}</dl>
        ${compared ? this.comparisonTable([[this.l.lastEvening, lastEvening(days), lastEvening(compared.days)]], this.l.eveningSun) : ""}`;
    const selectedSeason = day.date === this.today ? null : this.data.seasons.find(item => item.date === day.date);
    const similar = i => `<span data-similar-result="${i}" aria-live="polite">${this.similarDayValue(i)}</span>`;
    const match = compared ? ""
      : `<dl><div class="row"><dt>${this.similar.lookups[0].dark ? this.l.nextSunDate : this.l.similarSun}</dt>
        <dd>${similar(0)}</dd></div></dl>`;
    return `<header><h2>${this.title}</h2></header>
      ${this.profileControls()}
      <div class="controls">
        ${compared ? `<strong>${this.l.dailySun}</strong>` : toggler("clock", this.l.clock, this.mode === "clock") + toggler("duration", this.l.duration, this.mode === "duration")}
        <span class="spacer"></span><label>${this.l.year} <select data-field="year">${yearOptions}</select></label>
      </div>
      ${this.dateControls(day.date, days[0].date, days.at(-1).date, currentYear === this.year)}
      ${this.chart()}
      ${compared ? this.profileLegend() : ""}${this.legend(Boolean(compared))}
      ${selectedSeason ? `<dl>${row(this.l[selectedSeason.kind], this.eventTime(selectedSeason))}</dl>` : ""}
      ${this.eventHighlights(similar)}
      ${match}
      ${this.section("totals", `${this.l.yearTotals} ${this.year}`, annual)}
      ${this.section("seasons", this.l.seasons + (compared ? " · " + escape(this.primary.name) : ""), seasons)}
      ${this.section("records", `${this.l.localEvents} ${this.year}`, this.milestones())}
      ${this.section("evening", this.l.eveningSun, evening)}`;
  }
}

const CARDS = Object.entries({
  "terrain-sun-today": TodayCard, "terrain-sun-horizon": HorizonCard, "terrain-sun-year": YearCard,
});
window.customCards ??= [];
for (const [type, component] of CARDS) {
  if (!customElements.get(type)) customElements.define(type, component);
  if (!window.customCards.some(card => card.type === type)) {
    window.customCards.push({
      type,
      get name() {
        return `Terrain Sun · ${TYPES[type][isNorwegian(pickerLanguage()) ? 0 : 1]}`;
      },
      preview: true,
      get documentationURL() {
        return `https://github.com/stboee/ha-terrain-sun${isNorwegian(pickerLanguage()) ? "#kort" : "/blob/main/README.en.md#cards"}`;
      },
    });
  }
}
