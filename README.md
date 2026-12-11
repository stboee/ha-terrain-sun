# Terrain Sun

[Read this guide in English](README.en.md)

Se når terrenget slipper sola til der du bor. Én Home Assistant-integrasjon gir entiteter for direkte sol og tre dashboardkort. Beregningene kjører lokalt i Home Assistant.

## Installer i Home Assistant

Krever Home Assistant **2026.11.2** eller nyere.

1. Åpne **Innstillinger → Marketplace → Legg til fra lenke**. Koble til GitHub hvis Home Assistant ber om det.
2. Legg til `https://github.com/stboee/ha-terrain-sun` og installer **Terrain Sun**.
3. Legg til **Terrain Sun** under **Innstillinger → Enheter og tjenester**. Velg et profilnavn og last opp en [PeakFinder ZIP-pakke eller horisontfil](#horisontfilen).
4. Last inn Home Assistant-fanen på nytt etter oppsettet. Rediger dashboardet, åpne **Legg til kort → Etter kort** og søk etter **Terrain Sun**.

For en første gjennomgang kan du bruke [eksempelprofilen fra Øyer](examples/horizon.txt), basert på vinkelverdier fra PeakFinder. Eksempelfilen bruker plasseringen i Home Assistant.

Marketplace henter oppdateringer fra GitHub Releases. Start Home Assistant på nytt når Marketplace ber om det. Terrengprofilen ligger i integrasjonens konfigurasjon og følger med ved oppdatering.

## Terrengprofiler

Åpne **Innstillinger → Enheter og tjenester → Terrain Sun → Konfigurer på nytt**. Der kan du legge til en navngitt profil, gi en profil nytt navn, oppdatere horisontfilen eller fjerne en profil.

- Menyvalget **Velg standardprofil** styrer kort som står på **Følg standardprofil**. Du kan også bruke entiteten **Standardprofil for kortene** (`select.terrain_sun_default_profile`). Finn den under **Innstillinger → Enheter og tjenester → Entiteter**, eller legg den på dashboardet i et **Entiteter**-kort.
- **Profil** og **Sammenlign med** i kortet gjelder den visningen. Velg eventuelt startverdier i kortredigeringen, eller angi profil-ID-er i YAML med `profile` og `compare_profile`. Valg gjort i selve visningen gjelder mens kortet er åpent.
- Hver profil får en egen enhet med sensorer for sol, måne og terrengskygge. Eksempel for Hjemme er `binary_sensor.terrain_sun_hjemme_direct_sun` og `sensor.terrain_sun_hjemme_direct_duration`. Et nytt visningsnavn beholder de samme ID-ene.

Ved oppdatering fra versjoner med én profil blir terrengdataene lagt i **Hjemme** (eller **Home** ved andre språk). Terrengsensorene får profilspesifikke entitets-ID-er. Oppdater eventuelle manuelle referanser til gamle ID-er i automasjoner og dashboard.

### Horisontfilen

#### Last ned fra PeakFinder

1. Åpne [PeakFinder](https://www.peakfinder.com/) og velg utsiktspunktet der du vil beregne horisonten.
2. Velg **Export → Horizon for Stellarium** («Horisont for Stellarium») og last ned ZIP-pakken.
3. Last opp hele ZIP-pakken i Terrain Sun. For en eksisterende profil velger du **Rediger profil / importer terrengdata** og deretter profilen. Se gjennom antall horisontpunkter, topper og panoramafliser før du lagrer.
4. Åpne **Lokal horisont**. **Vis topper** og **Vis panorama** dukker opp når profilen har de aktuelle dataene. Trykk på en toppmarkør for å vise navnet og vinklene. Panoramaet bruker kalibreringen i `landscape.ini`. Ved sammenligning vises profilene i hver sin graf når panorama er slått på.

Du kan også laste opp bare `horizon.txt`, eller legge til toppnavn med én `gazetteer.*.utf8`-fil på en eksisterende profil. Bruk **Legg til profil** for et annet utsiktspunkt. Utsiktspunktets høyde over havet kan legges inn som metadata på profilen.

#### Eksporter en profil

Velg **Konfigurer på nytt → Eksporter profil som ZIP**, velg profil og trykk **Last ned profilen som ZIP**. ZIP-filen inneholder `horizon.txt`, `profile.json` og eventuelle toppnavn i `gazetteer.utf8`. Profiler med panorama inkluderer PNG-flisene og `landscape.ini` med bildevinkler og kreditering.

Importer ZIP-filen direkte med **Legg til profil** eller **Rediger profil / importer terrengdata**. La profilnavnet stå tomt når du legger til en profil for å bruke navnet fra ZIP-filen. Du kan endre navnet i bekreftelsen. Ved import til en eksisterende profil erstatter ZIP-filen alle terrengdata og høyden over havet. Eksporten lagrer de faktiske koordinatene, også når de opprinnelig kom fra Home Assistant.

Velg **Konfigurer på nytt → Eksporter horisontfil**, velg profil og trykk **Last ned horizon.txt**. Filen inneholder vinkelpunktene som brukes i beregningen, utsiktspunktets koordinater og eventuell oppgitt høyde over havet.

#### Lag `horizon.txt` selv

Lagre filen som ren tekst i UTF-8. Skriv **azimut først og horisontens høydevinkel etterpå**, begge i grader. Bruk én linje per målepunkt, mellomrom eller tabulator mellom tallene og punktum som desimalskilletegn. `#` innleder en kommentar.

```text
# Azimut  Høydevinkel
0         8.0
90        3.5
180      12.0
270       5.0
```

- Azimut går med klokka fra nord (`0°`), via øst (`90°`) og sør (`180°`) til vest (`270°`). `360°` er også nord. Hvis du oppgir både `0°` og `360°`, må høydevinkelen være lik.
- Høydevinkelen går fra `−90°` til `90°`. `0°` er vannrett, og negative verdier ligger under vannrett.
- Oppgi minst tre ulike retninger og hold avstanden mellom naboretningene under `180°`, også over nord. Terrain Sun interpolerer lineært mellom punktene.

Terrain Sun bruker utsiktspunktets koordinater hvis de står på en kommentarlinje, for eksempel `# 61.27 N, 10.41 E`. Uten koordinater bruker integrasjonen plasseringen i Home Assistant. Alle profiler bruker tidssonen fra Home Assistant.

## Kort

| Kort | Innhold | Type i YAML |
|---|---|---|
| **Sol og måne i dag** | Døgnstripe, solperioder, dagslengde, terrengskygge, lysfaser og måneforhold for valgt dato. Starter på dagens dato, som også viser solstatus og neste overgang. | `custom:terrain-sun-today` |
| **Lokal horisont** | Terrengprofil, sol- og månebaner og vinkelverdier. Velg mellom **Utsnitt**, **360°**, **Solbane** og **Månebane**. | `custom:terrain-sun-horizon` |
| **Solåret** | Årsgraf i klokkeslett- og varighetsvisning, årssummer, neste solverv og jevndøgn, neste dato med tilsvarende soltid og kveldssol ved valgt klokkeslett. | `custom:terrain-sun-year` |

Alle tre kortene har et **Språk**-valg i kortredigeringen. **Auto** (`language: auto`) er standard og bruker norsk når brukerspråket i Home Assistant er norsk, ellers engelsk. Velg **English** (`language: en`) eller **Norsk** (`language: nb`) for å overstyre språket per kort. Integrasjonsmenyer og entitetsnavn følger språket i Home Assistant.

Med **Sammenlign med** bruker begge profiler samme dato eller år. **Sol og måne i dag** viser to døgnstriper på samme klokkeakse, tidspunkter og en forskjell i direkte soltid. **Lokal horisont** legger de to terrenglinjene oppå hverandre i **Utsnitt** og **360°**, med solbanen fra hovedprofilen. **Solbane** og **Månebane** viser to paneler med identiske akser. **Solåret** viser to kurver for daglig direkte soltid og sammenligner årssummene. På smale kort vises profilverdiene under hverandre innen hver rad.

I **Sol og måne i dag** sammenlignes direkte soltid med dagen før, dagen etter og datoene nøyaktig sju dager før og etter valgt dato. **Måneforhold** viser alltid dato og lokalt klokkeslett for neste fullmåne og nymåne etter valgt kalenderdag. For andre datoer enn i dag vises også månefasen og belyst andel ved lokal kl. 12, måneperioder over terrenget og klokkeslettet hvis fullmåne eller nymåne inntreffer på datoen. I profilsammenligning vises måneperiodene for begge profiler.

**Måneforhold** viser også avstand fra jordas sentrum til månens sentrum, tilsynelatende diameter og relativ lysstyrke for alle datoer. Dagens verdier beregnes for nå, andre datoer for lokal kl. 12. Diameter og lysstyrke sammenlignes med en referanseavstand på 384 400 km. Lysstyrken beskriver effekten av avstanden ved samme månefase.

En fullmåne får merket **Supermåne** når avstanden ligger i den nærmeste tidelen av spennet mellom perigeum og apogeum rundt fullmånen. Fullmåneraden viser da verdiene fra fullmåneøyeblikket og tidspunktet månen er nærmest jorda. **Lokal horisont** viser når månen er over terrenget utenom dagslys, fra kl. 12 på valgt dato til kl. 12 neste dag, kvelden før og kvelden på supermånedatoen. [Definisjon hos Timeanddate](https://www.timeanddate.com/astronomy/moon/super-full-moon.html)

**Neste gang det er så lyst** sammenligner samlet direkte soltid for valgt dato med dagene etter neste solverv. Kortet viser datoen som ligger nærmest ved første tilbakekomst til omtrent samme soltid. Har valgt dato ingen direkte sol, viser kortet første kommende dato med direkte sol, innen ett år.

**Årssummer** gjelder valgt kalenderår. Mulig direkte sol er beregnet for klar himmel. Andelen i terrengskygge er tiden terrenget skjuler sola, delt på tiden øvre solrand er over en fri horisont på 0°. Begge beregningene bruker samme refraksjonsmodell. Årsgrafen markerer solverv og jevndøgn i valgt år. Nedtellingen viser neste forekomst av hver hendelse fra i dag, i lokale kalenderdager. Datoene beregnes med Astronomy Engine og vises i tidssonen til Home Assistant.

Kort kan også legges til med typen i tabellen. Etter en oppdatering laster du inn Home Assistant-fanen på nytt. Integrasjonen registrerer kortfilen automatisk, også når dashboardressurser styres fra YAML. En eksisterende YAML-oppføring med `/terrain_sun/terrain-sun.js` og typen `module` kan brukes videre.

### Innstillinger for Lokal horisont

| Visning | Utsnitt |
|---|---|
| **Utsnitt** | Terreng og solbane rundt retningen der sola står høyest. |
| **360°** | Terreng og solbane rundt hele kompasset, med høydeaksen tilpasset terrengprofilen og solas toppunkt. |
| **Solbane** | Hele solbanen for valgt døgn, også under terrenget. Begge aksene tilpasses banen og terrengprofilen i utsnittet. |
| **Månebane** | Solbanen for valgt døgn og en sammenhengende lilla månebane mellom to nordpasseringer. |

Solbanen går fra lokal midnatt til neste midnatt. I **Månebane** velger kortet runden som inneholder nåtid for dagens dato, og midnatt ved starten av datoen for andre dager. Kurven kan bruke posisjoner fra nabodøgn for å dekke hele kompasset. En åpen ring viser midnattsposisjonen på kurven. Pek på ringen for å se dato og klokkeslett. Ved en bane som bare dekker deler av kompasset, vises månebanen for valgt døgn.

**Vis skumring** er et eget valg i alle fire visninger. Fargebåndene vises innenfor grafens eksisterende gradgrenser. Aksene og kurvene beholder posisjon og skala når du veksler. Solbanen viser solsentrum, mens periodene med direkte sol beregnes ved øvre solrand mot terrenget.

Velg innstillingene i den visuelle kortredigeringen, eller bruk de tilsvarende YAML-feltene.

| Innstilling | Felt i YAML | Standard og virkemåte |
|---|---|---|
| Grafhøyde | `graph_height` | Høy (`tall`). Velg eventuelt Kompakt (`compact`) eller Normal (`normal`). |
| Nedre og øvre gradgrense | `min_elevation`, `max_elevation` | Gjelder **Utsnitt** og **360°**. Tomme felt skaleres automatisk. Lås begge for å sammenligne datoer med samme målestokk. |
| Startvisning | `horizon_view` | Utsnitt (`area`). De andre valgene er 360° (`circle`), Solbane (`sun`) og Månebane (`moon`). Eldre kort med `fixed_sun: true` eller aliaset `center_sun: true` åpner i **Solbane** dersom `horizon_view` ikke er angitt. |
| Vis skumring | `show_twilight` | Av ved åpning. Båndene bruker samme astronomiske grenser og farger som **Solåret**. |
| Vis månen | `show_moon` | Av. Viser en markør for månens nåværende posisjon på dagens dato når den er innenfor figuren. **Månebane** vises uavhengig av denne innstillingen. Måneposisjonene beregnes lokalt med [Astronomy Engine](https://pypi.org/project/astronomy-engine/). |

Når du viser én profil med **Vis månen** eller **Månebane**, får du en tabell med sol og måne for dagens dato. **Terrenghøyde** er vinkelen opp til terrenglinjen ved azimuten i den aktuelle kolonnen. **Over terrenget nå** viser om øvre rand når over terrenglinjen i den retningen.

For dagens dato viser **Måneforhold** belyst andel av måneskiven, om månen er tiltakende eller avtakende, om den stiger eller synker og når øvre månerand er over terrenget. Ved ny- eller fullmåne i dag vises klokkeslettet for hendelsen.

### Skjermbilder

Kortene er vist i Home Assistant med [eksempelprofilen fra Øyer](examples/horizon.txt) og en flat profil på 0° ved samme utsiktspunkt.

#### Sol og måne i dag

<img src="docs/images/sol-i-dag.webp" width="600" alt="Sol- og måneforhold for Bokfinkvegen og en flat horisont, med datoene for neste fullmåne og nymåne">

#### Lokal horisont

<img src="docs/images/lokal-horisont.webp" width="600" alt="Lokal horisont med to terrengprofiler på samme akse">

#### Solåret

<img src="docs/images/solaret.webp" width="600" alt="Solåret med to kurver for daglig direkte sol og årssummer per profil">

## Entiteter og beregninger

- Entitetene følger profilens utsiktspunkt og Home Assistants lokale dato, også når du velger en annen dato eller profil i et kort. Døgnvarighetene gjelder hele det lokale kalenderdøgnet.
- Binærsensoren **Direkte sol** viser om øvre solrand er over terrengprofilen. Sensoren **Neste overgang for direkte sol** gir et tidsstempel for første overgang innen utgangen av neste lokale døgn, når en slik overgang finnes.
- Tidsstemplene for **Neste start med direkte sol** og **Neste slutt på direkte sol** viser første kommende overgang i hver retning. De kan brukes direkte i tidsutløsere. [Tidsutløsere i Home Assistant](https://www.home-assistant.io/triggers/time/)
- **Dagslys i terrengskygge nå** er på når øvre solrand har passert 0° etter refraksjon og terrenget skjermer sola. **Dagslys i terrengskygge i dag** summerer disse periodene i minutter.
- **Månen over terrenget nå** følger øvre månerand. **Neste gang månen kommer over terrenget** og **Neste gang månen går under terrenget** gir egne tidsstempler. **Månetid over terrenget i dag** summerer periodene i minutter.
- Tidsstemplene søker fram til slutten av neste lokale døgn. En sammenhengende periode som krysser midnatt gir én periode. En overgang utenfor det beregnede tidsrommet vises som **Ukjent**.
- Sensorer gir dagens direkte soltid og dagslengde ved fri horisont i minutter, samt solas geometriske høyde, azimut og terrenghøyden i solretningen. Nåverdiene oppdateres omtrent hvert minutt.
- Terrengprofilen interpoleres lineært rundt hele kompasset. Solposisjonen følger NOAA/Meeus-modellen. Direkte sol bruker tilsynelatende øvre solrand med standard refraksjon og en solradius på 0,26667°. Standard soloppgang og solnedgang bruker −0,833° geometrisk solhøyde. Skumringsgrensene er −6°, −12° og −18°.
- Modellen søker etter kryssinger i trinn på ett minutt og beregner tidspunktet for kryssinger mellom søkepunktene til nærmeste hele sekund. Svært korte perioder kan falle mellom søkepunktene. Beregnet direkte soltid er summen av alle synlige perioder i døgnet. Tider vises i lokal tid, mens varigheter beregnes i faktisk medgått tid.
- Tidene beskriver terrengskygge ved utsiktspunktet. Faste hindringer inngår slik de er representert i horisontprofilen. Observert direkte sol vil også avhenge av skydekke og lokale hindringer.

Solarberegningen er basert på [NOAA Solar Calculator](https://gml.noaa.gov/grad/solcalc/calcdetails.html). Den reelle horisontprofilen må passe til stedet du ønsker å beregne for.

## Versjonsbeskrivelser

Legg til `docs/releases/v<VERSJON>.md` med endringene for brukerne i samme commit som oppdaterer `version` i manifestet. Publiseringen bruker teksten fra filen i både Git-taggen og GitHub-releasen. [Publiserte versjoner](https://github.com/stboee/ha-terrain-sun/releases)
