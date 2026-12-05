# SPEC – Mitt Maskinkök
<!-- PLATS: /SPEC.md (repo-roten) -->
<!-- SYFTE: Klistra in denna fil i valfri AI-chatt så vet den exakt hur sajten
     fungerar och hur nya filer ska skrivas. Version 1.0 · 2026-07-07 -->

## 🤖 FÖR AI-CHATTAR: SÅ UTFORMAS RECEPT (läs detta FÖRST)

Om denna spec klistrats in i en AI-chatt och användaren ber om ett RECEPT
eller en MATRÄTT – följ EXAKT dessa regler (fullständig mall med
HTML-skelett + maskinlista finns i /RECEPT-CHATT.md, men reglerna nedan
räcker för korrekta svar):

### RECEPT (svara med komplett HTML-fil, inget annat)
1. SVENSKA överallt. Gram (g) för allt, vätskor får även dl. ALDRIG cups/oz.
2. Kortordning: (ev. .warn-varning) → 🧾 Ingredienser → 🥣 Gör så här →
   💡 Tips. INGEN NÄRINGSTABELL – sajten live-räknar näring & pris själv
   ur sin ingrediensdatabas (näring i inklistrade recept RADERAS av roboten).
3. Obligatorisk metadata i <head>:
   <meta name="recept:namn" content="...">
   <meta name="recept:emoji" content="...">
   <meta name="recept:beskrivning" content="... X portioner, ~Y kcal/portion.">
   <meta name="recept:taggar" content="tagg1, tagg2, tagg3">
   <meta name="recept:maskiner" content="Roll: Maskin · Program, tid | Roll2: ...">
4. Ingredienstabellen: BLÖTAST ÖVERST (vätska i bakmaskinen först).
   Kolumner: ENDAST Ingrediens | Mängd. Inga priser. Vanliga svenska
   varunamn ("Vetemjöl", "Turkisk yoghurt 10%", "Mjölk 3%").
5. Stegen: <ol><li>, ETT moment/steg, max 2 meningar, tider som "⏱ 25 min".
   Beskrivande text hör till beskrivningen – ALDRIG i ingredienstabellen.
6. Maskinsteg: .machine-step-ruta FÖRE stegen (maskin + EXAKT program +
   tid + kort .why). Använd ENDAST maskiner/program ur maskindatabasen
   (https://tokke2.github.io/recept/json/maskindatabas.json) – hitta
   ALDRIG på program. Osäker? Skriv "Manuellt läge".
7. Sista raden före </body>: <script src="../assets/site.js"></script>
8. Klassnamn som MÅSTE användas: .card, .machine-step (.prog/.why),
   .warn, .tip, .alt, .total (se befintliga recept som facit).

### MATRÄTT (tallrik av flera delar – svara med tabell + JSON)
1. Bygg STOR SATS (3–6 portioner) – sajten har portionsjusterare.
2. JSON-post för json/matratter.json:
   { "id": "namn-med-bindestreck", "namn": "...", "emoji": "🍽️",
     "blandad": false,   ← true om allt serveras ihopblandat (gryta)
     "delar": [ { "fil": "receptfil.html", "g": 600 },
                { "fil": "ing:ingrediens-id", "g": 300 },
                { "fil": "fri:Namn:kcal,protein,kolh,fett", "g": 500 } ] }
   (fri: = näring per 100 g, används när recept saknas – rätten kan
   publiceras direkt utan receptkoppling)

## VAD DETTA ÄR

En statisk sajt på GitHub Pages (gratis) med matlagningsmaskiner och recept.

- **Live:** https://tokke2.github.io/recept/
- **Repo:** https://github.com/Tokke2/recept (användare: Tokke2, repo: recept, branch: main)
- **Databas-URL (för AI):** https://tokke2.github.io/recept/json/maskindatabas.json
- Ingen server, ingen byggprocess – rena HTML/CSS/JS/JSON-filer.
- Uppladdning = dra in filer på GitHub → Commit → live inom ~1 min.

## FILSTRUKTUR

```
/                           (repo-roten)
├── index.html              Startsida/portal v4 (🎨 färgstark design):
│                              HERO med levande gradient (heroskift-animation,
│                              14s, stängs av vid prefers-reduced-motion) +
│                              4 svävande matemojis (.flyt f1–f4) + logga.
│                              Livestatistik #heroStats: receptantal (GitHub
│                              API) + maskinantal + TOTALT programantal.
│                              HUVUDKORTEN färgkodade per sida (--mc: recept=
│                              röd, maskiner=teal, generator=lila, varor=
│                              orange, förslag=blå, status=grön) med färgad
│                              ikonplatta (color-mix + @supports-reserv) och
│                              dekorcirkel som växer vid hover. MASKINBANDET
│                              färgkodat per maskinTYP (samma TYPTEMA som
│                              maskindatabas.html: färg + emoji), länkar till
│                              maskindatabas.html#MASKIN-ID (hash-öppning),
│                              emoji-reserv om bild saknas, typ-pill i färg.
│                              Features med färgad vänsterkant + ikonplatta,
│                              steg-cirklar med gradient, sitemapgrupper med
│                              färgad toppkant + emoji-rubriker. MÖRK footer
│                              (mörkblå gradient, guldlänkar). 📱 MOBIL: 2-
│                              kolumns huvudkort (1 kolumn <380px), mindre
│                              ikonplattor, dämpade flyt-emojis. ⚠️ BEVARADE
│                              ANKARE (får ej tas bort): .topnav (site.js
│                              hoppar över egen meny), .hero .tagline (hem.js
│                              hälsning), .main-cards (hem.js veckans recept-
│                              sektion ankras efter), #heroStats, #machineBand,
│                              #pwaInstallBtn (app.js).
├── recept.html (samlingen) 🗂️ KATEGORIER: recepten grupperas automatiskt
│                              (Husdjur/Sylt/Saft & dryck/Glass/Snacks/Bröd/Deg/
│                              Bakning/Efterrätt/Varmrätter/Övrigt) via prioriterad
│                              ordlista mot taggar+namn (KAT_ORD – specifikt före
│                              generellt, "saftig" triggar ej saft). Standardvyn
│                              visar rubriker per kategori; kategoripiller
│                              filtrerar. Kombinerbart med maskinflikarna & sök.
│  📐 FULLBREDD men CENTRERAT (användarens regel, 2026-10): alla
│     sidor har "FULLBREDD men CENTRERAT"-CSS sist i <style>:
│     innehållet växer med skärmen (max-width: min(1460px, 95vw))
│     och margin auto !important garanterar centrering överallt.
│     Fullbleed-hero-sidor (index/recept) breddar CONTAINERN
│     (.wrap/.nav-cards) istället – heron täcker fortsatt hela
│     bredden. Receptsidorna via design.css: min(1150px, 94vw)
│     (läsvänligt tak) + centrerings-garanti.
│  🎨 V2-POLISH (alla sidor, 2026-10): recept/matratter/ingredienser/
│     forslag/status har appendad "V2-POLISH"-CSS sist i <style>
│     (ändrar ALDRIG html/JS): tema-gradient-header med emoji-mönster
│     per sida (recept=röd, maträtter=teal, varor=orange, förslag=blå,
│     status=grön) + theme-color-meta, hover-lyft på knappar, fokus-
│     ringar (a11y), 📱 mobilblock (fullbreddsknappar, tabell-skroll i
│     kortet, 16px-inputs stoppar iOS-zoom), prefers-reduced-motion.
│     assets/design.css: centralt mobilblock för ALLA recept-/rätt-
│     sidor (padding/h1/tabeller/hero/machine-step skalas) – recept-
│     filerna ändras aldrig (Centralt-principen).
├── maskindatabas.html      Maskindatabas med programförslag ("vad ska du laga?")
│                              🛒 MULTIBUTIK (användarens regel "bara dom som
│                              betalar"): butiksknappar genereras ur affiliate.
│                              json→partners – ENDAST aktiv:true visas. Exakt
│                              produktlänk ur maskinens "butiker"-objekt
│                              ({"netonnet":"https://..."}) vinner → "Köp hos X";
│                              annars ÄRLIG sökknapp "Sök hos X" via sok_mall
│                              ({q}=varumärke+modell, URL-kodad). Länkar HITTAS
│                              ALDRIG PÅ. deeplink_mall ({url}) = nätverkets
│                              spårningsomslag (Adtraction/Awin) – läggs på
│                              centralt när kontot är godkänt, aldrig i maskin-
│                              filerna. ✏️-dialogen har 🏬-textarea ("butik:
│                              https://..."-rader, endast https accepteras) som
│                              sparar m.butiker. Amazon går ASIN-vägen som förut.
│                              Partners i registret: amazon(aktiv), netonnet/
│                              komplett/philips/ninja (inaktiva tills nätverks-
│                              konton godkänts – se /business/-rapporten).
│                              🎨 DESIGN v2 (färgglad + mobilanpassad):
│                              header med flerfärgsgradient, emoji-mönster och
│                              📊 live-statistik (antal maskiner/program/total-kW).
│                              🖼️ MASKINGALLERI ersätter flikraden: rutnät med
│                              färgkodade kort (färg+emoji per maskinTYP via
│                              TYPTEMA: riskokare=teal 🍚, airfryer=orange 🍟,
│                              glassmaskin=rosa 🍦, bakmaskin=brun 🍞 osv),
│                              bild med emoji-reserv, programantal och 📖
│                              receptantal per kort. Klick (även Enter/Space,
│                              role=button) → detaljkortet visas + .vald-ram.
│                              🔍 GALLERISÖK (namn/typ/alias) + 🎨 TYPFILTER-
│                              knappar (byggs ur maskinernas typer). Detalj-
│                              kortet: färgad toppkant i typfärgen, 🔍
│                              PROGRAMSÖK i kort med >6 program (filtrerar
│                              tabellrader live). 📱 MOBIL: programtabellen
│                              blir staplade programkort (display:block +
│                              thead döljs, rader = färgkantade kort),
│                              2-kolumns galleri, bild centreras. Rekommen-
│                              dationen har 👀 Visa maskin-knappar (alternativ
│                              klickbara). showMachine finns kvar (bakåt-
│                              kompatibel → visaMaskin); hash-öppning
│                              #maskin-id orörd; ✏️-redigering, Amazon-ASIN,
│                              maskinrecept-rutan och rekommendationsmotorn
│                              oförändrade.
├── generator.html          ⛔ PENSIONERAD (användarens beställning 2026-10):
│                              gamla receptgeneratorn är INAKTIVERAD – filen är
│                              nu en hänvisningssida (noindex + auto-redirect
│                              6 s → nytt-recept.html) så gamla bokmärken inte
│                              ger 404. ALLA interna länkar ompekade till
│                              nytt-recept.html: site.js-menyn ("Skapa" 📝),
│                              index.html (topnav/huvudkort/steg-text/footer/
│                              sitemapgrupp), recept.html-navkortet, manifest-
│                              genvägen, sitemap.xml. Småtexter om "generatorn"
│                              i maskin-import/ingredienser omskrivna.
├── maskin-import.html      Lägg till maskin via produktlänk (Amazon m.fl.):
│                              genererar json-mall + 💾 SPARA DIREKT PÅ SAJTEN
│                              (via spara.js, lösenordsskyddat) – skriver både
│                              json/maskiner/ID.json OCH maskiner-index.json →
│                              maskinen syns automatiskt i databasen, recept-
│                              flikarna, generatorn och maskinförslagen.
│                              Produktlänken sparas som "kop"-länk (affiliate-
│                              taggas automatiskt om affiliate.json är ifylld).
│                              🎨 DESIGN v2 (färgglad + mobilanpassad): lila→
│                              orange gradient-header med 🤖-emojimönster och
│                              stegvisare (1 Klistra in → 2 Roboten fixar →
│                              3 Klart ~2 min). 🤖-knappen = stor gradient-
│                              "robotknapp" med undertext (fullbredd). 🎨 TYP-
│                              VÄLJARE: 10 färgglada emoji-knappar (typgrid)
│                              istället för rå dropdown – synkar den DOLDA
│                              <select id="type"> så all gammal kod (parseUrl-
│                              gissning, build) funkar orört; gissad typ
│                              markeras i griden (typRita efter parseUrl).
│                              👀 FÖRHANDSGRANSKNING: kort som visar hur
│                              maskinen ser ut i databasen (emoji+namn+kW-chip+
│                              ASIN-chip+id-chip) byggs live i build(). Manuella
│                              läget ligger i <details> (hopfällt som förut).
│                              Kortens toppkant färgkodad per steg (lila/blå/
│                              grön). 📱 MOBIL: fullbreddsknappar, 3-kolumns
│                              typgrid, inputmode=numeric på effekt.
│                              Robotkö-flödet (maskin-ko.txt), ASIN-igen-
│                              känningen och spara-flödet HELT oförändrade.
├── stod.html               💚 STÖDSIDAN v2 (2026-10-11, användarens order
│                              "inga tiers"): Audiobro-inspirerad färgdesign
│                              (grön→orange→guld-hero, flytande logga, glans-
│                              animation – prefers-reduced-motion respekteras).
│                              INGA nivåpaket – istället 💰 BELOPPSVÄLJARE
│                              (chips 25/50/100/200 + eget fält) där beloppet
│                              följer med in i BÅDE Swish-länken (amount,
│                              editable:true) och PayPal-URL:en (/NNSEK).
│                              Swish: QR/app-länk – numret ALDRIG i klartext,
│                              läses ur donation.json. Ko-fi (tokke2, månads-
│                              stöd). 📱 STICKY SNABBRAD på mobil (≤720px,
│                              Swish/PayPal/Ko-fi; flyttas ovanför PWA-botten-
│                              flikarna via display-mode:standalone). ÄKTA
│                              livestatistik ur recept-/maskinindex – INGA
│                              påhittade betyg/givarsiffror (ärlighetsprincip).
│                              FAQ, fördelning (~55/25/20), slut-CTA. Helt
│                              responsiv (clamp-typografi, auto-fit-grids).
│                              Länkad från footer-raden (site.js 💖-pill),
│                              startsidan och sitemap-roboten.
├── status.html             Hälsokontroll: testar recept/metadata/bilder/energi/maskiner live
├── ratter/                 🍽️ EN .html-FIL PER MATRÄTT (egen sida likt recepten).
│                              Byggs AUTOMATISKT av matratter.html vid sparning
│                              (id.html). Innehåller ENDAST metadata (ratt:namn/
│                              emoji/delar "fil:gram|ing:id:gram") – assets/ratt.js
│                              ritar allt & räknar näring/pris LIVE. Ändra aldrig
│                              för hand – redigera via matratter.html (spara med
│                              samma namn = sidan uppdateras; 🗑️ tar bort båda).
│                              sw.js cachar ratter/ som receptsidor (offline).
├── matratter.html          🍽️ MATRÄTTER (i toppmenyn): slå ihop recept till
│                              kompletta rätter – t.ex. stekt kyckling + kokt ris
│                              + sås. Ange MÄNGD i gram av varje del → näring &
│                              pris räknas ihop LIVE (varje recepts ingrediens-
│                              tabell läses och räknas per gram mot ingrediens-
│                              databasen, alias-medveten). Delarnas mängder kan
│                              ändras direkt i tabellen. 🥫 MAT-MARKERADE
│                              INGREDIENSER (fält "mat":true, 🍽️ Mat-kryssruta i
│                              ✏️-dialogen på ingredienser.html, orange 🍽️-pill)
│                              är också valbara delar – t.ex. tacosås som sås,
│                              färdigris, sallad – näring per gram direkt ur
│                              databasen (id "ing:<id>"). Sparas i
│                              json/matratter.json via __MK_SPARA (lösenords-
│                              skyddat); besökare ser rätterna, endast admin
│                              sparar/tar bort (egen dialog, aldrig confirm).
│                              ✏️ REDIGERA: knappen på varje rätt laddar den i
│                              byggaren (mängder ändras i tabellen, ✕ tar bort
│                              delar, dropdownen lägger till nya recept/varor) –
│                              spara med SAMMA namn = rätt + egen sida uppdateras.
│                              🔧 SKAPA OM SIDAN: listan HEAD-kollar varje rätts
│                              egna sida – 404 (sidan misslyckades sparas/togs
│                              bort manuellt) → orange 🔧-knapp återskapar den
│                              ur JSON-datan (kollaSidor/skapaOmSida).
│                              ⚡ DIREKTÖPPNING (som recepten): nysparad rätts
│                              sida läggs i SW:ns sid-cache (cachaDirekt) →
│                              öppnas OMEDELBART i ny flik efter sparning,
│                              nätet tar över när Pages byggt om (~1 min).
│                              ✍️ FRIA DELAR (publicera UTAN recept): fällbar
│                              sektion – skriv namn + näring/100 g själv →
│                              delen sparas som "fri:Namn:kcal,prot,kolh,fett"
│                              i delens fil-fält. Ingen receptkoppling behövs;
│                              rätt kan byggas av enbart fria delar och/eller
│                              🥫 mat-varor. tolkaFri() i redigering/listning,
│                              ratt.js renderar fri:-delar (utan länk, 0 kr).
│                              Ändras ett recept/pris räknas rätterna om
│                              automatiskt vid nästa sidladdning.
├── ingredienser.html       🥫 INGREDIENSDATABASEN (i toppmenyn): sök-/sorterbar
│                              tabell över alla ingredienser (pris kr/kg, näring
│                              per 100 g) + LÄGG TILL DIREKT PÅ SIDAN:
│                              1) Butikslänk (Willys/Hemköp/ICA) → skrivs till
│                                 json/ingrediens-lankar.txt via spara.js
│                                 (lösenordsskyddat) → Actions-roboten hämtar
│                                 riktigt jämförpris + näring → ingredienser.json.
│                                 🌱 EGENODLAD-kryssruta vid importen (och i ✏️-
│                                 dialogen): näring från butiken, pris = 0 kr,
│                                 namn får "hemodlad", grön 🌱-pill i listan.
│                                 🌐 ALLA BUTIKER STÖDS (ej bara Willys/Hemköp/ICA):
│                                 övriga (Gymgrossisten, Coop, tillverkare...) läses
│                                 GENERISKT av fetch_generisk(): JSON-LD Product +
│                                 og:title/itemprop-pris + näring ur "per 100 g"-
│                                 zon i sidtexten. Vikt ur namnet ("4 x 1 kg" även
│                                 med text emellan) → kr/kg; utan vikt = styckpris
│                                 + varning. 🍫 SMAKVARIANTER: kolumn-per-smak-
│                                 tabeller (hitta_varianter) → "varianter"-fält
│                                 [{smak,kcal,protein,kolhydrat,fett}] på posten;
│                                 HUVUDVÄRDEN = SNITT över smakerna. Ingrediens-
│                                 sidan visar "🍫 N smaker"-knapp → expanderbara
│                                 ↳-underrader med varje smaks egen näring.
│                                 TVÅ SMAKTABELL-MÖNSTER: A) kolumn-per-smak
│                                 (Gymgrossisten; Per 100g/Portion-rubriker
│                                 filtreras), B) EGEN tabell per smak med smak-
│                                 namn i rubrik före (Tyngre; "Vassle "-prefix
│                                 strippas, dubbletter slås ihop). Vikt letas
│                                 även i SIDTEXTEN ("5x900g"/"900 gram x 5" –
│                                 hela sidan, React-sidor är stora) + pris ur
│                                 "price":"..."-state. Verifierat: Gymgrossisten
│                                 Whey-80 4×1 kg → 299,75 kr/kg · 32 smaker;
│                                 Tyngre Vassle Mix&Match XL → 1799 kr/4,5 kg =
│                                 399,78 kr/kg · 42 smaker (Vaniljdrömmar 395/75,
│                                 Kladdkaka 384/71, Nougatpralin 381/68...).
│                                 LÄNKEN SPARAS på posten ("lank") + 🔗-ikon.
│                              2) Manuellt formulär → skrivs direkt till
│                                 json/ingredienser.json. Uppdaterar befintlig
│                                 ingrediens vid samma namn/id.
│                              ✅ MARKERA & TA BORT: kryssrutor per rad + "Ta bort
│                                 markerade" (lösenordsskyddat, bekräftelsedialog).
│                              ✏️ REDIGERA PER RAD: penna på varje rad → dialog med
│                                 alla fält (namn/märke/pris/näring) + BUTIKSLÄNK-
│                                 fält. 🔗 = länk kopplad, ⛓️‍💥 = saknas (klistra
│                                 in i dialogen → varan ingår i månatliga pris-
│                                 uppdateringen). Endast Willys/Hemköp/ICA-länkar
│                                 accepteras. Sparas lösenordsskyddat.
│                              🔄 MÅNATLIG PRISUPPDATERING: knappen "Uppdatera
│                                 priser via länkarna" lägger auto-länkarna
│                                 (Willys/Hemköp/ICA) i importkön → roboten hämtar
│                                 färska priser → slår igenom i alla recepts
│                                 live-kalkyl. Referenslänkar (andra butiker)
│                                 hoppar över. Spärr: 1 gång/månad.
│                              🔗 VALFRI BUTIKSLÄNK: ✏️-dialogen accepterar alla
│                                 https-länkar (Systembolaget, tillverkare...) som
│                                 klickbar REFERENSLÄNK; endast Willys/Hemköp/ICA
│                                 prisuppdateras automatiskt. Länkfältet på sidan
│                                 guidar andra butiker till ✏️ (kopierar länken).
│                              0️⃣ NOLL-OK: kryss i ✏️-dialogen "varan har verkligen
│                                 0 kcal" (vatten, salt...) → ⚠️-varning för
│                                 0-värden döljs (fält: noll_ok). Utan kryss visas
│                                 ⚠️ vid pris/kcal = 0 i listan.
│                              🛡️ GITHUB-FEL FIXAT: spara.js gör 3 försök med
│                                 färsk sha vid 409-konflikt (roboten hann ändra
│                                 filen). Ta bort-dialogen är egen (ej confirm som
│                                 Brave blockerar).
│                              🖱️ HÅRT-KLICK-REGEL (alla dialoger): stängning vid
│                                 klick utanför kräver att musen BÅDE trycks ned
│                                 OCH släpps på bakgrunden. Textmarkering som
│                                 släpps utanför rutan stänger ALDRIG (mousedown-
│                                 target spåras). Gäller ingrediens-/ta bort-/
│                                 lösenordsdialogerna.
├── forslag.html            💡 FÖRSLAGSLÅDAN: besökare föreslår funktioner/recept
│                              och röstar 👍. Förslag = GitHub Issues (label
│                              "förslag", inskick via förifylld issue-länk –
│                              kräver GH-konto). Röster = Abacus-räknare
│                              (idea-NUMMER), en röst per webbläsare. ENDAST
│                              ÖPPNA issues visas – stäng issuen på GitHub när
│                              förslaget är byggt = det försvinner ur listan
│                              automatiskt (historikrad med antal byggda +
│                              länk visas under). Sorteras efter röster.
│                              INSKICKSMETOD styrs av json/forslag.json:
│                              "metod": "epost" (AKTIVT – med platshållarskydd:
│                              FYLL-I-adress → github-reserv tills riktig e-post angetts i
│                              sajten flyttar från GitHub. Byt metod = aktivera).
├── nytt-recept.html        🎨 DESIGN v2 (färgglad + mobilanpassad): teal→grön→
│                              orange gradient-header med 📝🍳-emojimönster och
│                              stegvisare (1 Klistra in → 2 Analysera → 3 Justera
│                              & spara). 🔍 Analysera = stor fullbredds-gradient-
│                              knapp med undertext. Korten färgkodade per steg
│                              (teal/orange) med numrerade cirklar (.knr).
│                              Maskinraderna = kort med ram+hover istället för
│                              listrader. ➕-panelen (expanel) grön→blå gradient-
│                              bakgrund med emoji-labels. resBox pop-animeras vid
│                              varje analys (.visad). ⚠️ INLINE-FELRUTA (#srcFel,
│                              visaFel/doljFel) ersätter ALLA alert() i besökar-
│                              flödet (tom textarea/ingen träff/spara-modul
│                              saknas → röd hint-ruta, döljs vid lyckad analys).
│                              📱 MOBIL: fullbreddsknappar, mindre textarea,
│                              mrow radbryter. ALL parser-/maskinmatchnings-/
│                              programvals-/sparlogik OFÖRÄNDRAD.
│                           ➕ KOPPLA FLER MASKINER: utöver auto-förslagen kan
│                              man BLÄDDRA bland ALLA maskiner i databasen och
│                              koppla dem i KEDJA med eget moment per steg
│                              ("Blenda basen: Ninja Detect · BlendSense" →
│                              "Spinn efter 24 h frys: CREAMi · Glass"). Fritt
│                              antal; ✕ tar bort; momenten hamnar i recept:
│                              maskiner-metan OCH maskinsteg-rutorna. Dubblett-
│                              skydd mot förslagen (samma maskin+program).        📝 NYTT RECEPT VIA INKLISTRING: klistra in recept som TEXT
│                              eller HTML-KOD → parsas i webbläsaren → färdig fil i
│                              standardutformningen (mk-std-v4) med metadata, taggar
│                              och MASKINFÖRSLAG (matchar hela maskinparken, bocka
│                              i/ur) → förhandsgranskning → ladda ner → ladda upp
│                              till recept/. Roboten rör inte filen (redan standard).
│                              🧮 NÄRING TAS BORT VID INKLISTRING (användarens
│                              regel): näringstabeller/-sektioner i inklistrade
│                              recept SLÄNGS (arNaringstabell: ≥2 av kcal/protein/
│                              kolh/fett-etiketter; textläget slänger hela
│                              "Näringsvärde:"-sektionen) – live-kalkylen räknar
│                              ALLTID om mot ingrediensdatabasen istället.
│                              Samma regel i konvertera.py (naringstabell
│                              BORTTAGEN loggas). 🎯 PROGRAMVAL (användarens
│                              HÅRDA regel): INGREDIENSLISTAN ÄR ALDRIG MED I
│                              MATCHNINGEN – matchtext = titel+beskrivning+steg,
│                              ings exkluderas helt ("Turkisk yoghurt" som vara
│                              kan aldrig ge Yoghurt-programmet). Säkert val
│                              ENDAST om a) TITELN pekar ut programmet (även
│                              sammansatt: "AnanasKAKA" → Kaka, suffixmatch)
│                              eller b) programnamnet står EXPLICIT i stegen
│                              ("Kör Yoghurt-programmet"). ALLT annat med
│                              konkurrerande kandidater → orange dropdown
│                              "❓ Osäker – vilket program menas?" så
│                              ANVÄNDAREN väljer. Samma ings-exkludering i
│                              maskinmatch.js (receptsidor): rubriker inne i
│                              🧾 Ingredienser-kortet hoppas över.
│                              🔧 MASKINRUBRIK-SEKTIONER i parseText
│                              (lantbröds-fixen): rader som "Bakmaskin –
│                              1,5 h" / "🔥 Air Fryer" (kort rad, maskinord,
│                              ingen mening) växlar till STEG-läge och blir
│                              egna steg → stegMaskiner hittar maskin+tid;
│                              raderna hamnar ALDRIG i ingredienstabellen.
│                              🔁 DUBBLETT-SKYDD i steg-läget: ingrediens-
│                              rader som UPPREPAS ("Lägg i: vatten 245 g...")
│                              buntas till ETT steg ("Lägg i: vatten, tomater,
│                              ...") istället för skräprader. 🧮 SUMMARADER
│                              ("Deg – ca 700 g"/"Sats: 1000 g") → aldrig
│                              tabellen. EMOJI: titeln vinner med suffixmatch
│                              ("lantBRÖD"→🍞, "ananasKAKA"→🍰) före text-
│                              matchningen. 👣 Segment-tid: totalt→ankarsteg→
│                              FÖRSTA tiden i segmentet; alias-suffix inkl
│                              -et ("våffeljärnet"). 🧱 TYDLIGARE GENERERAD
│                              LAYOUT: steg-kopplade maskiner får sin ruta
│                              VID SITT STEG i byggda filen – <ol> delas med
│                              start=N+1 (samma mönster som 📍-placeringen i
│                              redigera.js); maskiner utan steg-koppling
│                              ligger kvar överst.
│                              👣 STEG-FÖR-STEG-MASKINVAL (användarens regel):
│                              recept med FLERA maskiner får varje maskin
│                              kopplad till SITT steg (stegMaskiner): steg som
│                              nämner maskin (modellnamn ELLER vardagsord:
│                              "crockpotten"/"riskokaren"/"multikokaren", med
│                              böjningssuffix) blir ANKARE; ankarets segment =
│                              steget + följande steg tills nästa maskin nämns.
│                              Tid ur segmentet ("totaltiden blir 11 h" vinner
│                              över "5 min") skrivs in i maskinrutan/metan
│                              istället för programmets standardtid.
│                              crockpot/slow cooker = ALIAS_PROG → Långkok
│                              (säkert: en crockpot ÄR ett långkok).
│                              🍲 ALIAS-KARTAN (uppdaterad när riktiga
│                              maskiner köptes): crockpot/slow cooker →
│                              crock-csc063x (Crock-Pot CSC063X 7,5 L, 320 W,
│                              LÅG/HÖG/Varmhållning – verifierat mot produkt-
│                              spec); köttslicer/skärmaskin/slicer →
│                              vevor-sus420 (VEVOR köttslicer 340 W, 0–15 mm).
│                              YASHE-torken (400 W ur Amazon-titeln, robotens
│                              1000W-gissning rättad) delar torkautomat-alias
│                              med WMF (wmf-snacktogo behåller aliaset –
│                              syskonlogiken tar YASHE vid dubbelbokning).
│                              ⏱ RIMLIGHETSSPÄRR: 3+ h får ALDRIG hamna på
│                              snabb-/autoprogram (riskokaren kan ALDRIG få
│                              "koka kyckling 11 h") – långkoksprogram gynnas,
│                              annars ❓-dropdown. Två maskiner av samma typ
│                              (Midea+Yum Asia är båda riskokare): andra
│                              omnämnandet tar det LEDIGA syskonet. Steg-
│                              maskiner visas med grön 👣 Steg N-etikett,
│                              förbockas alltid, momentet blir "Steg N".
│                              Helhetsmatchningen fyller på med maskiner som
│                              inte redan tagits av ett steg.
│                              📝 INGREDIENS ≠ BESKRIVNING:
│                              beskrivande meningar (verb/skiljetecken/>7 ord,
│                              t.ex. "Häll i 200 g mjöl och rör om.") hamnar
│                              ALDRIG i ingredienstabellen utan i beskrivningen;
│                              uttrycklig "Beskrivning:"-rubrik stöds också.
├── manifest.json           PWA-manifest (installerbar app)
├── sw.js                   Service worker: offline + injicerar site.js i recept som saknar den.
│                              ⚡ DIREKTÖPPNING: nytt-recept.html lägger nysparade
│                              recept i SW:ns sid-cache (cachaDirekt) → receptet
│                              öppnas OMEDELBART efter sparning (öppnas auto i ny
│                              flik), nätet tar över när Pages byggt om (~1 min)
├── SPEC.md                 Denna fil
├── .github/workflows/
│   ├── autofix-recept.yml  AUTO-KONVERTERARE (se nedan)
│   ├── backup-ingredienser.yml  🗄️ Veckobackup av ingrediensdatabasen
│   └── maskin-import.yml + maskin-robot.py  🤖 MASKINIMPORT-ROBOT:
│                           maskin-import.html lägger produktlänk(ar) i
│                           json/maskin-ko.txt (💾 lösenordsskyddat) → roboten
│                           bygger KOMPLETT maskinfil automatiskt. EN RAD = EN
│                           MASKIN, raden får ha FLERA länkar (Amazon +
│                           tillverkarsida) som kombineras: Amazon ger ASIN/
│                           köplänk (Amazon SCRAPAS ALDRIG – namn via URL-slug
│                           + DuckDuckGo-POST-söktitel), TILLVERKARSIDAN ger
│                           namn (og:title; generiska titlar som "Startseite"
│                           förkastas), 🖼️ PRODUKTBILD (og:image, logga-filter,
│                           sparas som images/ID.jpg – aldrig från Amazon) och
│                           📖 MANUAL-PDF (href-sökning; hittas den läses
│                           PROGRAMNAMNEN ur PDF:en med pypdf mot programord-
│                           lista sv/en/de, märkta "SE MANUALEN"). Övrigt:
│                           varumärke (35 kända), modell (regex), typ (13
│                           nyckelordstyper), effekt (W), tillverkarens hemsida
│                           (domän-karta), manualslib/manuals.plus-sökningar.
│                           ✏️ MASKINREDIGERING PÅ SAJTEN: penna på varje
│                           maskinkort → dialog (namn/effekt/kapacitet/
│                           📝 FRITEXT (valfri, blå ruta på kortet)/köp-/
│                           manual-/tillverkarlänk), sparas lösenordsskyddat
│                           via spara.js till json/maskiner/. Program
│                           redigeras på GitHub. "alias"-fält i maskinfiler
│                           ("Ninja FlexDrawer") används av receptkopplingen
│                           OCH maskinlank.js. Startsidans band visar
│                           maskintyp istället för "0 program" när program
│                           saknas.
│                           MANUAL-JAKT I 3 STEG: 1) PDF på tillverkarsidan,
│                           TILLVERKARENS DOMÄN PRIORITERAS ALLTID FÖRST
│                           även i söksteg 2–3 (nr 1-regeln),
│                           2) DDG "märke modell manual filetype:pdf" (PDF:er
│                           verifieras med %PDF-huvud), 3) DDG-manualsida
│                           (manualslib/manuals.plus) – riktiga direktlänkar,
│                           ALDRIG sök-platshållare. TOMT UTELÄMNAS HELT
│                           (användarens beställning): ingen manual → ingen
│                           bruksanvisningslänk alls; inga program → INGEN
│                           program-nyckel, ingen varningstext, inga plats-
│                           hållare (maskindatabas.html döljer tabellen,
│                           generator.html hanterar maskiner utan program).
│                           Titlar städas (HTML-tecken, "| Sajtnamn" bort).
│                           NAMN = "Tillverkare Modell – Typ" när båda hittats;
│                           extra DDG-sökrunda på ASIN när modell/effekt saknas.
│                           ENDAST AMAZON-LÄNK RÄCKER: roboten letar upp
│                           tillverkarens produktsida SJÄLV (DDG-sök, träffen
│                           måste ligga på tillverkardomän; butiker/prisjakt/
│                           sociala filtreras). 📐 SPECS auto-extraheras (mått
│                           cm, vikt kg, volym L, hastigheter, temp-spann,
│                           antal program, volt) → egenskaper-chips. PROGRAM
│                           MED typ "Ur manualen" ÄNDRAS ALDRIG av robotar
│                           utan användarens godkännande (även gamla robot-
│                           gissningar uppgraderas bara om HELA listan är
│                           gissad). maskindatabas.html visar ⚡ effekt (kW/W)
│                           + 🥛 kapacitet ALLTID först bland egenskaperna.
│   ├── sjalvlakning.yml + sjalvlakning.py  🩹 SJÄLVLÄKNINGSROBOT
│                           (natt 04:15 UTC + push + manuell): gör sajten
│                           SJÄLVSTYRD. 1) ⚡ effekt_w saknas → fylls ur central
│                           reservtabell (13 kända maskiner) eller typstandard
│                           (märkt UPPSKATTAD). 2) ⚡ ENERGIDATA PER RECEPT
│                           BERÄKNAS AUTOMATISKT: recept som saknas i energi.json
│                           får poster ur recept:maskiner-metan (maskin-id via
│                           namn/modell/alias-matchning, tid ur metan "3:00 h"→
│                           180 min/spann→snitt, annars programmets standardtid;
│                           aldrig vild gissning). 3) 🖼️ trasiga bildvägar rättas
│                           (jpg/png/webp-ändelser). 4) 🗑️ sökmotor-verifierings-
│                           filer i recept/ tas bort (hör hemma i roten).
│                           5) 🍽️ MATRÄTTSSIDOR: rätt i matratter.json utan sin
│                           ratter/<id>.html → sidan byggs automatiskt (samma
│                           metadata-skelett som byggRattSida); föräldralösa
│                           sidor (rätten borttagen ur JSON) städas. Triggern
│                           lyssnar även på push av json/matratter.json →
│                           sidan finns inom ~30 sek efter sparning (extra
│                           skyddsnät bakom matratter.html:s direktbygge).
│                           Befintliga sidor skrivs ALDRIG över.
│                           Skriver ALDRIG över befintliga värden. Logg:
│                           backup/sjalvlakning-LOGG.md.
│   ├── sprak-robot.yml + sprak-robot.py  🌐 SPRÅKROBOT: förgenererar
│                           översättningar → OMEDELBART språkbyte. SKÖRDAR
│                           alla texter (HTML-sidor: synlig text + title +
│                           placeholder/title/alt/aria-label + metas; maskin-
│                           filer: namn/typ/egenskaper/viktigt/program;
│                           ingrediensnamn), filtrerar skräp (filnamn, rena
│                           priser, koder), översätter ENDAST NYA fraser via
│                           gtx (⁂-buntar, backoff 5/15/45s vid 429, partiell
│                           körning OK – resten tas nästa natt) och lägger
│                           till i json/sprak/*.json. RÖR ALDRIG befintliga/
│                           handrättade fraser. Trigger: natt 03:30 UTC +
│                           push av recept/maskiner/sidor + manuell.
│   └── maskin-underhall.yml + maskin-underhall.py  🔧 VECKOUNDERHÅLL
│                           (måndagar 05:00 svensk tid + manuellt): för varje
│                           maskin – hämtar SAKNAD bild från tillverkarsidan,
│                           jagar SAKNAD manual (3-stegsjakten), tar bort/
│                           ersätter DÖDA länkar (HEAD-koll). 🥣 PROGRAM:
│                           ägarens/manualens program RÖRS ALDRIG – men listor
│                           som HELT består av robot-gissningar/platshållare
│                           (typ Standardprogram/Ej ifyllt, "ROBOT-FÖRIFYLLT",
│                           ❓-poster) får UPPGRADERAS: manual-PDF hittad →
│                           riktiga programnamn ersätter gissningarna; ingen
│                           manual → platshållarna TAS BORT (tomt syns aldrig).
│                           FÖRBÄTTRAR ENDAST – skriver aldrig över data som
│                           ägaren lagt in själv. Logg:
│                           backup/maskin-underhall-LOGG.md.
│                           Uppdaterar maskiner-index.json + committar images/;
│                           kön töms till #KLAR-kommentarer. Trigger: push på
│                           maskin-ko.txt + manuell (workflow_dispatch).
├── assets/                 CENTRALA MODULER (styr ALLA sidor – ändra här, aldrig per sida)
│   ├── site.js             LADDAREN: enda raden en sida behöver. Laddar övriga moduler + kontrollerar metadata.
│   │                          Injicerar även central favicon (images/logo-mark.svg)
│   │                          + logotypmärket i toppmenyns brand-länk
│   ├── logo.svg            Hel logotyp: märke + ordbild "MITT MASKINKÖK" + tagline (tryckfärdig vektor)
│   ├── print.css           A4-utskriftsformat för alla sidor
│   ├── logg.js             📼 SVARTA LÅDAN (alla sidor, laddas FÖRST av
│   │                          modulerna): loggar ALLT lokalt för felsökning –
│   │                          alla klick (element+text+position), inmatning
│   │                          (fält + längd, ALDRIG innehåll; lösenord/nycklar
│   │                          alltid "•••(dolt)"), sidladdningar/hash/online,
│   │                          ALLA JS-fel med stack, console.error/warn,
│   │                          misslyckade fetch-anrop (url/status/ms).
│   │                          Ringbuffert 400 poster i localStorage (mk-logg) –
│   │                          överlever omladdning = ser vad som hände FÖRE
│   │                          kraschen. Skickas ALDRIG någonstans (helt lokal).
│   │                          PANEL: ?logg=1 i adressen ELLER tryck L 5 ggr
│   │                          snabbt → live-logg med filter (💥 Bara fel...),
│   │                          ⬇️ Exportera (mk-logg.json → klistra in i chatten
│   │                          för felsökning), 🗑️ Rensa. API: __MK_LOGG
│   │                          .notera(typ,data)/.hamta()/.exportera()/.rensa()
│   ├── felrapport.js       🚨 FELRAPPORT-ROBOTEN (alla sidor, efter logg.js):
│   │                          besökares JS-fel/promise-krascher mailas ANONYMT
│   │                          till admin via Web3Forms (samma nyckel som
│   │                          Förslagslådan, forslag.json → web3forms_nyckel;
│   │                          tom nyckel = helt passiv). → Admin ser krascher
│   │                          han aldrig själv upplevt. Skydd: max 1 rapport/
│   │                          webbläsare/DYGN, buntar 5 fel (8 s), samma fel
│   │                          aldrig 2 ggr (hash i localStorage), brusfilter
│   │                          (ResizeObserver/NetworkError/tillägg), aldrig
│   │                          personligt innehåll. API: __MK_FELRAPPORT
│   │                          .rapportera(msg, fil, stack)
│   ├── stadare.js          🧹 LOCALSTORAGE-STÄDAREN (alla sidor, osynligt
│   │                          underhåll): rensar besökarnas lagring automatiskt
│   │                          MAX 1 gång/7 dagar, i requestIdleCallback (aldrig
│   │                          i vägen). 1) Per-recept-nycklar (kock-/recept-/
│   │                          mk-bock:/mk-smak:/mk-kalla:/mk-port:/mk-rport:/
│   │                          mk-rbland:) vars fil INTE längre finns (fillistan
│   │                          ur GitHub-API:t recept/+ratter/) tas bort.
│   │                          2) Översättningscacher >300 kB halveras.
│   │                          3) Okända mk-nycklar (döda funktioner) städas.
│   │                          SKYDD: VITLISTA (lang/token/tema/logg m.fl. röres
│   │                          ALDRIG), API-fel → ingen städning alls (hellre
│   │                          ostädat än fel-raderat), allt loggas i Svarta
│   │                          lådan. Nya per-fil-prefix? Lägg till i FILPREFIX!
│   ├── print.js            🖨️-knappen (skapas automatiskt)
│   ├── app.js              PWA-registrering + 📤 delningsknapp + FAB-meny.
│   │                          📱 PWA-KNAPP PÅ STARTSIDAN (#pwaInstallBtn i
│   │                          hero:n): äkta install-prompt där webbläsaren
│   │                          stödjer det; annars egen instruktionsdialog
│   │                          (iOS: Dela→Lägg till på hemskärmen / övriga:
│   │                          menyn ⋮ → Installera app). Döljs i app-läge.
│   │                          isSubPage-buggen fixad (var odefinierad →
│   │                          stoppade Fortsätt laga + install-bannern).
│   ├── recept.js           👨‍🍳 Kockläge (steg-för-steg helskärm, Wake Lock)
│   │                          🔍 STEGZOOM: A+/A− upp till 300 % – JÄTTESTOR
│   │                          text läsbar från andra sidan köket (zoomen
│   │                          sparas, toppen klipps aldrig, % i tooltip)
│   │                          🐛 FIXAT "kockläge funkar inte": 1) recept med
│   │                          TOM <ol> (skapade via nytt-recept.html) fick
│   │                          inget kockläge alls → stegen byggs nu av
│   │                          .machine-step-rutorna som reserv; 2) confirm()
│   │                          för "fortsätt där du var?" (Brave blockerar →
│   │                          dött läge) ersatt med banner i overlayn
│   │                          (#cmResume: Fortsätt där / Från början).
│   │                          📱 SKÄRMANPASSAT: padding/knappar/textrader i
│   │                          clamp() efter skärmbredd + env(safe-area-inset)
│   │                          för iPhone-hak/hemlinje; nav-knappar min 56 px.
│   ├── energi.js           ⚡ Energikostnadstabell (läser central data)
│   ├── sprak.js            🌐 SPRÅKMODUL v4: dropdown på alla sidor, översätter ALLT.
│   │                          v4 – INGET SVENSKT BLIR KVAR (användarens regel:
│   │                          "väljer man DE ska inget SVE finnas"):
│   │                          · MutationObserver bevakar nu även characterData
│   │                            + attribut (placeholder/title/alt/aria-label) →
│   │                            moduler som SKRIVER OM befintliga noder (kalkyl,
│   │                            timers, portionspanel...) fångas och översätts
│   │                            direkt – tidigare blev sådana texter kvar på
│   │                            svenska tills omladdning
│   │                          · Loop-skydd: egna skrivningar markeras (skrivna-
│   │                            set för noder, __satt_-markörer för attribut) så
│   │                            observern aldrig re-översätter översättningar
│   │                          · Språkroboten v4 skördar 35% fler texter (1857):
│   │                            även ratter/-sidor, matratter.json, ingrediens-
│   │                            grupper/smaker OCH JS-modulernas UI-strängar
│   │                            (dynamiska knappar/dialoger: "Kockläge", "Din
│   │                            portion"...) → ordboken träffar direkt utan gtx.
│   │                          · sprak-robot.yml triggas nu även av assets/**.js,
│   │                            ratter/ och matratter.json.
│   │                          v3-FÖRBÄTTRINGAR (bättre översättning vid språkbyte):
│   │                          · gtx-buntar separeras med ⁂-token (inte bara \n) →
│   │                            texter med egna radbrytningar splittrar aldrig
│   │                            bunten ("halva sidan oöversatt"-buggen borta)
│   │                          · trasig bunt delas i två och provas igen automatiskt
│   │                          · attribut (placeholder/title/alt/aria-label) och
│   │                            SIDTITELN auto-översätts nu också (förr endast
│   │                            ordboken) och ÅTERSTÄLLS korrekt vid byte till sv
│   │                          · sena gtx-svar efter nytt språkbyte ignoreras
│   │                            (pumpLang-vakt) – aldrig blandade språk
│   │                          · maxlängd höjd 450→1200 tecken (långa steg översätts)
│   │                          · ordböcker: en 788 / de 808 fraser (nya moduler
│   │                            skala/etikett/enheter/tydlig/affiliate handöversatta)
│   │                          🤖 SPRÅKROBOTEN (sprak-robot.py + .yml) förgenererar
│   │                            ALLT → språkbyte är OMEDELBART (ren ordboks-
│   │                            uppslagning, gtx behövs bara för splitternytt
│   │                            innehåll tills nästa natt-körning).
│   ├── redigera.js         ✏️ REDIGERING v2: ändra text direkt på sidan.
│   │                          📋 ERSÄTT VIA INKLISTRAD HTML (roadmap 88):
│   │                          knapp i redigeringsbalken → hårt-klick-dialog,
│   │                          live-validering, PLATS/djup-normalisering,
│   │                          sparas på samma sökväg via __MK_SPARA.
│   │                          🔧 LÄGG TILL MASKIN I EFTERHAND: "+ Lägg till
│   │                          maskin"-knapp i Gör så här-kortet → dialog med
│   │                          maskin + program ur databasen + moment-text →
│   │                          ny maskinsteg-ruta läggs in OCH recept:maskiner-
│   │                          metan uppdateras (| -separerad).
│   │                          🧩 MASKIN PER DEL (användarens regel): dialogen
│   │                          har 📍 Placering-väljare – "Överst" eller "Före
│   │                          steg N" (stegen listas med text). Väljs ett steg
│   │                          DELAS <ol>-listan där och maskinrutan hamnar
│   │                          mellan delarna (andra listan får start=N+1 så
│   │                          numreringen fortsätter). Kockläget ser alla steg
│   │                          oförändrat (.card ol li). Perfekt för fler-
│   │                          maskinsrecept: blender vid steg 1, riskokare
│   │                          vid steg 4. Metan uppdateras som vanligt så
│   │                          maskinkort/kopplingar hittar receptet. FLERA
│   │                          maskiner kan läggas till efter varandra; ✕ tar
│   │                          bort maskinrutor. Hårt-klick-regel på dialogen.
│   │                          🗂️ KATEGORI-VÄLJARE i redigeringsbalken: dropdown
│   │                          med sajtens kategorier (+ "🤖 Auto" = gissning som
│   │                          förut). Valet skrivs som <meta name="recept:kategori">
│   │                          och följer med i sparad fil; recept.html låter
│   │                          manuell kategori VINNA över ordliste-gissningen.
│   │                          🫙 "ÄVEN INGREDIENS"-KRYSS i balken: skrivs som
│   │                          <meta name="recept:ingrediens" content="ja">. Vid
│   │                          varje 💾 Spara uppdateras då ingrediensdatabasen
│   │                          automatiskt ur live-kalkylen (per 100 g, via
│   │                          kalkylens API __MK_RECEPT_TILL_ING – matchar på id
│   │                          ELLER käll-recept så namnbyten inte ger dubbletter).
│   │                          ✍️ AUTOCOMPLETE UR DATABASEN v2 (HÄNDELSEDELEGERING
│   │                          på document – tål att tabellen byggs om av andra
│   │                          moduler när som helst; triggas på focusin+click+
│   │                          input, endast kolumn 0 i ingredienstabellen): när
│   │                          namncellen redigeras (befintlig eller ny rad)
│   │                          visas en dropdown med databasens ingredienser
│   │                          som filtreras medan man skriver ("Re" → allt som
│   │                          BÖRJAR på Re överst, sedan innehåller-träffar,
│   │                          max 12). Fritext funkar alltid – listan är bara
│   │                          hjälp. Piltangenter+Enter väljer, Esc stänger,
│   │                          klick fyller i namnet + triggar kalkylomräkning.
│   │                          DUBBELKLICK på ingrediensrad → mängd-meny
│   │                          (−/+ steg, fritt värde, 🗑️ ta bort).
│   │                          🧹 TEXTSTÄDNING VID BORTTAGEN INGREDIENS
│   │                          (användarens regel): tas en ingrediens bort
│   │                          (🗑️-menyn ELLER ✕-knappen) städas den även ur
│   │                          "Gör så här"-stegen, tips/varningar och recept:
│   │                          beskrivning-metan, och meningen skrivs om
│   │                          LOGISKT (textCleanup): "Tillsätt vetemjöl,
│   │                          majsmjöl och proteinpulver" → "Tillsätt vetemjöl
│   │                          och proteinpulver"; "vatten + yoghurt" →
│   │                          "vatten"; tappat "och" i uppräkning lagas
│   │                          (", X" → " och X"). Ordmatchning per ordSTART
│   │                          med böjningssuffix (majsmjölet ✓) men ALDRIG
│   │                          inuti ord (vetemjöl smittas inte); märken i
│   │                          parentes/procent/småord filtreras ur tabell-
│   │                          namnet (ordKandidater). SÄKERT (uppräkning,
│   │                          ordet helt borta efter omskrivning) → städas
│   │                          direkt och visas i 🧹-panel #mk-txt med
│   │                          före/efter + ↩️ Ångra per rad. OSÄKERT (hela
│   │                          raden handlar om ingrediensen: "Pudra majsmjöl
│   │                          på bordet") → ❓-fråga i panelen: 🗑️ Ta bort
│   │                          raden / Behåll – ALDRIG tyst radering av hela
│   │                          steg. Jobbar per TEXTNOD så <b>-taggar
│   │                          överlever; ingredienstabellen och egna
│   │                          injektioner (.no-print, #mk-*) rörs aldrig;
│   │                          #mk-txt är med i buildCleanHtml-städlistan.
│   │                          🧹 EFTERSTÄDNING VID REDIGERINGSSTART
│   │                          (skannaForaldralosa, körs 600 ms efter
│   │                          startEdit, EN gång per pass): hittar
│   │                          FÖRÄLDRALÖSA ingrediensord – nämns i stegen
│   │                          men ingrediensen finns inte i tabellen
│   │                          (borttagen INNAN textstädningen fanns eller
│   │                          redigerad utanför sajten). Ordlista ur
│   │                          ingrediensDATABASEN (namn+alias via
│   │                          loadIngDb) så bara riktiga ingrediensord
│   │                          flaggas; ord <4 tecken skippas; sammansatt-
│   │                          skydd åt BÅDA hållen ("jäst" flaggas inte
│   │                          när tabellen har Torrjäst, "mjölk" inte vid
│   │                          havremjölk). Träffar → samma 🧹-panel
│   │                          (textCleanup tar nu valfri kandidatlista som
│   │                          andra argument). 🏁 KAPPLÖPNINGS-FIX (lärdom av
│   │                          live-falsklarm "vetemjöl saknas" på stekta
│   │                          gröna tomater): skannern kunde läsa HALVBYGGD
│   │                          tabell medan ingrediens.js byggde om den. Nu:
│   │                          ① STABILITETSVAKT (vantaStabilTabell) – radantal
│   │                          måste vara oförändrat två mätningar i rad (500ms
│   │                          mellanrum, max ~8s; instabilt → ingen skanning
│   │                          alls, hellre inget än fel) ② FÖRSLAGS-LÄGE:
│   │                          skannerns fynd auto-appliceras ALDRIG längre –
│   │                          varje fynd visas som 🧹-förslag med före/efter +
│   │                          "✔ Städa"/"Behåll"-knappar (textCleanup tredje
│   │                          argument forslagsLage; provaRensaEl returnerar
│   │                          nyText utan att applicera). BORTTAGNINGS-flödet
│   │                          (🗑️/✕) auto-applicerar som förut med ↩️ Ångra –
│   │                          regressionstestat. Fångade pizzadeg-fallet:
│   │                          majsmjöl borttaget live med GAMLA redigera.js
│   │                          → låg kvar i "Tillsätt vetemjöl, majsmjöl och
│   │                          proteinpulver" tills skannern städar.
│   │                          ➕ TEXT-TILLÄGG VID NY INGREDIENS (användarens
│   │                          regel, spegeln av 🧹): läggs en NY rad till via
│   │                          "+ Lägg till ingrediens" (raden märks
│   │                          data-mk-ny) skrivs ingrediensen även in i "Gör
│   │                          så här" när namnet är klart (dropdown-val
│   │                          pickSok ELLER focusout, nyRadKlar körs EN gång
│   │                          och bara på nya rader – befintliga rader rörs
│   │                          aldrig). Bästa steget väljs på poäng: flest
│   │                          ANDRA tabellingredienser omnämnda + verbbonus
│   │                          (tillsätt/blanda/häll...). Insättning LOGISKT
│   │                          efter första ingrediens-ankaret: uppräkning →
│   │                          ", rågmjöl" ("vetemjöl, rågmjöl, majsmjöl och
│   │                          proteinpulver"), ensam → " och X". Redan
│   │                          omnämnd (inkl suffixmatch: "Torrjäst" räknas
│   │                          omnämnd när steget säger "jäst") → inget görs.
│   │                          Panel #mk-txt visar före/efter med ↩️ Ångra
│   │                          och 🔁 flytta till annat steg (dropdown).
│   │                          OSÄKERT (inget steg med ankare) → ❓-fråga:
│   │                          välj steg / ➕ Eget steg ("Tillsätt X.") /
│   │                          Hoppa över. data-mk-ny städas i buildCleanHtml.
│   │                          MINSKAS en mängd → ⚖️ kompensationsförslag:
│   │                          öka annan ingrediens (samma enhet) med mellan-
│   │                          skillnaden så totalvikten behålls (välj i lista).
│   │                          Redigeringen avslutas INTE förrän 💾 Spara på
│   │                          sajten lyckats (via spara.js, lösenordsskyddad) –
│   │                          avsluta med osparat kräver bekräftelse ("släng
│   │                          ändringarna"), beforeunload varnar. ⬇️ = reserv-
│   │                          nedladdning. Sparad fil städas från alla moduler.
│   │                          🗑️ TA BORT RECEPTET: röd knapp i redigeringsbalken
│   │                          raderar filen från GitHub (spara.js remove(),
│   │                          lösenordsskyddad) + städar energi.json. DUBBEL
│   │                          bekräftelse: dialog + skriv "TA BORT".
│   ├── betyg.js            ⭐ GLOBALT BETYG: alla besökare kan rösta 1–5 stjärnor,
│   │                          alla ser samma genomsnitt (gratis räknar-API Abacus,
│   │                          abacus.jasoncameron.dev – ingen server behövs).
│   │                          En röst per webbläsare. Visas på receptsidan,
│   │                          i provenienshuvudet och på receptkorten.
│   ├── maskinmatch.js      🔧 MASKINANPASSNING: matchar automatiskt ALLA maskiner
│   │                          i json/maskiner/ mot receptet (programmens nyckelord
│   │                          vs taggar/titel/rubriker) och visar "Fler av dina
│   │                          maskiner som klarar receptet" med program + tid.
│   │                          🧪 TESTAD-MED-VILKEN (användarens regel): finns
│   │                          FLERA maskiner av samma typ (2 riskokare: Midea +
│   │                          Yum Asia) märks receptets maskinsteg "🧪 Testad
│   │                          med denna" (tooltip listar typ-syskonen) och
│   │                          förslag av samma typ i matchrutan får varningen
│   │                          "⚠️ Ej testad med denna – tider/program kan
│   │                          behöva justeras". Typgrupp = första ledet i
│   │                          maskinens "typ"-fält. Badgen är skärm-endast
│   │                          (städas ur sparad HTML: .mk-testad).
│   │                          ✅ TESTAD & LYCKAD I BÅDA (admin, lösenord):
│   │                          knappen "✅ Jag har testat – markera" på otestade
│   │                          typ-syskon öppnar dialog (unlock FÖRST, program/
│   │                          tid förifyllt) → sparar metaraden
│   │                          <meta name="recept:testad" content="maskin-id:
│   │                          Program, tid | ..."> i receptfilen via __MK_SPARA
│   │                          (efter recept:maskiner-raden). Förslaget blir då
│   │                          GRÖNT "✅ Testad & lyckad" med den VERIFIERADE
│   │                          tiden (grön radbakgrund) för ALLA besökare –
│   │                          ⚠️-varningen försvinner. Flera maskiner möjliga
│   │                          (|-separerade). mentioned() exkluderar egna
│   │                          injicerade element (badge-smitta-buggen fixad).
│   │                          Dialogen städas ur sparad HTML (#mk-testad-bg).
│   │                          Ny maskin = alla recept anpassas direkt, utan att
│   │                          en enda receptfil ändras.
│   ├── kokbok.js           📕 KOKBOKSUTSKRIFT (på recept.html): knappen "📕 Kokbok"
│   │                          → bocka för valfria recept → 🖨️ skriver ut omslag +
│   │                          innehållsförteckning + alla valda recept i A4,
│   │                          ett recept per sida. Byggs i webbläsaren (iframe).
│   ├── spara.js            💾 DIREKT-SPARA (nytt-recept.html & generator.html):
│   │                          sparar recept direkt i recept-mappen via GitHub API,
│   │                          ingen nedladdning/uppladdning. save(path, content,
│   │                          msg, redanB64) – redanB64=true skickar innehållet
│   │                          som färdig base64 (BINÄRT: bilder m.m., används av
│   │                          verifierad.js 📷-uppladdning). 🔒 SIDLÅS: nytt-recept
│   │                          .html och maskin-import.html kräver lösenord DIREKT
│   │                          vid öppning (helskärms-låsskärm med 🔓-knapp, döljer
│   │                          innehållet tills upplåst; upplåst session = ingen
│   │                          skärm; API __MK_SPARA.unlock). Lösenordsdialogen
│   │                          har z-index 450 (ÖVER låsskärmens 400 – annars
│   │                          syns inte fältet!). 🚪 3 FEL LÖSENORD = skickas
│   │                          till startsidan (räknare "försök 1 av 3", fältet
│   │                          låses, omdirigering efter 1,4 s). 🔒 LÖSENORDSSKYDDAT:
│   │                          samma lösenord som json/las.json (ETT ställe att
│   │                          byta på – GitHub), upplåsning delas med ✏️-redigering
│   │                          (sessionStorage mk-edit-unlocked). Kräver dessutom
│   │                          personlig GitHub-nyckel (fine-grained token,
│   │                          Contents R/W på Tokke2/recept) – engångsinställning,
│   │                          lagras endast i webbläsarens localStorage.
│   │                          Generatorn uppdaterar även json/energi.json
│   │                          automatiskt vid spar, och har "➕ Ny ingrediens"
│   │                          som skriver direkt till json/ingredienser.json.
│   ├── ingrediens.js       🧾 INGREDIENSTABELL v4 + SJÄLVLÄKNING v2 (alla receptsidor):
│   │                          ✅ AVBOCKNINGSBARA RADER (roadmap 4): klicka på en
│   │                          ingrediensrad → ⬜→✅, genomstruken + tonad. Sparas
│   │                          per recept (localStorage mk-bock:<fil>), överlever
│   │                          omladdning. "↩️ Nollställ avbockade (N)"-knapp under
│   │                          tabellen. Avstängt i ✏️-läget, aldrig i utskrift
│   │                          eller sparad fil (redigera.js städar klassen).
│   │                          🔧 AUTO-LAGNING v2: recept där steg/rubriker/varningar/
│   │                          näringstext fastnat inuti ingredienstabellen lagas
│   │                          AUTOMATISKT i webbläsaren. VERSAL-rubriker (🥣 FÖRBERED,
│   │                          ⚙️ RISKOKARE, 🍕 ANVÄNDNING, ❄️ FÖRVARING...) upptäcks
│   │                          GENERISKT (≥80 % versaler, <60 tecken) och delar upp
│   │                          tabellen i sektioner: rader utan riktiga mängder = STEG
│   │                          → flyttas till "Gör så här" med rubriken som h3-mellan-
│   │                          rubrik (ordning bevaras); rader MED mängder = ingrediens-
│   │                          grupp → blir äkta colspan-grupprubrik i tabellen;
│   │                          ⚠️ VIKTIGT/VARNING → .warn-ruta; 📊 NÄRING → näringskort;
│   │                          TIPS → 💡-ruta. Även LÖSA stegrader bland ingredienserna
│   │                          ("1. Gör...", stegnummer i måttkolumnen, lång text utan
│   │                          mått) flyttas. KÄLLFILEN RÖRES ALDRIG.
│   │                          TRE TYDLIGA KOLUMNER: Ingrediens | Mått (grönt,
│   │                          högerställt) | Pris (diskret, längst till höger).
│   │                          En rad per ingrediens med tydlig radlinje.
│   │                          💧 BLÖTA INGREDIENSER SORTERAS ÖVERST (bakmaskins-
│   │                          ordning), grupprubriker bevaras, Totalt sist.
│   │                          Gäller ALLA recept – gamla som nya – eftersom
│   │                          designen läggs på i webbläsaren; källfilerna
│   │                          behåller sina vanliga tabeller och röres aldrig.
│   │                          Kockläget läser data-namn/data-mangd per rad.
│   ├── kalkyl.js           🧮 LIVE-KALKYL (alla receptsidor): räknar pris & näring
│   │                          + 🫙 RECEPT→INGREDIENS: knappen "Spara receptet som
│   │                          INGREDIENS" (sylt/saft/buljong...) räknar om till
│   │                          per-100g (pris kr/kg + macros ur kalkylen) och
│   │                          sparar i ingredienser.json (lösenordsskyddat, fält
│   │                          "recept" pekar på källreceptet). Kan sen användas
│   │                          i andra recept & generatorn. Ingredienssidan visar
│   │                          🫙 Eget recept-märke med länk till receptet.
│   │                          AUTOMATISKT ur json/ingredienser.json – matchar
│   │                          receptets ingredienser mot databasen, konverterar
│   │                          mängder till gram (g/kg/dl/msk/tsk/st...), visar
│   │                          kortet "Live-kalkyl" (totalt + per portion, portioner
│   │                          läses ur beskrivningen) och skriver FÄRSKA gröna
│   │                          priser i tabellen. Ingredienser som saknas listas
│   │                          med länk till ingredienser.html. → Uppdaterat pris i
│   │                          databasen slår igenom på ALLA recept direkt.
│   │                          RAD-MARKERING i ingredienstabellen: 🟢 GRÖN rad =
│   │                          finns i databasen (🛒-länk till produkten om
│   │                          butikslänk kopplad, annars ✓), 🔴 RÖD rad =
│   │                          "✖ saknas i databasen" (klickbar → ingredienser.html;
│   │                          receptet fungerar ändå – raden räknas bara inte med).
│   │                          🔽 FLERA TRÄFFAR = UNDERRADER: om flera databas-
│   │                          poster matchar lika bra (t.ex. "Hemmagjord sylt
│   │                          30 g" → både svartvinbärs- och fläder-sylt) blir
│   │                          receptraden en TITELRAD och varje variant visas
│   │                          som egen underrad direkt under, med kcal & pris
│   │                          för RECEPTETS MÄNGD: "↳ Hemmagjord sylt
│   │                          svartvinbär 63 kcal för 30 g · 0,90 kr" (om
│   │                          mängden inte kan tolkas visas /100 g). Ingen
│   │                          väljare – alla varianter syns alltid (klass
│   │                          .mk-ingsub, skapas/städas av kalkylen, aldrig
│   │                          redigerbara, följer aldrig med i sparad fil).
│   │                          Kalkylen räknar med GENOMSNITTET av varianterna.
│   │                          🔄 LIVE-OMRÄKNING VID REDIGERING: ändras mängder/
│   │                          ingredienser i ✏️-läget (text, mängd-menyn, rad
│   │                          bort, kompensation) räknas pris & näring om direkt
│   │                          (__MK_KALKYL_REFRESH, 400 ms debounce; läser
│   │                          LEVANDE celltext, inte gamla attribut).
│   │                          🍫 SMAKVAL I REALTID: ingrediens med "varianter"-
│   │                          fält (whey-smaker m.m. ur importens smaktabeller)
│   │                          får lila dropdown på raden: "🍫 Snitt av 32
│   │                          smaker / Banana · 396 kcal / ...". Vald smak →
│   │                          kalkylen räknas om DIREKT med smakens egen näring
│   │                          (pris oförändrat – samma för alla smaker). Valet
│   │                          sparas per recept (localStorage mk-smak:<fil>),
│   │                          förvalt vid återbesök; tomt val = snittet.
│   │                          Väljaren städas ur sparad HTML (mk-smakval).
│   │                          🌱/🛒 KÄLLVAL (hemodlad eller köpt): finns
│   │                          ingrediensen BÅDE som egenodlad (0 kr) och köpt
│   │                          vara → grön dropdown på raden FRÅGAR vilken som
│   │                          används: "❓ Hemodlad eller köpt? / 🌱 Äpplen
│   │                          hemodlad · 0 kr / 🛒 Äpplen · 30 kr/kg". Vald
│   │                          källa → kalkylen räknas om direkt (hemodlad =
│   │                          0 kr, näring kvar). Före valet räknas försiktigt
│   │                          med KÖPT (grön puls-ring visar att frågan väntar).
│   │                          Sparas per recept (mk-kalla:<fil>), förvalt vid
│   │                          återbesök. medMotpart() parar exakt-träffar med
│   │                          sin hemodlad/köpt-motpart så frågan alltid visas.
│   │                          Städas ur sparad HTML (mk-kallval).
│   │                          🔗 MATCHA SAKNAD INGREDIENS – TVÅ SÄTT på röda
│   │                          rader: 1) 🔽 SNABB-DROPDOWN direkt på raden
│   │                          ("Matcha mot..." – alla varor A–Ö, välj → klart)
│   │                          2) "✖ saknas"-knappen öppnar sökbar dialog.
│   │                          Båda sparar receptets formulering som ALIAS
│   │                          (fält "alias":[] i ingredienser.json, via
│   │                          __MK_SPARA) → alla recept med samma text matchar
│   │                          sedan automatiskt (alias = 100 poäng i matchAll),
│   │                          kalkylen räknas om direkt. Blå 🔗 N alias-pill
│   │                          på ingredienssidan.
│   │                          📦 GRUPPER (skifta sort/smak i recept): poster med
│   │                          samma "grupp"-fält (t.ex. "hemgjord sylt" på 10
│   │                          syltposter, eller proteinpulver) får gul dropdown
│   │                          på receptraden → byt medlem = Hela postens pris &
│   │                          näring byts, kalkylen räknas om direkt. Sparas per
│   │                          recept (g:-prefix i mk-kalla:<fil>). Gruppfält i
│   │                          ✏️-dialogen på ingredienser.html (datalist med
│   │                          befintliga grupper), 📦-pill i listan.
│   │                          🫙 HEMGJORDA (fält "recept"): tydligt GUL rad +
│   │                          gul 🫙 Eget recept-knapp på ingredienssidan, INGEN
│   │                          "länk saknas"-knapp (pris & näring kommer ur
│   │                          käll-receptet via recept→ingrediens-flödet).
│   │                          🔀 BYT SMAK (förslag 169): smaksättar-rader (bär/
│   │                          frukt/vanilj/choklad/sylt/saft...) får 🔀-knapp
│   │                          som slumpar ANNAN smaksättare ur databasen –
│   │                          namn+data-namn byts på skärmen, kalkylen räknas
│   │                          om. Aldrig i sparad fil (städas överallt).
│   │                          📊 AUTO-KORRIGERAD NÄRING (användarens regel):
│   │                          ALLA recepts egna näringstal RÄKNAS ALLTID OM mot
│   │                          databasen (extra kontroll) – vid ≥80 % ingrediens-
│   │                          matchning byts kcal/protein/kolhydrat/fett/fiber/
│   │                          pris i 📊-kortet mot live-värden (gröna, original
│   │                          i tooltip) + notis "N värden auto-korrigerade".
│   │                          <80 % matchat → siffrorna lämnas orörda men kortet
│   │                          får RÖD VARNING "kunde inte kontrollräknas: bara
│   │                          N av M i databasen" + länk att lägga till saknade.
│   │                          🍽️ PORTIONER BÅDE TOTALT & PER PORTION: antal ur
│   │                          beskrivningen ("6 portioner") ELLER PORTIONSVIKT
│   │                          ur sidtexten ("500 g smet i varje", "Per bägare
│   │                          (500 g)", "portionsstorlek 500 g") → kalkylen får
│   │                          kolumnen "Per portion (500 g)" = totalen×500/totG
│   │                          + notis "~N portioner". Viktbaserat är oberoende
│   │                          av omatchade ingredienser. portionsInfo() delas
│   │                          som __MK_KALKYL_PORT → tydlig.js-pillren visar
│   │                          samma kr/kcal per portion. Per portion-tabeller
│   │                          i 📊-kortet delas antal- eller viktbaserat.
│   │                          Källfilen röres aldrig.
│   │                          💧 HYDRERING (bagerimått): visas när receptet har
│   │                          ≥50 g mjöl/gryn – vätska÷mjöl i % med beskrivning
│   │                          (<50 fast, 50-60 normal, 60-70 pizza, 70-85
│   │                          ciabatta, >85 smet). Yoghurt/kvarg räknas som 80%
│   │                          vatten, ägg 75%, olja/honung 20%. "saftig" ≠ saft.
│   │                          ♻️ UTBYTES-NOTIS under ingredienserna på ALLA recept:
│   │                          "går att byta mot liknande vara från annan affär,
│   │                          men närings-/prisberäkningen kan skilja sig".
│   │                          Utskrift: markeringarna neutraliseras (print.css).
│   ├── emoji.js            🏷️ SMART EMOJI-VAL (alla sidor): central prioriterad
│   │                          ordlista väljer LOGISK ikon efter innehållet –
│   │                          sylt→🫙, saft→🧃, kötträtt→🥩, gryta→🍲, paj→🥧...
│   │                          Substrängsmatchning (jordgubbsSYLT→burk), specifikt
│   │                          vinner över generellt. Generisk/ologisk emoji byts
│   │                          på receptsidor & receptkorten – ENDAST på skärmen,
│   │                          källfilen röres aldrig. Rätt emoji lämnas orörd.
│   │                          Samma lista i nytt-recept.html & konvertera.py.
│   ├── seo.js              🔍 SEO (alla sidor, centralt): canonical, meta
│   │                          description (ur recept:beskrivning), Open Graph +
│   │                          Twitter-kort (delningsbilder), JSON-LD Recipe-
│   │                          schema (ingredienser+steg+kcal/portion+betyg ur
│   │                          Abacus) → RIKA RESULTAT i Google. WebSite-schema
│   │                          på startsidan. robots.txt + sitemap.xml – sitemapen
│   │                          AUTOGENERERAS av sjalvlakning.py steg6_sitemap
│   │                          (ENDA ägaren: rotsidor + recept/ + ratter/,
│   │                          pensionerade sidor utesluts, lastmod ur git,
│   │                          skrivs endast vid ändring; konvertera.py:s
│   │                          gamla sitemap-del är urkopplad).
│   ├── hero.js             🖼️ AUTO-HERO-BILDER: recept utan foto får en snygg
│   │                          GENERERAD SVG-bild (kategorifärgad gradient +
│   │                          cirkelmönster + stor emoji + receptnamn på 1–2
│   │                          rader) istället för tom yta. Finns riktig bild
│   │                          i images/recept/ används den ALLTID – SVG:n är
│   │                          bara reserv. Kategorifärg via samma prioriterade
│   │                          ordlista som recept.html (sylt=bärröd, glass=
│   │                          isblå, varmrätt=grön, bakning=rosa/orange...).
│   │                          API: window.__MK_HERO_SVG(namn, emoji, w, h) →
│   │                          data-URI; används även av recept.html-korten
│   │                          (onerror på kortbilden). Klass mk-hero-auto –
│   │                          redigera.js återställer riktiga bildsökvägen i
│   │                          sparad HTML. Källfilen röres aldrig.
│   ├── tydlig.js           ✨ TYDLIGARE RECEPT (receptsidor), två delar:
│   │                          1) 📊 SNABB-ÖVERSIKT: faktarad med pastiller direkt
│   │                          under rubrikbandet – ⏱️ maskintid (summeras ur
│   │                          json/energi.json), 🍽️ portioner (ur beskrivningen),
│   │                          🥣 antal steg, 🔧 antal maskiner, 💰 kr/portion +
│   │                          🔥 kcal/portion (fylls i när live-kalkylen räknat
│   │                          klart, __MK_KALKYL_TOT). Pastiller utan data döljs.
│   │                          2) 🔥 STEG-MARKERING: tider (⏱ 90 min, 45–90
│   │                          minuter – orange), temperaturer (🌡 200 °C – röd)
│   │                          och mängder (30 g/2 dl – grön fetstil) markeras
│   │                          AUTOMATISKT i stegtexterna. Spans mk-stegmark med
│   │                          data-orig; API __MK_STEGMARK_RESET/_KOR – redigera-
│   │                          läget packar upp före redigering, kör om efteråt,
│   │                          och sparad HTML städas alltid till ren text.
│   │                          Prioritetsordning temp→tid→mängd = ingen dubbel-
│   │                          markering. Källfiler röres aldrig.
│   │                          3) ⛓️ KEDJE-VY (förslag 166): recept med ≥2 maskin-
│   │                          steg i recept:maskiner-metan får visuell tidslinje
│   │                          under översikten: [🌀 Blenda basen]→[🧊 Frys 24 h]→
│   │                          [🍦 Spinn] med smarta ikoner (frys=🧊, jäs=⏳,
│   │                          blenda=🌀, grädda=🔥...). Skärm, ej utskrift.
│   ├── maskinlank.js       🔗 MASKINLÄNKAR (receptsidor): ALLA maskinnamn i
│   │                          recepten (rubrikchips, maskinsteg-rutor, löptext)
│   │                          blir automatiskt länkar till maskindatabas.html
│   │                          #maskin-id – likadan stil överallt (prickad under-
│   │                          strykning, ärver färg, osynlig vid utskrift).
│   │                          Matchar fullnamn/varumärke+modell/modell/varumärke
│   │                          (längsta först, ordgränser). maskindatabas.html
│   │                          öppnar rätt kort via #hash (oppnaFranHash) och
│   │                          visar "📖 Recept för den här maskinen" med länkar
│   │                          till alla recept som använder maskinen
│   │                          (byggMaskinRecept – matchar recept:maskiner-meta
│   │                          + innehåll). API __MK_MASKLANK_RESET/_KOR;
│   │                          redigera.js packar upp länkarna före redigering
│   │                          och i sparad HTML. Källfiler röres aldrig.
│   ├── verifierad.js       🌟 VERIFIERAT RECEPT (receptsidor): admin markerar
│   │                          receptet som "bakat & godkänt" via 🌟-knappen i
│   │                          verktygsraden – LÖSENORDSSKYDDAT (__MK_SPARA.unlock,
│   │                          samma lås som ✏️; utan lösenord visas ingen dialog).
│   │                          Skriver <meta name="recept:verifierad"
│   │                          content="ÅÅÅÅ-MM-DD"> i receptfilen via GitHub-API:t
│   │                          (rå textdiff efter recept:namn – rör inget annat).
│   │                          Finns metan → GRÖN STJÄRNA (★, #27ae60) uppe i
│   │                          receptheaderns högra hörn för ALLA besökare, med
│   │                          datum-tooltip + klickruta (mobil). recept.html visar
│   │                          samma stjärna uppe till VÄNSTER på receptkortet
│   │                          (höger hörn = betygsstjärnorna). Omklick på 🌟 →
│   │                          "Bakat igen idag" (nytt datum) eller "Ta bort".
│   │                          Egen dialog (aldrig confirm), hårt-klick-regeln.
│   │                          Badge/dialog städas ur sparad HTML (buildCleanHtml).
│   │                          📷 BILD PÅ BAKET i samma dialog (frivillig): fotot
│   │                          förminskas i webbläsaren (canvas max 1200 px,
│   │                          JPEG 80 %) och sparas som images/recept/<fil>.jpg
│   │                          via __MK_SPARA.save(..., redanB64=true) – exakt
│   │                          sökvägen .hero-img + receptkorten redan läser.
│   │                          "📷 Spara bara bilden" = receptfilen röres EJ.
│   │                          Hero-bilden byts lokalt direkt (Pages ~1 min).
│   ├── ratt.js             🍽️ MATRÄTTS-RENDERAREN: ritar ratter/-sidorna ur
│   │                          deras metadata (delar-tabell med kcal/protein/
│   │                          kolh/fett/pris per del + Hela tallriken-total).
│   │                          Recept-delar räknas per gram ur receptets
│   │                          ingredienstabell mot databasen (alias-medveten),
│   │                          ing:-delar direkt ur databasen. Laddas av site.js
│   │                          när meta ratt:namn finns (__MK_IS_RATT).
│   │                          🍽️ PORTIONSPANEL "Din portion" (användarens
│   │                          regel: rätten byggs som STOR SATS): besökaren
│   │                          anger portionsstorlek i gram → kcal/protein/
│   │                          kolh/fett/pris per portion + "satsen räcker
│   │                          till X portioner". Omvänt: önskad kcal →
│   │                          gram räknas ut. Sparas per rätt (localStorage
│   │                          mk-rport:<fil>). RECEPT-CHATT.md DEL 2
│   │                          instruerar AI:n att bygga sats (3–6 port).
│   │                          🍱 UPPDELNING ("2 kg kyckling i crockpotten →
│   │                          dela upp"): fältet "dela satsen i N lådor" →
│   │                          VARJE LÅDAS INNEHÅLL per del ("400 g kyckling,
│   │                          200 g potatis, 100 g grädde"), total vikt,
│   │                          näring & pris per låda + vägnings-tips.
│   │                          Portionsfältet synkas till lådstorleken;
│   │                          manuell portionsändring rensar lådvyn.
│   │                          🥘 BLANDAT-VÄXEL (användarens regel: "blanda
│   │                          ihop allt och väg upp – enklare än väga varje
│   │                          del"): kryssruta → lådvyn visar BARA totalvikt
│   │                          att väga upp ("⚖️ Väg upp 450 g per låda");
│   │                          kcal märks ~ (genomsnitt av blandningen,
│   │                          brasklapp ±10 %). VALBART PER RÄTT: serverings-
│   │                          dropdown i byggaren (🍽️ Separata delar / 🥘
│   │                          Ihopblandad) → sparas i rättens data (blandad:
│   │                          true) + metan ratt:servering → FÖRVAL på sidan.
│   │                          Besökarens egen växling ('1'/'0' i mk-rbland:)
│   │                          vinner alltid över förvalet. Bakåtkompatibelt:
│   │                          rätter utan metan = separat.
│   │                          🔪 SKIVLÄGE: kött-delar (fläsk/kyckling/karré/
│   │                          filé/stek... via regex) får egen ruta "skivad?
│   │                          ange antal skivor" → g/skiva + kcal & protein
│   │                          per skiva + snabbräkning 2/3 skivor. Perfekt
│   │                          för uppskuret kött till mackor/lådor.
│   │                          Utseendeändring HÄR = alla rätter uppdateras.
│   ├── portion.js          🍽️ PORTIONSPANELEN (alla receptsidor, längst upp
│   │                          direkt under headern): fyra live-kontroller ur
│   │                          kalkylens data (__MK_KALKYL_TOT/_PORT):
│   │                          1) PORTIONSSTORLEK i gram → kcal/protein/kolh/
│   │                             fett/pris per portion räknas om direkt
│   │                          2) 👥 ANTAL PORTIONER (±) → INGREDIENSERNA
│   │                             skalas på skärmen (__MK_SKALA_APPLY ur
│   │                             skala.js) + hela satsen räknas om
│   │                          3) 🔥 ÖNSKAD KCAL/PORTION (omvänt): ange t.ex.
│   │                             300 kcal → portionsstorleken i gram räknas ut
│   │                          4) 🍞 BRÖD (namn/taggar matchar bröd/limpa/
│   │                             toast/fralla): skivtjocklek (cm) + limpans
│   │                             längd (cm, förval 30) → näring per skiva
│   │                             ("1,5 cm ≈ 40 g · 90 kcal · 20 skivor")
│   │                          Startvärden ur kalkylens portionsinfo; valen
│   │                          sparas per recept (mk-port:<fil>). Skärm-endast:
│   │                          no-print + städas ur sparad HTML (#mk-portion).
│   ├── hydrering.js        💧 HYDRERINGSVÄLJARE (användarens beställning, på
│   │                          DEGRECEPT): reglage 45–80% under ingrediens-
│   │                          tabellen – vattnet räknas om, inget annat ändras.
│   │                          Visas ENDAST om tabellen har mjöl + vatten OCH
│   │                          titel/taggar/text nämner deg/bröd/pizza/bulle/
│   │                          limpa/pita/toast (eller 💧 Hydrering-text finns).
│   │                          Torrbas = mjöl/stärkelse/gryn/whey/proteinpulver-
│   │                          rader; vätska viktas per vatteninnehåll (vatten
│   │                          100%, mjölk 87%, yoghurt/fil 80%, kvarg 78%, ägg
│   │                          76%). Nytt vatten = torrbas × mål% − övrig vätska
│   │                          (ENDAST Vatten-raden ändras). Originalhydrering
│   │                          räknas ur tabellen och visas; info-rad med ±g-
│   │                          diff + degkänsla (fast/lättkavlad/mjuk/lös).
│   │                          ↩️ Recept-knapp återställer. Per besökare:
│   │                          localStorage mk-hydr:<fil> (i städarens
│   │                          FILPREFIX), tas bort vid originalvärde. Kalkylen
│   │                          räknas om via __MK_KALKYL_REFRESH. Skärm-endast:
│   │                          no-print + städas ur sparad HTML (#mk-hydr i
│   │                          redigera.js-listan). Byggs 900 ms efter load
│   │                          (väntar in ingrediens.js mk-ing2-ombyggnad);
│   │                          funkar med BÅDA tabellformaten (.mg-pastill/
│   │                          klassisk kolumn 2).
│   ├── jast.js             🦠 JÄSTOMVANDLAREN (roadmap 81): färsk ↔ torr
│   │                          (torr = 1/3 av färsk vikt, ägarens regel) i alla
│   │                          recept med jäst. 🔄 växlar tabellens jästrad,
│   │                          ↩️ återställer. mk-jast:<fil>; data-mk-jast-orig
│   │                          återställs i buildCleanHtml. Aldrig jästflingor/
│   │                          näringsjäst/surdeg. Endast gram – inga gissningar.
│   ├── radio.js            📻 KÖKSRADION (roadmap 75): spelare i kockläget –
│   │                          stationer ur json/radio.json, EN <audio> på body
│   │                          (överlever stegbyten), aldrig autostart, volym
│   │                          35% standard, localStorage mk-radio:*, reserv-
│   │                          servrar vid fel, tystare() dämpar vid uppläsning,
│   │                          stängs alltid med kockläget. API: __MK_RADIO.
│   ├── skala.js            ⚖️ SATS-SKALNING + SKÖRDE-KALKYLATOR (receptsidor):
│   │                          exponerar __MK_SKALA_APPLY(f) för portion.js.
│   │                          knapp i verktygsraden → dialog med tre sätt:
│   │                          1) snabbknappar ×½/×2/×3, 2) EGEN faktor (t.ex.
│   │                          1,7), 3) 🧮 SKÖRDE-LÄGE: välj huvudråvara + ange
│   │                          vad du har ("3,2 kg tomater") → hela receptet
│   │                          skalas proportionellt (3,2/2,0 = ×1,6). Skalar
│   │                          ingredienstabellen OCH mängder i stegtexten,
│   │                          inkl. spann (35–40 g → 56–64 g). Lila siffror +
│   │                          fast badge "⚖️ Satsen ×1,6" med Återställ-knapp.
│   │                          Spans mk-skala med data-orig → återställning är
│   │                          tecken-exakt; redigera.js städar sparad HTML.
│   │                          Kalkylen räknas om automatiskt. Hårt-klick-regel.
│   ├── etikett.js          🏷️ BURKETIKETTER v2 (receptsidor): knapp i verktygs-
│   │                          raden → dialog. 6 STORLEKAR: A4-ark (52×37, 70×50,
│   │                          XL 105×74 = 8/ark, klipplinjer) + ETIKETTSKRIVARE
│   │                          (Dymo 99014 101×54, Brother DK-11202 100×62,
│   │                          DK-11209 62×29 – rulle-läge: @page = etikettens
│   │                          exakta mått, margin 0, page-break per etikett →
│   │                          skrivaren matar en i taget; funkar även på laser
│   │                          via A4-lägena). Etiketten visar: emoji + namn +
│   │                          🍳 TILLAGAD: <datum> + 📅 BÄST FÖRE: <datum>
│   │                          (RÄKNAS UT AUTOMATISKT ur recepttypen via central
│   │                          HALLBARHET-ordlista: sylt +365 dgr kyl, saft +90,
│   │                          sås/soppa +180 frys, glass +90 frys, bröd +90
│   │                          frys, deg +3 kyl... – redigerbart i dialogen) +
│   │                          förvaringsanvisning + kcal/100 g & kr/kg ur
│   │                          kalkylen + QR till receptet. Reserv-timeout 4 s.
│   ├── enheter.js          🌡️ ENHETSVÄXLARE (receptsidor): knapp i verktygs-
│   │                          raden växlar °C→°F, dl→cups (avrundat till ¼),
│   │                          msk→tbsp, tsk→tsp i HELA receptet (header, kort,
│   │                          maskinsteg, varningar). Träffar lindas i
│   │                          <span class="mk-enh" data-orig="..."> → växling
│   │                          tillbaka ger EXAKT originaltexten. Valet sparas
│   │                          (localStorage mk-enheter) och återappliceras vid
│   │                          sidladdning. Kalkylen & no-print-ytor rörs ej.
│   │                          redigera.js packar upp spans i sparad HTML.
│   │                          Perfekt ihop med 🌐 engelska/tyska-läget.
│   │   ⬅️➡️ SIDOPILAR (receptnav.js): stora fasta pilar mitt på vänster-/
│   │       högerkanten av varje recept → föregående/nästa recept med
│   │       namn-tooltip. Visas på ALLA skärmar; mobil får smalare
│   │       halvgenomskinliga 44px-pilar. RECEPTBYTE ENDAST VIA KLICK –
│   │       receptsidor låses till upp/ner-scroll (touch-action:pan-y
│   │       pinch-zoom + overflow-x:hidden; nyp-zoom funkar fortfarande).
│   │       Kocklägets svepgester för STEGBYTE inne i overlayn är kvar.
│   │       Städas ur sparad HTML.
│   └── receptnav.js        🎯 FOKUSERAD RECEPTVY: på receptsidor visas ENDAST
│                              verktygsraden: ← Föregående · 👨‍🍳 Kockläge · Nästa →
│                              · 🖨️ Skriv ut · 📤 Dela · 🏠 Startsida. Allt annat
│                              flytande döljs – fullt fokus på receptet.
├── json/                   ALL DATA (aldrig data i HTML!)
│   ├── maskindatabas.json  Basdata: elpris_kr_per_kwh, recept-register, ai_instruktion
│   ├── energi.json         Energidata per recept: filnamn → [{maskin, min, moment}]
│   ├── affiliate.json      🛒 AMAZON-AFFILIATE (ASIN-arkitektur): fyll i
│   │                          "amazon_tag" (Associates Store ID från affiliate-
│   │                          program.amazon.se) → ALLA amazon.se-länkar taggas
│   │                          automatiskt (?tag=...), märks "(betald länk)" och
│   │                          Amazons obligatoriska text visas HÖGST UPP men
│   │                          ENDAST på maskindatabas.html (användarens val –
│   │                          där Amazon-knapparna finns; aldrig på recept/
│   │                          övriga sidor). Tomt = helt av.
│   │                          ARKITEKTUR: taggen finns ENDAST här (centralt) –
│   │                          ALDRIG i maskinfilerna. Maskinerna har "asin"
│   │                          (10 tecken, t.ex. B0CJVNGMFL) → maskindatabasen
│   │                          bygger ren länk amazon.se/dp/ASIN/ och lyfter
│   │                          "🛒 Köp på Amazon" ÖVERST (orange, rel="noopener
│   │                          sponsored") → affiliate.js taggar den i webb-
│   │                          läsaren. maskin-import.html känner igen alla
│   │                          Amazon-format (/dp/, /gp/product/, /Namn/dp/),
│   │                          extraherar ASIN, normaliserar URL:en och sparar
│   │                          "asin" i maskinfilen. Byt tag = ändra EN fil.
│   │                          Modulen: assets/affiliate.js.
│   │                          IFYLLT: amazon_tag = "tokke2-21" (Store ID) –
│   │                          affiliate-länkarna är AKTIVA live. OBS: Associate-
│   │                          ID:t är publikt synligt på GitHub Pages – det är
│   │                          OK (ingen hemlighet, till skillnad från API-nycklar).
│   │                          FRAMTID (ej byggt): Amazon Product Advertising API
│   │                          för auto-produktdata kräver liten backend
│   │                          (Cloudflare Workers e.d.) så API-nycklarna inte
│   │                          exponeras – byggs först när API-åtkomst beviljats
│   │                          (kräver 3 kvalificerade köp). SCRAPING av Amazon
│   │                          är FÖRBJUDET enligt deras policy – aldrig bygga.
│   ├── donation.json       💚 DONATIONER: swish_nummer (visas ALDRIG i klartext –
│   │                          💚-knappen visar QR-kod via Swish officiella API på
│   │                          dator, öppnar Swish-appen direkt på mobil) och
│   │                          kofi (användarnamn på ko-fi.com). Endast ifyllda
│   │                          visas. Båda tomma = ingen rad. (assets/site.js)
│   ├── radio.json          📻 KÖKSRADIONS STATIONER (roadmap 75): 7 st –
│   │                          3 × SomaFM (lofi/50-60-tal/retro, URL:er +
│   │                          reservservrar ur officiella .pls-spellistor)
│   │                          + SR P1/P2/P3/P4 Örebro (ur api.sr.se). ALLA
│   │                          verifierade som audio/mpeg – inga påhittade
│   │                          länkar. Fler stationer läggs ENDAST hit.
│   ├── ingredienser.json   Ingrediensdatabas: pris kr/kg + näring per 100 g
│   ├── ingrediens-lankar.txt 🛒 PRODUKTLÄNKAR (via ingredienser.html eller direkt),
│   │                          en per rad → roboten (ingrediens-import.py) hämtar
│   │                          pris + näring och uppdaterar ingredienser.json.
│   │                          Filen töms efteråt. Befintlig ingrediens UPPDATERAS.
│   │                          🌱 "EGENODLAD" efter länken på samma rad = egenodlad
│   │                            vara: näring hämtas från butiken men pris = 0 kr,
│   │                            noll_ok:true, egenodlad:true och namnet får
│   │                            tillägget "hemodlad" (eget id – butiksvarianten av
│   │                            samma vara kan finnas parallellt med sitt pris;
│   │                            matchningen blandar ALDRIG ihop egenodlad↔butik).
│   │                            Kryssrutan 🌱 i ingredienser.html sätter flaggan;
│   │                            månadsuppdateringen skickar med den → priset
│   │                            förblir 0 men näringen hålls färsk.
│   │                          · Willys/Hemköp: komplett (jämförpris + näring, API)
│   │                          · ICA (handlaprivatkund.ica.se): namn + ev. jämför-
│   │                            pris ur produktsidan; näring visas ej publikt och
│   │                            botskydd kan blockera → post skapas ändå (0-värden)
│   │                            med varning: fyll i på ingredienser.html.
│   ├── las.json            🔒 LÖSENORD för receptredigering & uppladdning. Byts
│   │                          ENDAST genom att redigera denna fil på GitHub.
│   │                          NU: "losenord" i KLARTEXT (användarens val – enkelt
│   │                          att byta). Valfritt senare: "losenord_hash" =
│   │                          SHA-256 (har företräde om ifylld, döljer lösenordet).
│   │                          las_redigering:false = av.
│   ├── maskiner/           EN .json-FIL PER MASKIN – läses in automatiskt (11 st)
│   ├── maskiner-index.json Maskinlista (byggs av Action, ren array)
│   └── sprak/              ÖVERSÄTTNINGAR: en.json, de.json... ("svensk text": "översatt")
├── recept/                 EN .html-FIL PER RECEPT – läses in automatiskt
└── images/                 Maskinbilder (maskin-id.jpg) + images/recept/ (receptbilder)
    ├── logo-mark.svg       🎨 LOGOTYPMÄRKET (gryta + kugghjul + blixt, färg):
    │                          favicon (injiceras centralt av site.js), toppmenyns
    │                          brand, startsidans hero & sidfot, PWA-ikonerna.
    │                          Hel logotyp m. ordbild+tagline: assets/logo.svg.
    │                          Svartvit variant inbakad i visitkort.svg.
    │                          Färger: gryta #c0392b, lock #e67e22, kugghjul
    │                          #2c3e50, blixt #f1c40f (sajtens :root-palett).
    ├── icon-192/512.png    PWA-ikoner – genererade ur logo-mark.svg
    ├── apple-touch-icon.png 🍎 iOS-hemskärmsikon 180×180 (Safari kräver PNG,
    │                          injiceras centralt av site.js på alla sidor)
    ├── favicon-32.png      🍎 PNG-favicon-reserv (Safari stödjer ej SVG-favicon)
    └── recept/             Receptbild = SAMMA filnamn som receptet (.jpg)
```

## AUTO-KONVERTERAREN (GitHub Action)

Ladda upp VILKEN recept-HTML som helst till recept/ → inom ~30 sek konverteras
den automatiskt till appens standard:
- site.js-raden + PLATS-märkning läggs till
- METADATA GENERERAS ur innehållet: namn/emoji ur titeln, beskrivning ur
  första stycket, taggar ur matord i texten
- MASKINER MATCHAS mot json/maskiner/ (nämns "GreenPan" eller "airfryer"
  i texten kopplas maskinen + programmet automatiskt)
- ENERGIDATA skapas i json/energi.json om maskin + tid hittas i texten
Auto-genererad metadata är en bra grund – finslipa gärna för hand efteråt.

## KÄRNPRINCIPER (bryt aldrig dessa)

1. **AUTOMATISK INLÄSNING:** Nya filer i `recept/` (.html OCH .pdf) och `json/maskiner/`
   (.json) hittas automatiskt. HTML-recept: metadata läses ur filen. PDF-recept:
   visas automatiskt som kort (namn = filnamnet, öppnas i ny flik). Ingen
   lista/index/kod behöver ändras – släpp filen i mappen = klart.
2. **ALLT CENTRALT:** Funktioner (utskrift, delning, kockläge, energi) och data
   (elpris, effekt, energitider) bor i `assets/` och `json/` – ALDRIG hårdkodat i sidor.
   En ändring på ett ställe slår igenom överallt.
3. **PLATSMÄRKNING:** Alla filer anger sin plats på rad 1–5 (se format nedan).
4. **SJÄLVLÄKNING:** Recept utan site.js-raden fixas av GitHub Action + service worker.
   Men skriv ALLTID raden ändå.
5. **SVENSKA** i allt användarvänt innehåll.

## PLATSMÄRKNING (rad 1–5 i varje fil)

- HTML (rad 2, efter doctype): `<!-- PLATS: /recept/filnamn.html  (kommentar) -->`
- JS/CSS/YML (rad 1–3): `/* PLATS: /assets/fil.js  (kommentar) */` resp. `# PLATS: ...`
- JSON (första nyckeln): `"_plats": "/json/fil.json  (kommentar)"`
- UNDANTAG: `maskiner-index.json` och `recept-index.json` är rena arrayer – ingen _plats.

## RECEPT VIA KLISTRAD TEXT (enklaste vägen!)

Skapa recept/mittrecept.txt på GitHub (Add file → Create new file), klistra in:
  Rad 1: Receptnamn (emoji valfri)
  Stycke: beskrivning. "OBS!..." blir varningsruta, "Tips:..." blir tipsruta.
  Ingredienser:            (rubrik)
  - Vetemjöl 210 g         (namn + mängd, olika format tolkas)
  Gör så här:              (rubrik)
  1. Första steget         (numrerade eller punktade rader)
→ Committa → roboten bygger färdig standard-HTML och raderar txt-filen!

## SÅ SKRIVS ETT NYTT RECEPT

Fil: `recept/kort-filnamn.html` (små bokstäver, bindestreck, inga mellanslag/åäö i filnamnet).

**OBLIGATORISKT SKELETT:**

```html
<!DOCTYPE html>
<!-- PLATS: /recept/FILNAMN.html  (recept-mappen – läses in automatiskt av startsidan) -->
<html lang="sv">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>EMOJI Receptnamn – Recept</title>

<!-- METADATA – läses av startsidan. ALLA 5 är obligatoriska: -->
<meta name="recept:namn" content="Receptnamn">
<meta name="recept:emoji" content="🍲">
<meta name="recept:beskrivning" content="Kort beskrivning. X portioner, ~Y kcal/port, ~Z kr.">
<meta name="recept:taggar" content="tagg1, tagg2, tagg3">
<meta name="recept:maskiner" content="Roll: Maskinnamn · Program tid | Roll 2: Maskin · Program">

<link rel="stylesheet" href="../assets/print.css">
<style>/* sidans egen stil – se designsystem nedan */</style>
</head>
<body>
<header> ... rubrik + beskrivning ... </header>

<!-- Receptbild (frivillig): lägg images/recept/FILNAMN.jpg så visas den -->
<img class="hero-img" src="../images/recept/FILNAMN.jpg" alt="" onerror="this.style.display='none'">

<div class="card"><h2>🧾 Ingredienser</h2>
  <table> ... ingrediens | mängd | pris ... <tr class="total">totalrad</tr></table>
</div>

<div class="card"><h2>🥣 Så gör du</h2>
  <div class="machine-step"><h3>⚙️ MASKIN · <span class="prog">PROGRAM + TID</span></h3></div>
  <ol><li>Steg 1...</li><li>Steg 2...</li></ol>   <!-- <ol>-steg blir kockläges-steg! -->
</div>

<div class="card"><h2>📊 Näringsvärde</h2> ... </div>

<footer>Recept kopplat till Maskindatabas</footer>
<script src="../assets/site.js"></script>   <!-- OBLIGATORISK – laddar ALLT -->
</body>
</html>
```

**REGLER FÖR RECEPT:
- 🧾 INGREDIENSER ALLTID ÖVERST (första kortet efter header/hero/varning)
- Kockläget visar automatiskt: ingredienslistan som steg 1 + mängder
  som gröna piller på varje steg där ingrediensen nämns**
- `recept:maskiner`-format: `Roll: Maskin · Program` — flera separeras med `|`
- Stegen MÅSTE ligga i `<ol><li>` — kockläget byggs automatiskt av dem
- Valfria metataggar: `recept:kategori` (manuell kategori, vinner över gissning)
  och `recept:ingrediens` = "ja" (uppdaterar ingrediensdatabasen vid varje sparning)
- Maskinval: välj ALLTID maskinen med mest dedikerat program ur maskindatabasen
  (dedikerat > generellt). Ange exakt programnamn + tid. Respektera maskinens
  "viktigt"-varningar (t.ex. bakmaskinens Cake-program gör kakor skummiga –
  blanda bara, grädda i annan maskin).
- INGEN energidata i HTML! Läggs i `json/energi.json` (se nedan).
- INGEN egen utskrifts-CSS/knappar/delning – site.js sköter allt.

**ENERGI för receptet** → lägg till i `json/energi.json` under "recept":
```json
"FILNAMN.html": [
  { "maskin": "maskin-id", "min": 50, "moment": "Gräddning" }
]
```
Effekt (W) hämtas automatiskt ur maskinfilen, elpris ur maskindatabas.json.

## SÅ SKRIVS EN NY MASKIN

Fil: `json/maskiner/maskin-id.json` (id = små bokstäver + bindestreck, t.ex. `philips-airfryer-xxl`).

```json
{
  "_plats": "/json/maskiner/MASKIN-ID.json  (en maskinfil per maskin – läses in automatiskt)",
  "id": "MASKIN-ID",
  "namn": "Fullständigt namn",
  "typ": "Kategori / Underkategori",
  "varumarke": "Märke",
  "modellnamn": "Modell",
  "asin": "AMAZON-ASIN (om känt)",
  "kapacitet": "T.ex. 5 L, 1200 W",
  "effekt_w": 1200,
  "egenskaper": ["Egenskap 1", "Egenskap 2"],
  "viktigt": ["Varning/begränsning 1 (från manualen)"],
  "lankar": {
    "kop": "https://www.amazon.se/dp/ASIN",
    "bruksanvisning": "URL till manual",
    "tillverkare": "URL"
  },
  "program": [
    {
      "namn": "Programnamn (originalnamn)",
      "typ": "Program/Funktion/Menyprogram",
      "standardtid": "40 min (30 min–2 h)",
      "beskrivning": "Vad programmet gör, verifierat mot manualen.",
      "bast_for": "Rätter det passar för",
      "nyckelord": ["sökord1", "sökord2"]
    }
  ],
  "bild": "images/MASKIN-ID.jpg"
}
```

**REGLER FÖR MASKINER:**
- Programtider VERIFIERAS mot officiell bruksanvisning (sök upp manualen!) – gissa inte.
- `nyckelord` driver rekommendationsmotorn ("vad ska du laga?") – var generös med svenska mattermer.
- `effekt_w` krävs för energiberäkningen.
- Bild: ladda upp `images/MASKIN-ID.jpg` (max 480 px längsta sida, JPEG kvalitet 80).

## DESIGNSYSTEM (färger/klasser som används överallt)

🎨 CENTRAL DESIGNFIL: assets/design.css laddas av site.js på ALLA
sidor EFTER sidornas egna <style> → dess :root-variabler VINNER.
Byt tema för HELA sajten = ändra variablerna i design.css (ETT
ställe): --accent/--accent2 (färger), --bg, --radius, --shadow,
--grad (rubrikbandens gradient). Innehåller även försiktig
gemensam polering (fokusringar, kort-hover, enhetlig fältfokus).
Sidornas gamla :root-block ligger kvar som reserv om design.css
inte laddar – de behöver INTE tas bort.

```css
--bg:#f6f3ee; --card:#fff; --accent:#c0392b; --accent2:#e67e22;
--dark:#2c3e50; --muted:#7f8c8d; --green:#27ae60;
```
- Typsnitt: 'Segoe UI', system-ui, sans-serif
- `.card` = vit box, border-radius 14px, padding ~20px, lätt skugga
- `.machine-step` = grön vänsterkant + ljusgrön bakgrund (maskininstruktion)
- `.warn` = orange vänsterkant + ljusorange bakgrund (varning)
- `.alt` = grå variant (alternativ metod)
- `.badge` = grön liten etikett · `.total` = fet summarad i tabell
- Header: gradient accent→accent2, vit text, rundade hörn

## FLERSPRÅK (🌐-dropdown uppe till höger på alla sidor)

- Svenska = originalspråk (texten i filerna). Andra språk = ordbok i json/sprak/<kod>.json
- sprak.js (laddas av site.js) byter ut ALLA texter – även maskiner/recept/energi
  som renderas dynamiskt (MutationObserver). Valet sparas i webbläsaren.
- Text som saknas i ordboken AUTO-ÖVERSÄTTS via gratis API (MyMemory, ingen
  nyckel) och cachas i besökarens webbläsare – översätts bara en gång per enhet.
  Ordboken vinner alltid över auto (bättre kvalitet). Auto-resultat loggas i
  konsolen → flytta bra fraser till json/sprak/<kod>.json för permanent kvalitet.
  Gräns: ~5000 tecken/dygn per besökare (räcker gott tack vare cachen).
- Manuell översättning läggs i språkfilen under "texter"
  ("Exakt svensk text": "Översättning") eller "monster"
  ("Steg {1} av {2}": "Step {1} of {2}") och slår igenom överallt.
- NYTT SPRÅK: skapa json/sprak/XX.json + lägg till koden i LANGS i assets/sprak.js.
- VIKTIGT för nya recept/maskiner: använd samma svenska standardfraser som
  övriga filer (rubriker som "🧾 Ingredienser", "🥣 Så gör du", "📊 Näringsvärde",
  programtyper som "Menyprogram") – då översätts de gratis av befintliga ordböcker.
  Receptunika texter (beskrivningar, steg) läggs till i språkfilerna vid behov.

## UTSKRIFT & SIDANPASSNING (central: assets/print.js v4 + print.css)

- 🖨️/Ctrl+P öppnar utskriftsdialog med lägen: Hela receptet / Utan bilder /
  Kökskort / Endast ingredienser (inköpslista). Sidantal visas i förväg
  per läge. Senast valda läget minns (localStorage: mk-print-mode).
- ✨ ENDAST RECEPTET (v4-vitlista, automatisk): på receptsidor skrivs BARA
  själva receptet ut – header, receptbild, varningar/tips, ingredienser,
  steg, näringsvärde. Allt annat (betyg, proveniensrad, maskinförslag,
  "Se även", energitabell, anteckningar, QR-kort, FRAMTIDA moduler) rensas
  automatiskt: vitlistan behåller endast recept-innehåll, och alla element
  med id "mk-*" (moduler) utesluts per definition. Ingen dölj-lista behöver
  underhållas när nya moduler byggs.
- STORLEK vid utskrift (v5 – 50%-regeln BORTTAGEN på användarens begäran):
  · NORMAL (standard): naturlig storlek, ingen krympning – så många
    sidor som behövs. BREDDEN fylls ALLTID (hela 186 mm, print.css
    tvingar full bredd + kompenserar vid ev. skalning).
  · TVINGA 1 SIDA (valbart i dialogen): krymper allt till en sida
    (max ner till 62% – därunder blir det oläsligt).
  · Valet minns (localStorage: mk-fit, gamla värden migreras).
- Snygga brytningar: rubriker lämnas aldrig ensamma nederst, steg/tabell-
  rader delas aldrig mitt itu. Kort högre än en A4-sida får brytas inuti
  (annars uppstår nästan tomma sidor). RECEPTNAMNET skrivs automatiskt in
  i Ingrediens-/steg-/näringsrubrikerna på pappret ("🧾 Ingredienser –
  Äppelsmulpaj") så ingen sida blir anonym.
- Utskrifter får alltid: kokboksformat, datumrad, liten QR i sidfoten
  (Hela/Utan bilder; kökskort & inköpslista hålls helt rena).

## CENTRALA DATAFILER (ändra data HÄR, aldrig i HTML)

| Vad | Fil | Nyckel |
|---|---|---|
| Elpris | json/maskindatabas.json | `elpris_kr_per_kwh` (nu: 2.5) |
| Maskineffekt | json/maskiner/<id>.json | `effekt_w` |
| Recepts energitider | json/energi.json | `recept["filnamn.html"]` |
| AI-instruktion | json/maskindatabas.json | `ai_instruktion` |

## MASKINPARK (id → namn, för recept-/energikoppling)

- `midea-mb-fs5017` – Midea riskokare/multikokare (860 W) – ris, långkok, stuvning, kött, soppa, yoghurt, bröd, fisk, ångkok, gröt/risotto, KAKA, varmhållning
- `greenpan-frost` – GreenPan Frost glass/slushmaskin (190 W) – Soft Ice Cream, Slushie, Spiked Slushie, Sorbet, Milkshake, Extrude Clean. 7 texturnivåer. VIKTIGT: min ~4% socker, alkohol 2,8–16% (Spiked), ALDRIG is/fryst i behållaren, extrudera vid pip
- `cosori-twinfry-10l` – COSORI dubbel airfryer (2400 W) – air fry, roast, bake, grill, reheat, dehydrate, sync
- `ninja-af500eucp` – Ninja FlexDrawer airfryer (2470 W) – air fry, max crisp, roast, bake, reheat, dehydrate, PROVE (jäsning!)
- `yumasia-sakura` – Yum Asia riskokare fuzzy logic (610 W) – ris (5 sorter inkl. sushi/tahdig), gröt, ångkok, långkok, soppa, kaka, yoghurt
- `wmf-snacktogo` – WMF torkautomat (250 W) – örter 30–40°C, grönsaker 50–55°C, frukt 57–60°C, jerky 65–70°C, timer 24 h
- `linkchef-grinder` – LINKChef kaffe/kryddkvarn (300 W) – torr- och våtmalning (puls)
- `krups-fdk452` – KRUPS smörgåsgrill (850 W) – toast 3–5 min
- `klaif-pizzaugn` – KLAIF pizzaugn 12" keramisk sten (1200 W) – separat över/undervärme, ~400°C, pizza 60–120 s efter 10–15 min förvärmning
- `silonn-ismaskin` – Silonn ismaskin (160 W) – små/stora kuber 9 st/6 min, självrengöring 30 min
- `clatronic-bba3774` – Clatronic bakmaskin (550 W) – 12 program. VIKTIGT: Cake-programmet (1:50 h: knåda 6+10 min, baka 80 min) ger SKUMMIGA kakor om hela cykeln körs – använd endast 1:a knådfasen (6 min) för att blanda, grädda i annan maskin. Dough-programmet (1:30 h) = knåda+jäs utan bakning, perfekt för pizzadeg. Max 590 g mjöl/7 g torrjäst.

## BEFINTLIGA RECEPT

- `ananaskaka.html` 🍍 – mjuk ananaskaka (Clatronic blandar 6 min → Midea Kaka 50 min)
- `Ananas_Rom_Yoghurt_Slush.html` 🍹 – rom-slush (GreenPan Frost Spiked Slushie N4) OBS alkohol
- `annanasglas_hund.html` 🐶 – hundglass (GreenPan Frost Soft Ice Cream) utan socker/alkohol
- `Mjukglass MAX.html` 🍦 – mjukglass (GreenPan Frost Soft Ice Cream)
- `a4-makaronichips-airfryer-salt--peppar.html` 🥨 – makaronichips (COSORI Air Fry)
- `pizzadeg-bakmaskin-4x250g.html` 🍕 – pizzadeg 4×250 g (Clatronic Dough 90 min → KLAIF-ugn)
- `recept_pitabrod_airfryer.html` 🫓 – pitabröd (COSORI airfryer)
- `recept_proteinshake_saft.html` 🥤 – proteinshake
- `majsbrod-saftig-print.html` 🍞 – saftigt majsbröd

## ARBETSRUTINER FÖR AI-ASSISTENTEN (obligatoriska, användarens beställning)

1. 🧹 WS-RENSNING VAR 10:e KODUPPDATERING: efter var tionde kod-
   uppdatering ska arbetsytan (workspace) rensas – behåll ENDAST
   aktiva filer (site/-mappen = 1:1-spegel av repot) plus SPEC.md.
   Ta bort: uploads/, testfiler, cache-mappar, genererade PDF:er/
   bilder som inte hör till sajten. Räkna uppdateringar löpande.

2. 💡 10 NYA FÖRSLAG VAR 5:e KODUPPDATERING: efter var FEMTE kod-
   uppdatering ska AI:n AUTOMATISKT (utan att användaren ber om det)
   presentera 10 nya förslag som INTE redan finns i SPEC eller
   roadmapen och ALDRIG återanvänds från tidigare listor. Fokus:
   bättre KOD, DESIGN, MINNES- och CPU-ANVÄNDNING. Användaren
   väljer fritt vilka som läggs i checklistan eller byggs – och
   kan avstå alla. Korta (tabellformat), realistiska för GitHub
   Pages.

   Räkneläge vid denna specversion: uppdateringsräknaren börjar om
   på 0 nu. AI:n ansvarar för att hålla räkningen i sitt arbete.

3. 📤 UPPLADDNINGSLISTAN LÄNKAR ALLTID TILL FILERNA I ARBETSYTAN:
   varje filnamn i uppladdningstabellen skrivs som markdown-länk
   direkt till filens plats i arbetsytan (t.ex.
   [app.js](/home/user/site/assets/app.js)) – ALDRIG via separat
   md-fil eller liknande omväg. Dessutom öppnas leveransens
   viktigaste fil i visaren (present_file).

## 🗣️ KOMMANDON (användarens spec-regler – gäller ALLTID)

| Användaren skriver | AI:n gör |
|---|---|
| "förslag" | 25 NYA förslag (aldrig återanvända, ej i SPEC) som gör appen/designen/minnesanvändningen bättre – användaren väljer vilka som läggs i checklistan |
| "töm" | Rensar arbetsytan: ENDAST aktiva filer kvar (site/ = 1:1-spegel av repot); cache/test/temp-filer bort + rapport |
| "checklista" eller "lista" | Visar checklistan (roadmapen) ur SPEC med nummer + status ✔️/⏳ så användaren kan välja vad som ska implementeras |
| "kommande" | Samma som checklista (äldre kommando, behålls) |
| "filer" | De 10 senast ändrade filerna i arbetsytan som tabell med klickbara länkar |

## ROADMAP – BESTÄLLDA FRAMTIDA FUNKTIONER (byggs vid kommande uppdateringar)

Användaren har valt dessa – bygg i denna ordning när de beställs "nästa
punkt på roadmapen" e.d. Följ Centralt-principen: nya moduler i assets/,
data i json/, ALDRIG per receptfil.

1.  🏷️ SEO-TITLAR — ✔️ KLAR (2026-10-10): alla 29 receptens <title>
    omskrivna till "<Namn> – <Maskinmodell(er)> | Mitt Maskinkök"
    (t.ex. "🍕 Pizzadeg – Bakmaskin 4 × 250 g – Clatronic BBA 3774 &
    KLAIF Pizzaugn | Mitt Maskinkök"). Modellerna hämtas ENDAST ur
    receptets egen recept:maskiner-meta (inget hittas på), max 2 st,
    dubbletter mot namnet filtreras. H1 lämnas orörd (receptnamnet är
    ägardata). Central hjälp i assets/seo.js (avsnitt 1b): recept vars
    titel saknar "| Mitt Maskinkök" får SEO-titeln vid sidvisning –
    og:title/twitter:title ärver den automatiskt. nytt-recept.html
    bygger SEO-titeln statiskt för alla FRAMTIDA recept (seoTitel av
    valda maskiners varumärke+modellnamn).
2.  ❓ FAQ PER RECEPT: 2–4 vanliga frågor/svar per recept ("Kan degen
    frysas?"), renderas som kort + FAQPage JSON-LD-schema (extra
    Google-yta, röstsök). Data: json/faq.json (fil → [{q,a}]) eller
    meta-taggar; modul assets/faq.js.
3.  ⏲️ MULTITIMER i kockläget — ✔️ KLAR (byggd i recept.js): flera
    namngivna timers samtidigt i egen rad (#cmTimers), överlever
    stegbyten, pip + vibration + rödblink vid klart, ✕ per timer,
    samma etikett startas om istället för dubblett. Stoppas först
    när kockläget stängs.
4.  ✅ AVBOCKNINGSBARA INGREDIENSER — ✔️ KLAR (byggd i ingrediens.js):
    klicka på raden → ⬜→✅ + genomstruken/tonad, sparas i localStorage
    per recept (mk-bock:<fil>), "↩️ Nollställ avbockade (N)"-knapp,
    avstängt i redigeringsläget, osynligt vid utskrift och i sparad fil.
5.  💰 "BILLIGAST PER PORTION"-TOPPLISTA: sida/sektion som rankar alla
    recept efter kr/portion ur live-kalkylens data ("10 middagar under
    15 kr/portion"). Kalkylen behöver exponera resultat per recept
    (förberäknas i JS på recept.html via samma matchningslogik).
6.  💪 MAKROFILTER — ✔️ KLAR (2026-11-01): receptsamlingen räknar
    kcal/protein per 100 g ur ingrediensdatabasen (kalkyl-läsning
    av varje recepts tabell; ÄRLIGHET: visas endast vid ≥70 %
    viktteckning). Filterknappar 💪 Proteinrikt (≥8 g/100 g) och
    🍃 Lätt (≤150 kcal/100 g), sorteringar "Mest protein" /
    "Lägst kcal", grön makro-rad på korten + kcal/st när
    recept:portioner finns (portionsvakten).
7.  📈 PRISHISTORIK: ingrediens-import.py sparar datum+pris i
    json/prishistorik.json vid varje månadsuppdatering; graf på
    ingredienser.html (canvas, ingen extern lib).
8.  💬 KOMMENTARER PER RECEPT — ✔️ KLAR v2 (assets/kommentarer.js):
    EGEN FLIK under receptet ("📖 Om receptet | 💬 Kommentarer (N)")
    + 🔢 RÄKNARE ÖVERST: "💬 N kommentarer"-pastill i snabb-översikten
    (röd när kommentarer finns), klick scrollar ner + öppnar fliken. En GitHub-
    issue per recept (titel "💬 <filnamn>", label "kommentar", skapas
    förifylld första gången). Kommentarer listas med avatar/namn/
    datum. 🔧 "FUNKADE I EN ANNAN MASKIN?"-rapport: dialog med
    maskindropdown ur databasen + program-fält → grönmarkerad
    rapport ("GreenPan Frost · Soft Ice Cream N4") som ägaren sen
    kan koppla permanent. Skrivande kräver GitHub-konto (förklarat);
    recepten redigeras ENDAST av admin (lösenord) – kommentarer är
    besökarnas kanal.
9.  📷 "JAG LAGADE DETTA!": besökare skickar in bild på sitt resultat
    (GitHub Issue med bild-URL eller upload via spara.js för inloggad
    ägare), galleri per recept.
10. 🔔 PUSH-NOTISER VID NYA RECEPT: PWA-notis "Nytt recept: X!" –
    kräver notification-permission-flöde i app.js + jämförelse av
    receptlistan mot senast sedda (localStorage).
11. 🏅 "VECKANS RECEPT" — ✔️ KLAR (byggd i assets/hem.js, ihop m. 16).
12. 🗣️ RÖSTSTYRT KOCKLÄGE — ✔️ KLAR (byggd i recept.js, täcker även
    roadmap 39): Web Speech API (SpeechRecognition, sv-SE).
    Kommandon: "nästa" · "tillbaka"/"föregående" · "timer"/"starta
    timern" (första tiden i steget) · "läs upp" · "tyst" · "stäng
    kockläge". 🎙️-knapp i kocklägets topprad slår PÅ/AV – mikrofonen
    är ALDRIG på utan aktivt klick och stängs ALLTID när kockläget
    stängs (rostStopp i close()). Grön statusrad visar lyssnings-
    läge + senaste kommandot. continuous-läge med auto-omstart
    (webbläsare avbryter efter tystnad). Saknas API-stödet
    (Brave/Firefox) visas ingen knapp alls. Nekad mikrofon →
    "🚫 Mikrofon nekad" och läget stängs av.
13. 🧾 "VILKEN MASKIN SKA JAG KÖPA?"-GUIDEN — ✔️ KLAR (2026-11-01, kopguide.html: 4 frågor → öppen poängsättning ur json/maskiner/ (typ 40p/kapacitet/program/effekt/bänkyta), topp 3 med motivering + 📖 receptantal ur energi.json + 🔧 maskindatabas-länk + 🛒 Amazon via asin (affiliate.js taggar); budgetfrågan ersatt med bänkyta+prioritet – prisdata saknas i databasen och gissas aldrig). URSPRUNGSBESKRIVNING: 4 frågor (Vad lagar du
    mest? Hur många i hushållet? Budget? Bänkyta?) → sajten
    rekommenderar maskin ur json/maskiner/ (matchning mot typ/
    program/kapacitet) + 🛒 köpknapp (affiliate). Visar även antal
    recept på sajten för maskinen. Egen sida kopguide.html eller
    sektion på maskindatabas.html.
14. 💡 "VISSTE DU?"-FAKTA PÅ MASKINKORTEN: roterande tips ur
    maskinernas viktigt-fält ("Clatronic Cake-programmet ger skummiga
    kakor om hela cykeln körs...") – visas som liten roterande ruta
    på maskinkorten i maskindatabas.html. Unikt originalinnehåll
    (bra för Google/Amazon-godkännande). Central rendering, data
    finns redan i json/maskiner/*.json.
15. 🆚 RECEPT-VERSIONER PER MASKIN: samma recept med maskinflikar:
    "I COSORI: Air Fry 200°C 12 min · I Ninja: Max Crisp 10 min".
    Fliken väljs AUTOMATISKT efter besökarens senast valda maskin
    (localStorage mk-min-maskin). Data: recept:versioner-meta eller
    json/versioner.json (fil → maskin-id → {program, tid, temp});
    modul assets/versioner.js. Källreceptfiler röres aldrig.
16. 🏠 STARTSIDAN 2.0 — ✔️ KLAR (assets/hem.js, laddas endast på
    index): 🌤️ säsongs-/väderhälsning under taglinen (open-meteo
    Kumla utan nyckel; regn→bakdag, ≥22°→glassväder, ≤2°→grytväder;
    reserv = säsongstext per månad), ⭐ VECKANS RECEPT (SLUMPAS per
    vecka: seedad hash av år+veckonr → oförutsägbart men SAMMA för
    alla besökare hela veckan, byts måndag; kort med motivering) + 💰 BILLIGAST
    JUST NU (förenklad priskalkyl mot ingrediensdatabasen, kr/
    portion) som kortpar under hero-sektionen.
17. 🔗 INGREDIENS ↔ RECEPT-KOPPLING: klicka på ingrediens i databasen
    → "används i 7 recept: pizzadeg, majsbröd..." (klickbara piller).
    Omvänt syns kopplingen redan via kalkylens gröna rader. Byggs på
    ingredienser.html: läs alla recept (som recept.html gör), matcha
    varje recepts ingredienstabell mot databasens poster med SAMMA
    matchningslogik som kalkyl.js (norm/matchAll återanvänds –
    exponeras som window.__MK_MATCH ur kalkyl.js eller kopieras).
    Antal-badge i tabellen + expanderbar receptlista per rad.
18. 🏭 TILLVERKAR-SIDOR — ✔️ KLAR (2026-11-01, sektionsvarianten ur specen: märkeschips-rad på maskindatabas.html ur varumarke-fältet med antal, filtrerar galleriet; sitemap-poster per märke väntar tills egna märkessidor ev. byggs). URSPRUNGSBESKRIVNING: gruppera maskiner per varumärke ("dina 2
    Ninja-maskiner") – flik/sektion per märke på maskindatabas.html
    (eller marke.html?m=ninja): märkesfakta (ur TILLVERKARE-kartan +
    maskinernas gemensamma data), alla maskiner + ALLA tillhörande
    recept (byggMaskinRecept återanvänds). SEO-yta: "Ninja recept
    svenska" – sitemap-poster per märke byggs av konvertera.py.
19. 🔍 STAVNINGSTOLERANT SÖK: "pizadeg" hittar pizzadeg – fuzzy-
    matchning (Levenshtein-avstånd ≤2 eller trigram-likhet) i ALLA
    sökfält: recept.html, ingredienser.html, maskindatabasens
    rekommendationsmotor, autocomplete i redigeringsläget. Central
    hjälpfunktion i assets/app.js (window.__MK_FUZZY) som alla
    sökningar återanvänder.
20. 🖥️ KÖKSSKÄRM-LÄGE — ✔️ KLAR (2026-11-01): koksskarm.html –
    mörk helskärmssida för surfplattan: STOR klocka+datum, timers
    (1/3/5/10/15 min + egen; pip via WebAudio + vibration + röd
    blink), 🏅 veckans 3 recept (deterministiskt per vecka ur
    recept-index) + 🎲 Slumpa + 📖 Recepten, Wake Lock med
    visibilitychange-återtag, ⛶-helskärmsknapp. Fettfinger-stora
    knappar (min 52–64 px). Länkad från startsidans verktygsgrupp;
    med i sitemap-robotens rotsidor.
21. ⏲️ FRISTÅENDE TIMERSIDA: äggklocka utan recept (timer.html) –
    flera samtidiga namngivna timers där VARJE TIMER HAR TEXT om
    vad den hör till ("Pasta – spisen", "Jäsning – bunken på
    bänken"). Pip + vibration + titelblink. Funkar offline (läggs
    i sw.js CORE). Delar timerkod med kockläget/multitimern (rp 3).
22. 🚦 NÄRINGSAMPEL — ✔️ KLAR v1 (2026-11-01, assets/ampel.js äger FSA-gränserna (webbverifierade: fett 3/17,5 · socker 5/22,5 · salt 0,3/1,5 per 100 g); 🚦-rad på receptkorten med värden i tooltip; salt & TILLSATT socker räknas EXAKT ur receptraderna, fett kräver ≥70 % databasteckning; MÄTTAT FETT visas EJ – fältet saknas i ingredienser.json, läggs till när datan finns). URSPRUNGSBESKRIVNING: grön/gul/röd märkning per recept för fett/
    mättat fett/socker/salt per 100 g enligt Livsmedelsverkets/
    brittiska trafikljusgränser – liten ampel på receptkorten +
    detaljer vid kalkylen. Data finns redan (live-kalkylen);
    gränsvärden i central tabell i kalkyl.js eller egen modul.
23. 🐶 HUSDJURS-SÄKERHETSVAKT: recept i kategorin Husdjur (eller med
    hund/katt-tagg) kollas AUTOMATISKT mot lista över farliga
    ingredienser (lök, vitlök, choklad, russin/vindruvor, xylitol/
    björksocker, avokado, macadamia, alkohol, koffein) → STOR röd
    varning på sidan + blockerande bekräftelsedialog INNAN sparning
    i redigeringsläget/nytt-recept. Central lista i json eller
    modul (assets/husdjur.js).
24. 👶 BARNVÄNLIG-MÄRKNING: recept utan alkohol och utan stark
    krydda (chili, tabasco, cayenne...) får automatiskt 🧒-badge på
    receptkorten + filter i samlingen. Alkohol-detektering finns
    delvis (GreenPan Spiked-recepten) – återanvänd + utöka.
25. 📅 GARANTIKOLLEN: nya valfria fält i maskinfilerna (kopdatum,
    garanti_manader) → maskinkortet visar "Garanti t.o.m. 2027-08-23
    (14 månader kvar)" och VARNAR gult när <3 månader återstår.
    Redigerbart via maskin-import/maskindatabasens länksystem.
26. ❓ "KAN MAN...?"-SIDOR (SEO-magneter): frågesidor som matchar
    exakta Google-sökningar – "Kan man baka bröd i airfryer?",
    "Kan man göra yoghurt i riskokare?". Svar med sajtens egna
    data: ja/nej + vilken maskin/program + länk till recepten.
    Data: json/kanman.json (fråga → svar/maskin/recept), byggs som
    egna html-sidor av konvertera.py → sitemap. FAQPage-schema.
27. 🏆 "BILLIGARE ÄN SNABBMAT"-JÄMFÖRELSEN: på varje recept (och
    korten): "Pizzan: 12 kr hemma vs ~129 kr levererad – du sparar
    117 kr 🎉". Jämförpriser i central json/jamfor.json (kategori →
    typiskt hämtmatspris, uppskattningar märkta "ca"). Modul i
    kalkyl.js (kr/portion finns redan) – mycket delbart.
28. 🇸🇪 SVENSKA KLASSIKER-SERIEN: pannkakor, köttbullar, kanelbullar,
    risgrynsgröt m.fl. "i dina maskiner" – högvolymsökningar med
    sajtens twist (exakt maskin/program/pris). Skrivs som vanliga
    recept med SEO-titlar ("Kanelbullar i airfryer – Ninja/COSORI").
    En klassiker i taget, användaren väljer ordning.
29. 📋 PROGRAM-LEXIKONET: förklaringssidor per programterm – "Vad
    betyder PROVE på Ninja?", "Vad är Fuzzy Logic?", "Skillnad Air
    Fry vs Max Crisp?". Data: json/lexikon.json (term → förklaring
    + maskiner som har programmet + recept som använder det).
    Egen sida lexikon.html + ord-länkning från maskinkorten.
30. 🗳️ "RÖSTA FRAM NÄSTA RECEPT": startsidan visar 3 receptidéer,
    besökare röstar (Abacus idea-röster, en röst/webbläsare) →
    vinnaren byggs, resultatet annonseras = återbesök. Idéerna i
    json/rostning.json (ägaren fyller i 3 nya per omgång).
31. 🔗 BÄDDA-IN-KORT: embed.html?r=FILNAMN – litet fristående
    receptkort (bild/namn/pris/kcal + länk) som bloggar/forum kan
    lägga in via <iframe>. "</> Bädda in"-knapp på receptsidorna
    som kopierar koden. Gratis bakåtlänkar (SEO).
32. 📲 "LÄGG TILL PÅ HEMSKÄRMEN"-KAMPANJ: snygg egen install-prompt
    för PWA:n (beforeinstallprompt + iOS-instruktion) – "Få Mitt
    Maskinkök som app – gratis, funkar offline". Visas diskret
    efter 2:a besöket (localStorage-räknare), aldrig tjatig.
33. 🖨️ GRATIS PRINTABLES — ✔️ KLAR (2026-11-01, printables.html + printable-matt.html (krm/tsk/msk/dl-definitioner + jäst ⅓-regeln) + printable-airfryer.html (tidskarta UR EGNA recept via energi.json, 16 rader, datummärkt) – alla med QR + URL, @page A4; ugns→airfryer-omräknaren UTELÄMNAD tills tumregeln webbverifierats ordentligt). URSPRUNGSBESKRIVNING: nedladdningsbara PDF:er med sajtens URL –
    konverteringstabell (dl/msk/g), airfryer-tidskarta för kyl-
    skåpsdörren, ugns→airfryer-omräknare. Byggs som print-sidor
    (skriv ut till PDF) + nedladdningssida printables.html.
    Pinterest-vänliga = gratis trafik.
34. 📊 RÖSTNINGS-WIDGET PÅ STARTSIDAN: topp-3 mest röstade förslagen
    (ur json/forslag-lista.json + Abacus) visas på index.html med
    röstknapp direkt på plats – fler ser lådan, fler röstar.
    Byggs i assets/hem.js.
35. 🔔 "NYTT SEDAN SIST"-MARKERING: recept/kommentarer/förslag som
    tillkommit sedan besökarens senaste besök får 🆕-badge.
    localStorage-tidsstämpel (mk-senast-sedd) jämförs mot recept-
    listans/kommentarernas datum. Central modul, badge på kort +
    kommentarsräknaren.
36. 📅 HÅLLBARHETSDATUM PÅ RECEPT-INGREDIENSER: 🫙-poster (recept
    sparade som ingrediens, t.ex. tomatsåsen) får valfria fält
    tillverkad/bast_fore_dagar → ingredienssidan varnar "din
    tomatsås är 5 mån gammal – dags att använda!" + länkar recept
    som använder den. Kopplas till etiketternas bäst före-datum
    (json/hallbarhet.json delas).
37. 🏷️ PRISJÄMFÖRELSE PER BUTIK: samma vara hos flera butiker
    (whey hos Gymgrossisten OCH Tyngre) → posterna länkas (falt
    "jamfor_grupp" eller namn-matchning) och visas ihop med
    "💰 billigast just nu"-pil på ingredienssidan; kalkylen räknar
    med billigaste. Prishistorik per butik när roadmap 7 byggs.

38. 🔔 PRISVAKT (förslag 198): ingrediens-import.py sparar förra
    månadens pris (falt "pris_forra") vid varje prisuppdatering –
    ändras en länkad vara >15 % flaggas den: lista på status.html
    ("📈 Mjölk +18 % sedan förra månaden") + varningsemoji vid
    varan på ingredienser.html. Ingen extra robot behövs – bygger
    på befintlig månadsuppdatering.

39. 🔊 RÖSTSTYRT KOCKLÄGE — ✔️ KLAR (samma bygge som roadmap 12,
    se punkt 12 för detaljerna – byggd i assets/recept.js).

40. 👥 GRATIS ANVÄNDARKONTON (STORT – byggs i etapper): besökare
    ska kunna registrera sig GRATIS, använda allt och lägga upp
    EGNA ingredienser, recept och maskiner. Viktigt: GitHub Pages
    har ingen server – tre realistiska vägar, väljs vid bygget:
    a) 📱 ETAPP 1 "Mitt kök" (enklast, ingen inloggning): egna
       recept/ingredienser/maskiner sparas i localStorage på
       enheten och visas ihop med sajtens – bara för användaren
       själv. Export/import som fil. Byggbart direkt.
    b) 🐙 ETAPP 2 GitHub-inloggning: användare loggar in med eget
       (gratis) GitHub-konto → deras bidrag skickas som förslag
       (Issues/PR) som admin godkänner. Ägarens data skyddas –
       allt publikt går genom godkännande.
    c) ☁️ ETAPP 3 riktiga konton: FIREBASE (användarens val,
       gratisnivån: e-post+lösenord-inloggning + Firestore-databas)
       → publika användarprofiler med egna samlingar. Moderering:
       admin godkänner innan publikt, spam-skydd.
    ⛔ BYGGS INTE FÖRRÄN ANVÄNDAREN UTTRYCKLIGEN SÄGER TILL –
       ingen etapp påbörjas oombedd.
    Adminens egna data (recept/, json/) förblir ALLTID skyddade –
    användarbidrag lagras separat och blandas aldrig okontrollerat
    in. Detaljplan tas fram när etappen beställs.
    ➕ TILLÄGG: kontona ska även ge FAVORITMARKERING av recept
    (hjärta på receptkort + egen "Mina favoriter"-vy). Byggs i
    etapper: ❤️ lokala favoriter (localStorage, ingen inloggning)
    kan byggas när som helst; Firebase-konton synkar dem sen
    mellan enheter.

41. 🖼️ AUTO-SOCIAL-PAKET: varje nytt recept genererar färdig
    Instagram-bildtext + hashtags (svenska + maskinnamn, t.ex.
    #airfryer #ninjacreami #maskinkök) ur receptets metadata.
    Kopiera-knapp i admin-läge (lösenordsskyddat). Modul i
    assets/, ev. robot som lägger texten i receptets meta.

42. 🥗 ALLERGIFILTER: auto-taggning gluten/laktos/nötter/ägg ur
    ingrediensdatabasen (vetemjöl→gluten, mjölk/yoghurt→laktos...)
    → filterknappar på recept.html ("visa glutenfritt") + varnings-
    ikoner på receptkorten. Central ordlista i assets/allergi.js
    eller json/allergener.json. Recepten röres aldrig.

43. 📸 AI-BILDER VID BEHOV — ✔️ KLAR (2026-11-01, AVVIKELSE från ursprungsidén: INGEN API-nyckel i klienten – AGENTEN genererar på admins beställning i byggtid (= plattformsmålet "ingen AI i runtime") → images/recept-ai/<fil>.jpg. Bildkedjan överallt: riktigt foto → AI-illustration (märkt "AI-illustration" på kort, "🪄 AI-genererad illustration" på receptsidan, #mk-ai-tag städas av redigera.js) → SVG-reserv. Första 6 genererade: majsfrallor, snabba frallor, pizzadeg 4×250, grekiskt lantbröd, toastbröd, CREAMi-glass. Fler: säg vilka recept!). URSPRUNGSBESKRIVNING: recept utan egna foton kan (frivilligt,
    lösenordsskyddat, admin väljer per recept) generera en AI-bild
    av slutresultatet via bildgenererings-API → sparas i
    images/recept/<fil>.jpg precis som riktiga foton (📷-flödet).
    Riktiga foton vinner ALLTID över AI-bilder; AI-bilden märks
    diskret ("AI-genererad illustration"). Kräver API-nyckel –
    tjänst väljs vid bygget (gratis/billig nivå).

44. 🧂 KRYDDSKÅPSKOLLEN (förslag 226): central lista över ägarens/
    användarens kryddor → recepten markerar direkt vid ingredienserna
    "har du inte: rökt paprika" innan bakningen börjar. PER KONTO
    (användarens val): byggs först lokalt (localStorage per enhet),
    kopplas till kontosystemet (roadmap 40, Firebase) när det finns
    så kryddskåpet följer med mellan enheter. Kryddlista redigeras
    på egen sida/sektion; matchning mot receptens ingrediensrader
    via samma norm/alias-logik som kalkylen.

45. 🗓️ UNDERHÅLLSPÅMINNELSER (förslag 234): per maskin i databasen –
    "avkalka var 3:e månad", "byt kolfilter", "smörj packning" →
    påminnelselista med datum (localStorage: senast utfört + intervall)
    på maskindatabas.html + diskret 🔔-badge på maskinkortet när
    något förfallit. Underhållsregler läggs i maskinens json-fil
    (falt "underhall": [{namn, intervall_dagar}]) – centralt, aldrig
    per sida.

46. 🎬 RECEPT-TILL-REELS-MANUS (förslag 251): genererar färdigt
    15-sekunders videomanus per recept ur metadata + steg ("Klipp 1:
    häll mjölken · Text på skärm: 18 kr för 3 bägare!") med
    kopiera-knapp. Sänker tröskeln för TikTok/Reels/Shorts.
    Central modul; manus-mallar per kategori (bröd/glass/sylt).

47. 🖼️ DELNINGSKORT-GENERATOR (förslag 252): en knapp per recept → ✔️
   KLART 2026-07-05: Delningskort-generatorn i assets/dela.js: 🖼️-knappen i receptnavet ritar 1200×630-PNG lokalt i canvas (namn+emoji+sajtfärger) och laddar ner den.
    snygg 1080×1080-bild ritas i canvas (receptfoto/hero-SVG + namn
    + kcal + pris + QR till receptet) → laddas ner färdig för
    Instagram/Facebook. Ingen server behövs (allt i webbläsaren).

48. 📱 BOTTENFLIK-NAVIGERING I PWA — ✔️ KLAR (site.js): körs sajten
    som installerad app (standalone) byts topmenyn mot riktiga
    appflikar i botten (#mk-nav.app-bottom: ikon + text, safe-area-
    padding, body.mk-has-bottomnav lyfter mk-top/FAB). EJ på recept-/
    rättsidor (mk-rnav äger botten där). Samtidigt: 📱 MOBILMENYN
    OMBYGGD – ikon + LÄSBAR text under (tidigare bara emojis =
    "svårt att se"), korta namn (Rätter/Varor/Skapa), scrollbar rad
    utan synlig scrollbar, aktiv flik röd med skugga + auto-scroll
    i synfältet, 54px träffytor, aria-label/aria-current.
    index.html:s egen .topnav matchad + kompletterad (Rätter/Varor).

49. 🌗 AUTO-KONTRAST PÅ HERO-TEXT (förslag 262): textskugga/mörk
    overlay på receptheadern beräknas ur bildens ljushet (canvas-
    sampling av uppladdad bild) – texten aldrig oläsbar på ljusa
    foton. Central i hero.js; källfiler röres aldrig.

50. 📋 KRAV-RUTAN (förslag 266): överst per recept en kompakt ruta
    INNAN man börjar läsa: "Kräver: bakmaskin + frys · 24 h vänte-
    tid · 4 ingredienser". Byggs automatiskt ur recept:maskiner-
    metan (maskiner + tider) och ingredienstabellen (antal).
    Central modul – inga receptfiler ändras.

51. 🗜️ BILDOPTIMERINGS-ROBOT (förslag 272): GitHub Action som auto-
    komprimerar nya uppladdade bilder i images/ (>300 kB → JPEG 80%/
    WebP, max 1200 px) och committar tillbaka. Följer robotreglerna:
    original skrivs över först efter lyckad komprimering, aldrig
    kvalitetsförlust under satta gränser, logg i backup/.

52. 🔎 STAVNINGSTÅLIG SÖKNING (förslag 273): receptsöket (och ev.
    ingredienssöket) tål stavfel – "makkaroner" hittar "makaroner"
    (Levenshtein-avstånd ≤2 på ordnivå). Ren JS i recept.html/
    central modul, inga externa bibliotek.

53. 🛠️ DESIGN-DOKTORN (förslag 315): utbyggd konvertera.py –
    inklistrade recept med FEL design (främmande CSS, andra
    klassnamn, inline-röra) byggs om till sajtens standard:
    innehållet EXTRAHERAS (rubrik/beskrivning/ingredienser/steg/
    näring/tips, oavsett hur källan ser ut) och hälls i det rätta
    HTML-skelettet (samma som RECEPT-CHATT.md). Innehållet röres
    aldrig – bara förpackningen. Robotregler gäller: ändringarna
    rapporteras i commit-texten, originalstruktur loggas i backup/
    innan ombyggnad första gången.

54. 📐 MALL-SYNK-ROBOT (förslag 319): när receptmallen/skelettet
    förbättras (nya kort, bättre struktur) uppdaterar roboten ALLA
    befintliga recepts struktur till nya standarden – INNEHÅLLET
    (text, ingredienser, steg, näringstal) förblir helt orört.
    Körs manuellt (workflow_dispatch) med diff-rapport innan push;
    bygger på Design-doktorns extraherings-/ombyggnadslogik (53).

55. 💧 AUTO-SORTERA INGREDIENSER (förslag 321): robot sorterar
    receptens ingredienstabeller blötast-överst automatiskt
    (bakmaskinsordning: vätska i först) med samma hydrerings-
    klassning som kalkylen (vatten/mjölk/yoghurt 80 %/ägg 75 %/
    olja 20 %/torrt). Total-raden ligger alltid kvar sist.
    Endast radordningen ändras – celler/värden röres aldrig.
    Del av konvertera.py/autofix-flödet.

56. 🔄 BYT DEL-KNAPP PÅ RÄTTSIDAN (förslag 329): på ratter/-sidorna –
    "byt riset mot potatismos": varje del får bytknapp som listar
    andra recept/mat-varor av liknande typ → näringen räknas om
    direkt. Valet kan sparas i rättens metadata (admin) eller bara
    lokalt för besökaren (localStorage).

57. 🖨️ MATRÄTTS-UTSKRIFT (förslag 328): kokbokskort för HELA rätten
    på en utskrift – alla delrecept (kortform), mängder på tallriken,
    hopsummerad näring + inköpslista för alla delar. Byggs på
    print-flödet (print.css/print.js) + ratt.js-datan.

58. 🍽️ MATRÄTTER I RECEPTSAMLINGEN — ✔️ KLAR (recept.html): rätterna
    visas som egna kort (gul ram + 🍽️ Maträtt-märke, läses ur
    json/matratter.json) under egen kategori "Maträtter" överst i
    kategorilistan – samma vy som t.ex. 🐶 Husdjur. Korten länkar
    till rättens egna sida i ratter/. Bild: images/recept/<id>.jpg
    om den finns, annars hero-SVG.

59. 🍱 MATLÅDELÄGE (förslag 331): på rättsidan – "gör X matlådor av
    denna rätt" → total batch räknas (delar × antal), inköpsmängder,
    och ETIKETTER per låda via etikettmodulen (namn, datum, näring
    per låda). Meal prep-flöde på en knapp.

60. 🌒 MÖRKT LÄGE (förslag 352): auto via prefers-color-scheme + ✔️
   KLART 2026-07-05: Täcks helt av punkt 237 (mörkt läge byggt 2026-07-05).
    växlare i menyn. ENDAST :root-variablerna byts i design.css
    (mörk palett: bg/card/dark inverteras, accent behålls) –
    Centralt-principen gör att hela sajten följer med. Valet
    sparas (localStorage mk-tema).

61. 📳 HAPTIK (förslag 358): kort vibration vid avbockning av
    ingrediens, timer-klar och lyckad sparning (navigator.vibrate
    – stöds ej på iOS, failar tyst där). Central hjälpare i
    app.js (__MK_VIBRA), respekterar prefers-reduced-motion.

62. 🔄 PULL-TO-REFRESH I PWA (förslag 360): dra ner på recept-
    samlingen/startsidan i app-läge → färsk data hämtas (annars
    fastnar besökare i cache-versionen). Egen touch-gest (ingen
    lib), spinner-indikator, endast i standalone-läge.

63. 🧪 NATTLIG LÄNK-HÄLSOKOLL (förslag 363): robot verifierar alla
    kopplingar recept↔maträtt↔ingrediens (delar som pekar på
    borttagna recept, alias mot borttagna varor, energi.json-
    poster utan recept...) → bruten-lista på status.html +
    logg i backup/. Byggs in i sjalvlakning.py (nytt steg).

64. 🏷️ MATRÄTTS-ETIKETTER (användarens beställning): rättsidorna
    får 🏷️ Etiketter-knapp likt recepten (etikett.js utökas att
    känna igen rättsidor via __MK_RATT_TOT): namn, tillagnings-
    datum, bäst före (frysta lådor +90 dgr), näring per låda ur
    låduppdelningen, samma 6 etikettformat (A4-ark + rulle).
    Perfekt ihop med matlådeläget (59).

65. 📚 SAMLINGAR (förslag 410): egna mappar ("Julbak", "Barnens
    favoriter") som recepten taggas in i – LOKALT (localStorage,
    ingen inloggning). Egen vy/flik i receptsamlingen med
    samlingarna, ➕ "Lägg i samling"-knapp på receptkorten/
    receptsidorna, hantera samlingar (skapa/döp om/ta bort).
    Framtid: synkas via Firebase-kontona (roadmap 40) när de byggs.

66. 📋 KLISTRA IN-KNAPP (förslag 442): knapp vid textarean i
    nytt-recept.html som hämtar urklippet direkt via
    navigator.clipboard.readText() – slipper långtryck+klistra
    på mobil. Kräver behörighetskoll (clipboard-read) med snygg
    reserv: stöds inte API:t (Firefox/äldre webbläsare) döljs
    knappen helt. Samma knapp även i maskin-import.html
    (produktlänken) och matratter.html om det passar.

67. ⏲️ INNERTEMPERATUR-FÄLT (förslag 454): "94–96°C" i recepttext
    känns igen vid parsning → egen 🌡️-pill på receptkortet +
    <meta name="recept:innertemp"> i filen + påminnelse i
    kocklägets sista steg ("Kolla med termometer: 94–96°C").
    Perfekt för bröd (lantbrödet) och kött (pulled kyckling 95°C).

68. 📁 FYSISKA KATEGORIMAPPAR ✔️ STEG 1+2 KLARA & LIVE (2026-10-03,
    push 4d4f0a1 + df002ee via användarens GitHub-token):
    25 recept flyttade till recept/<kategori>/ med stubbar på gamla
    adresserna och json/recept-index.json som modulernas sanning.
    ⏳ ÅTERSTÅR: robotfilerna (.github/workflows/) kunde inte pushas –
    token saknar Workflows-rättighet (lägg till "Workflows: Read and
    write" på token ELLER ladda upp de 4 filerna manuellt). Utan dem
    ser robotarna inte undermapparna (sitemap/index uppdateras fel
    tills de är uppe!). 🔑 ARBETSFLÖDE HÄDANEFTER: agenten pushar
    direkt via token (sparad i /flytt/gh-token.txt utanför repot) –
    inga uppladdningslistor utom för .github/-filer tills scope lagts
    till. Ursprunglig plan: recepten flyttas till recept/<kategori>/ (deg,
    brod, bakning, glass, husdjur, saft, snacks, varmratt, sylt –
    samma id:n som recept.html:s KATEGORIER). Flyttscript FÄRDIGT
    & TESTAT (utanför repot): flyttar 20 filer, skriver om relativa
    sökvägar (../ → ../../), lämnar noindex-STUBBAR på gamla
    platserna (QR-koder/Google/bokmärken fortsätter fungera; betyg/
    kockläge/bockar överlever – nycklarna är per FILNAMN) och bygger
    json/recept-index.json (modulernas nya sanning om sökvägar).
    GENOMFÖRANDE i 3 pushar när token finns: (1) modulfundament –
    recept-index läses av recept.html/hem/kokbok/maskindatabas/
    receptnav/stadare/ratt/nytt-recept m.fl. med GitHub-API som
    reserv, funkar med BÅDE platt & nästlad struktur; robotarna
    (konvertera/sjalvlakning steg6/sprak) görs rekursiva;
    (2) själva flytten + stubbar + index; (3) live-verifiering +
    nytt-recept sparar nya recept direkt i rätt kategorimapp.
    ✔️ STEG 3 KLART (2026-10-03): 📁 REN ROTMAPP (användarens regel
    "inga lösa html-filer i recept/"): stubbarna RADERADE (användaren
    valde ren mapp före redirect-skydd – gamla flata URL:er ger 404).
    🗂️ KATEGORIBYTE = FLYTT i redigeraren: väljs annan kategori i
    editbarens 🗂️-dropdown sparas filen på recept/<ny-kat>/<fil>,
    gamla tas bort (efter lyckad sparning), relativa sökvägar
    justeras vid djupbyte, PLATS-raden säkras (buildCleanHtml tappar
    kommentarer före <html> – saveToSite återinjicerar), besökaren
    skickas till nya adressen. Auto = ligg kvar. 📁 nytt-recept.html:
    kategori-dropdown (gissas ur titel+taggar via KAT_ORD, suffixsäker,
    "saftig" triggar aldrig saft) → sparar till recept/<kat>/<fil>,
    bygger med ../../-sökvägar + recept:kategori-meta. 🤖 MAPPVAKTEN
    (sjalvlakning steg8, körs FÖRE steg6/7): lösa rotrecept flyttas
    automatiskt till sin mapp (meta vinner → ordlista-gissning →
    ovrigt/) med sökvägsomskrivning; kvarglömda stubbar raderas;
    MALL/sökmotorfiler rörs aldrig.

69. 🔄 LÅG↔HÖG-VÄXLARE (förslag 502): Crock-Pot-recept får knapp i
    maskinrutan som räknar om tiden LÅG↔HÖG (11 h LÅG ≈ 5,5 h HÖG,
    faktor ~2). Endast visning – filen ändras inte (mk-lägesval
    per besökare i localStorage).

70. 📜 ÄNDRINGSLOGG-SIDA (förslag 500): robot genererar "Nytt på
    sajten"-sida ur git-historiken – nya recept/maskiner/funktioner
    grupperade per vecka. Länk i sidfoten.

71. 🔍 STAVNINGSTÅLIG RECEPTSÖK (förslag 516): Levenshtein-
    matchningen från kalkyl.js återanvänds i receptsamlingens sök
    ("piza" hittar pizzadegen, "jogurt" hittar yoghurt-recepten).

72. 🧯 BILDROBOT (förslag 519): recept utan foto får sin hero-SVG
    renderad till riktig jpg via Actions (node-canvas i CI) →
    images/recept/<fil>.jpg skapas automatiskt → bilder även i
    delningar (og:image) och Google. Skriver ALDRIG över riktiga
    foton – endast när bild saknas helt.

73. 📷 BESÖKARBILDER "JAG LAGADE DETTA" (användarens beställning):
    efter avslutat kockläge (eller via knapp på receptsidan) kan
    man ladda upp sin bild på resultatet. Flöde: bilden krymps i
    webbläsaren (canvas, max 1200px, samma teknik som verifierad.js)
    → admin inloggad: sparas direkt till images/recept/galleri/
    <fil>-N.jpg via token · besökare: skickas till granskningskön
    (Web3Forms-mail till ägaren) – publiceras EFTER godkännande.
    Bilderna visas som litet galleri under hero-bilden med
    "📷 lagad av besökare"-märkning. Aldrig automatisk publicering
    av främmande bilder (modereringsregel).

74. 🧑‍🍳 VIRTUELL SOUS-CHEF (förslag 522): kocklägets uppläsning kan
    pausa med "säg 'fortsätt' när du är klar" – röstlyssning tar
    vid (samma Web Speech som röststyrningen; knappen/läget döljs
    helt i webbläsare utan stöd, Brave/Firefox-regeln).

75. 📻 KÖKSRADIO I KOCKLÄGET — ✔️ KLAR (2026-10-11, förslag 524):
    ny modul assets/radio.js + stationslista json/radio.json.
    📻-knapp i kocklägets verktygsrad → panel med 7 stationer:
    3 × SomaFM (🎧 Lofi/Groove Salad, 🍸 50/60-tal/Illinois Street
    Lounge, 🕵️ Retro/Secret Agent) + SR P1/P2/P3/P4 Örebro. ALLA
    URL:er ur officiella källor (somafm.com/*.pls resp.
    api.sr.se/api/v2/channels) och verifierade med riktig hämtning
    (audio/mpeg) – inga påhittade länkar. Startar ALDRIG automatiskt
    (endast klick), standardvolym 35% ("låg volym"), volymreglage,
    station+volym minns i localStorage (mk-radio:*), SomaFM-reserv-
    servrar provas automatiskt vid fel, ärligt felbesked annars.
    Radion stängs ALLTID när kockläget stängs (samma princip som
    🎤). Dämpas automatiskt till 25% under 🔊-uppläsning
    (__MK_RADIO.tystare). Panelen överlever stegbyten (placeholder
    #cmRadioRad + mala(overlay) efter varje render). Responsiv:
    flex-wrap-chips + clamp()-typografi.

76. 📺 SPEGLA TILL TV:N (förslag 528): knapp i kockläget visar en
    JÄTTE-QR → öppna samma recept/kockläge i smart-TV:ns webbläsare.
    Ev. synk av aktuellt steg via localStorage-koden i URL-hash.

77. 🧮 CUPS-ÖVERSÄTTAREN (förslag 551): nytt-recepts analys känner
    igen amerikanska mått ("2 cups flour", "1 stick butter", oz/lb/
    tbsp/tsp) → konverteras till gram automatiskt (enhetstabellen i
    enheter.js återanvänds + täthetstabell per ingredienstyp).

78. ⚠️ ALLERGEN-RADARN (förslag 557): ingrediensdatabasen får
    allergen-fält (gluten/laktos/nötter/ägg/soja...) → recepten
    visar varningsrad ("innehåller: gluten, laktos") beräknad live
    ur ingredienserna + allergenfilter i receptsamlingen. Märkning
    baseras ENDAST på databasens fält – aldrig gissning.

79. 🛒 INKÖPSLISTA PER RECEPT (användarens beställning): knapp på
    receptsidan "🛒 Skapa inköpslista" → listan byggs ur ingrediens-
    tabellen (med portionsskalningen inräknad) och kan:
    a) 📧 MAILAS till valfri adress – utan server: mailto:-länk med
       förifylld lista ELLER Web3Forms-utskick (när nyckeln finns)
    b) 📸 VISAS SOM BILD – ren skärmdumps-vy (stor text, bockrutor,
       receptnamn + QR) + "ladda ner som PNG" (canvas-ritad).
    Framtida koppling: butiksval/priser (roadmap-idéerna 479/506/
    552/559 kan bygga vidare på samma lista).

80. 🥫 BURKSALDO (förslag 592): recept med "även ingrediens"-flaggan
    (sylt/sås/buljong, 🫙-poster) får LAGERSALDO: efter avslutat
    kockläge (eller via knapp på receptsidan) frågar sajten "hur
    många burkar/gram blev det?" → saldot sparas på 🫙-posten i
    ingrediensdatabasen (nytt fält lager_g + lager_datum, skrivs
    via spara.js = ägarens data, aldrig robot). När ANDRA recept
    använder ingrediensen (kalkylens matchning) kan saldot räknas
    ner med "jag använde X g"-knapp. Ingredienssidan visar saldo-
    pill ("🫙 ~480 g kvar, kokt 3 okt") + varning när det tryter
    ("dags att koka svartvinbärssylt igen – recept här →").
    Kopplas till hållbarhetsdatum (punkt 36) när den byggs.

81. 🦠 JÄST-KALKYLATORN — ✔️ KLAR, kärnan (2026-10-11, användarens
    order "omvandlare/ersättare mellan torr och färsk jäst i alla
    recept med jäst"): ny modul assets/jast.js på ALLA receptsidor.
    Hittar jästrader i ingredienstabellen (ALDRIG jästflingor/
    näringsjäst/jästextrakt/surdeg; "jäst" utan form = färsk, dvs
    kuben), visar 🦠-rutan under tabellen med omräkningen åt båda
    håll (ägarens regel: TORR = 1/3 AV FÄRSK VIKT) och 🔄-knapp som
    växlar tabellraden till andra formen med omräknad mängd
    (↩️ Receptets original återställer exakt). Endast gram-mängder
    omvandlas – "1 pkt" lämnas (inga gissningar). Per besökare:
    localStorage mk-jast:<fil> (städas av stadare.js), sparade
    filer får ALLTID originaljästen tillbaka via data-mk-jast-orig
    i buildCleanHtml. Live-kalkylen uppdateras (__MK_KALKYL_REFRESH).
    🏷️ RAD-KONVERTERING (användarens regel 2026-10-31: "alltid i
    alla recept där färsk jäst anges, även visa konvertering av
    torr jäst"): mängdcellen får diskret tillägg direkt på jäst-
    raden – "10 g (≈ 3 g torrjäst)" (och omvänt för torrjäst-
    recept). Rader där ägaren REDAN skrivit andra formen ("7 g
    (eller 2 g torrjäst)") lämnas orörda. Runtime-span .mk-jastalt:
    syns även på utskrift, städas alltid ur sparade filer
    (buildCleanHtml), mängd-parsers opåverkade (läser första talet).
    🔢 HELTALSREGELN (användaren 2026-10-31): alla omräknade jäst-
    mängder avrundas ALLTID till närmaste heltal (fmtG), minsta
    visade mängd 1 g – gäller radtipset, 🦠-rutan och växlade rader.
    KVARSTÅR som framtida utbyggnad (byggs vid order): surdegs-
    ersättning + jästid vid olika rumstemperaturer.

82. 👯 DUBBLETTVAKTEN (förslag 609): robot flaggar nästan-identiska
    recept (titel- + ingredienslikhet via Levenshtein) i gransknings-
    kön: "slå ihop toastbröd v1+v2?" – raderar ALDRIG själv.

83. 🏷️ NÄRING PÅ BURKETIKETTEN (förslag 615): etikettgeneratorn ✔️
   KLART 2026-07-05: Redan på plats i etikett.js (kalkylInfo → "kcal/100 g · kr/kg" på etiketten) – bockas av vid genomgång.
    hämtar live-kalkylens kcal/protein/kolh/fett per 100 g automatiskt
    → riktiga innehållsdeklarationer på sylt-/såsburkar.

84. ❄️ KALLJÄSNINGS-KOMPENSATORN (förslag 617): ange kylskåpstemp
    (4–8°C) → jästiden räknas om i recept med kalljäsning. Kopplas
    till jäst-kalkylatorn (81).

85. 🎚️ KRISPIGHETS-REGLAGET (förslag 625): airfryer-recept får
    mjuk↔extra krispig-slider som justerar tid/temp ENDAST inom
    programmets tillåtna spann ur maskinfilen (aldrig utanför).

86. ⏱️ AKTIV/PASSIV TID-SPLIT (förslag 628): receptkorten visar
    "🙋 10 min jobb + 🤖 3 h maskin" – parsas ur ⏱-märkena i stegen
    (maskinsteg = passiv, övriga = aktiv).

87. 🍓 SÄSONGSROTATIONEN (förslag 629): "1 år sedan du kokade
    svartvinbärssylt – bären är i säsong NU!" – kockhistoriken
    (lokal) + säsongsdata per ingrediens → diskret påminnelse på
    startsidan/receptet.

88. 📋 ERSÄTT RECEPT VIA INKLISTRAD HTML — ✔️ KLAR (2026-10-11,
    användarens beställning): ny knapp "📋 Klistra in HTML" i ✏️-
    redigeringsbalken (redigera.js). Hårt-klick-dialog med textarea
    + 📥 urklippsknapp + live-validering (hel fil? <title>?
    recept:namn/<h1>? inte stubb? </html> finns?) – inline-fel,
    aldrig confirm/alert. Normalisering före sparning:
    chatt-skräp före <!DOCTYPE och efter </html> klipps, gammal
    PLATS-rad ersätts med korrekt för NUVARANDE sökväg, relativa
    sökvägar (href/src/content/url()) skrivs om till rätt mappdjup
    (../ ↔ ../../ – klarar inklistrat i både rot- och mappformat).
    Sparas på SAMMA plats som receptet (kategori byts som vanligt
    via 🗂️) via __MK_SPARA; gamla versionen kvar i git-historiken;
    sidan laddas om efter lyckad sparning. Autofix-roboten
    standardiserar sedan som vanligt.

89. 📐 RESPONSIV & WEBBLÄSAR-BAS + 📧 MAIL VIA FÖRSLAGSSIDAN —
    ✔️ KLAR (2026-10-11, användarens beställning "alla sidor
    anpassas för olika skärmar och webbläsare" + "maila mig om
    förbättringsideer via förslagssidan").
    A) design.css RESPONSIV & WEBBLÄSAR-BAS v3 (central, alla
    sidor): text-size-adjust (iOS), overflow-x hidden/clip,
    media max-width 100%, overflow-wrap på rubriker/celler,
    font-family inherit på formulärfält (Safari), tap-highlight
    bort, 16px-fält på mobil (stoppar iOS-zoom), småmobil ≤380px,
    liggande mobil, jätteskärm ≥1800px (17px bas), pekskärms-
    tryckytor, iOS appearance-none, Firefox scrollbar-width thin +
    summary-pekare. ALLT ADDITIVT – skriver inte om sidors design.
    B) forslag.html metod 'web3forms': förslag POST:as till
    api.web3forms.com → MAILAS till ägaren (adressen aldrig i
    repot). Nyckel i json/forslag.json → web3forms_nyckel (delas
    med felrapport.js som redan läser samma fält!). Saknas nyckel
    → automatisk reträtt till github-läget. Misslyckat mail →
    github-reträtt så inget förslag tappas. alert() ersatt med
    inline-besked (Brave-regeln). ✅ AKTIVERAD 2026-10-11:
    användarens Web3Forms-nyckel ligger i forslag.json →
    web3forms_nyckel (publik per design – spamskydd sköts av
    Web3Forms, 250 mail/mån gratis). Förslagslådan OCH
    felrapporterna mailar nu ägaren automatiskt.

90. 🏷️ MASKINTYP I ALLA MASKINNAMN — ✔️ KLAR (2026-10-11,
    användarens regel): överallt där maskiner visas står typen –
    "Clatronic BBA 3774 (Bakmaskin)". Centrala hjälpare i site.js:
    __MK_KORT_TYP(typ) = texten före första "/" utan parenteser;
    __MK_MED_TYP(namn, typ) = namn + " (typ)" MEN aldrig dubbelt
    (hoppar över om typordet redan finns i namnet, t.ex. "Clatronic
    Bakmaskin BBA 3774"). Används i: maskindatabas.html (kortens
    titel), index.html (maskinbandet), maskinmatch.js (förslags-
    namn + syskonlista), nytt-recept.html (förslagslista, extra-
    dropdown, extralista, genererade maskinrutor via boxFor),
    redigera.js (+Lägg till maskin-dialogen → nya rutor).
    Befintliga recepts maskinrutor: maskinlank.js lägger runtime-
    span .mk-masktyp efter länkade namn i .machine-step h3 –
    städas ALLTID av buildCleanHtml + __MK_MASKLANK_RESET, så
    receptfiler ändras ALDRIG. recept:maskiner-metan, metaMask och
    chips behåller gamla formatet (parser-/robotstabilitet).

91. 🗑️➡️🏠 STARTSIDAN EFTER RADERING — ✔️ KLAR (2026-10-11,
    användarens regel "inom 3 sek till startsidan, nu 404"):
    deleteRecipe i redigera.js visar borttaget-skärmen med
    rot-säkra länkar (window.__MK_ROT – tidigare hårdkodad
    ../recept.html → 404 ur kategorimappar) + nedräkning 3→0 och
    automatisk location.href till index.html. alert() vid saknad
    spara-modul ersatt med toast (Brave-regeln).
    SAMMA RUNDA: ⏱ klockformat-buggen i nytt-recepts stegTidUt
    lagad ("3:00 h" blev "00 h" – rostbröds-buggen): regexen tar
    nu \d+(:[0-5]\d)? och stegTimmar räknar "3:00"→3.0 h för
    rimlighetsspärren. Rostbrödsfilen rättad (meta + maskinruta
    → 11. Sandwich 3:00 h).

92. 💚 SWISH-QR-FIXEN — ✔️ KLAR (2026-10-12, användarens felrapport
    "QR-koden på donationssidan funkar inte"): QR-koderna innehöll
    swish://-länken – men SWISH-APPENS SKANNER LÄSER INTE DEEPLINKS,
    den kräver Swish officiella C-format (verifierat mot Swish
    QR-spec v1.7.2 + fungerande öppen källkod):
    "C<nummer>;<belopp>;<meddelande URL-kodat>;<mask>" där mask =
    bitsumma av ÄNDRINGSBARA fält (1 nummer, 2 belopp, 4 meddelande;
    6 = belopp+meddelande fria, numret låst). 07-nummer används som
    de är (10 siffror). stod.html: dator-QR → C-payload med valt
    belopp via api.qrserver.com (Swish egna QR-API saknar CORS →
    kan ALDRIG anropas från webbläsaren, testat). site.js-pillen:
    hade C-format men TOM mask (";;;") → rättad till ";;;6".
    Mobil-flödet (swish://-länk som TRYCKS, inte skannas) var
    korrekt och är oförändrat.

93. 🧊 FRYSETIKETTER (förslag 641, användarens beställning):
    etikettgeneratorn får frysläge – "Tillagad ÅÅÅÅ-MM-DD · ät inom
    X mån" på etiketten, för frysbara rätter som tomatsåsen.

94. 📲 DELA-KNAPPEN (förslag 658, användarens beställning): ✔️
   KLART 2026-07-05: assets/dela.js: 📤 Dela i receptnavet – mobilens delningsark (Web Share API), dator-fallback kopierar länken + toast. Täcker även punkt 259.
    Web Share API på receptsidorna – receptnamn + länk direkt till
    WhatsApp/SMS/valfri app. Döljs i webbläsare utan stöd
    (skrivbords-Firefox m.fl.) – aldrig en död knapp.

95. 🖨️ QR PÅ UTSKRIFTER (förslag 659, användarens beställning):
    print.css/print.js lägger en liten QR-kod till receptets URL på
    varje utskrift – från pappret tillbaka till live-versionen med
    kalkyl, betyg och kockläge.

96. 🔗 %2F-LÄNKBUGGEN — ✔️ KLAR (2026-10-12, användarens felrapport
    "varför saknas kcal på pulled-kyckling-sidan?"): länkar byggda
    med encodeURIComponent på HELA sökvägen gav %2F-URL:er
    (recept/varmratt%2Fpulled...). GitHub Pages SERVERAR sidan (200)
    men webbläsaren ser EN sökvägsdel → ../../ pekar på github.io-
    ROTEN → site.js 404 → INGA moduler (ingen kalkyl/kcal, nav,
    betyg...). Fixat med per-segment-kodning (split('/').map(
    encodeURIComponent).join('/')) i de 4 missade modulerna:
    hem.js (startsidans kort – där användaren klickade!),
    recept.js (relaterade-chips), receptnav.js (sidopilar + pil-
    tangenter, 4 ställen), ratt.js (fetch + länk, 2 ställen).
    LÄRDOM: nya länkbyggen ska ALLTID per-segment-koda.

97. 🧹 RECEPTSTANDARD-VAKTEN — ✔️ KLAR (2026-10-31, användarens
    order "uppdatera till senaste + håll ALLTID alla recept
    uppdaterade via robot"): sjalvlakning.py steg9, körs VARJE
    körning för alltid. A) Näringsblock/näringsrader i ingrediens-
    tabellerna tas bort (SPEC-regeln: live-kalkylen är enda
    sanningen) – exakt-matchning på kända näringsord, "📊 NÄRINGS-
    VÄRDE"-block klipps, riktiga ingredienser/stegtexter röres
    ALDRIG (diffverifierat på lokbrödet: exakt 17 rader bort, allt
    annat identiskt). B) recept:kategori-metan autofylls ur mapp-
    namnet när den saknas (SJÄLVLÄRANDE: mappen är sanningen →
    ✏️-väljaren förvald rätt; 18 recept fixades första körningen).
    sjalvlakning.yml triggas nu även av ändringar i sjalvlakning.py.
    SAMMA RUNDA: 📷 FOTO-v2 i verifierad.js (användarens order):
    "📷 Ta foto nu"-knapp (capture=environment → mobilkameran
    direkt, funkar i PWA-appen) + "🖼️ Välj bild"; 🗜️ adaptiv
    komprimering max 1200px och kvalitet 0.8→0.5 (+krymp till
    1000/800px vid behov) tills ≤250 kB – minsta möjliga disk.
    DATA: Gröna Tomater (hemmaodlade) tillagd i ingredienser.json
    på ägarens order – pris 0 kr, näring som röd tomat, alias täcker
    "tomater, egna" (4 recept får nu kcal/pris). KONSTATERAT:
    recept läggs till/tas bort ur sitemap + recept-index HELT
    AUTOMATISKT av steg6/7 vid varje push (verifierat live med
    raderade pizzadeg-med-50g och nya utan-protein-receptet).

98. ✅ GRÖN BOCK PÅ MASKINRUTAN — ✔️ KLAR (2026-10-31, användarens
    order "tydlig grön bock vid/över maskinen + text om vilken
    maskin som är verifierad"): maskinmatch.js sätter på VARJE
    maskinruta vars maskin receptet självt anger: (1) grön ✓-bock
    först i rubriken, (2) klartextrad i rutan "✅ Verifierad maskin:
    Clatronic BBA 3774 (Bakmaskin) – receptet är provlagat med
    denna" + den ✅-markerade tiden ur recept:testad-metan när den
    finns. Alternativa maskiner avvaktar med ⚠️ i förslagsrutan
    tills de ✅-markeras (varje maskin bedöms för sig – användarens
    modell). 🧪-syskonpillen kvar som förut. Runtime-element
    (.mk-verifmask) – städas ALLTID av buildCleanHtml, filerna
    röres aldrig.

99. 🧩 HTML-ANALYSEN LÄSER HELA RECEPTET — ✔️ KLAR (2026-10-31,
    användarens felrapport "analyserar endast delar"): parseHtml i
    nytt-recept läste ENDAST första <ol> – recept med flera moment
    (deg-steg + gräddningsalternativ A/B som frallorna) tappade allt
    efter första listan. Nu: Gör så här-kortet gås igenom i DOKUMENT-
    ORDNING – alla <ol><li>, A)/B)-etiketter (p>b/.alt>b) och maskin-
    rubriker utan program blir steg; maskinrubriker MED program (·)
    + .why + tips/varningar går till matchningstexten (others) så
    maskinigenkänningen ser allt. Reträtt till gamla beteendet för
    udda format. recept:-metadata återanvändes redan sedan tidigare.

100. 🛡️ INGEN FÖRVERIFIERING — ✔️ KLAR (2026-10-31, användarens
    regel "inga recept man laddar upp ska vara verifierade innan
    användaren har lagat/bakat den"): maskinrutornas gröna bock +
    "Verifierad maskin"-text (punkt 98) och 🧪-syskonpillen visas nu
    ENDAST när receptet är 🌟-verifierat ELLER maskinen ✅-markerats
    med tid i recept:testad. Overifierade recept visar ingen
    verifierings-märkning alls. 📋-inklistringen STRIPPAR dessutom
    recept:verifierad/recept:testad-metas ur uppladdad HTML (mallar
    från chatten kan inte smyga in förverifiering). nytt-recept
    genererar aldrig sådana metas (kontrollerat). Verifiering sker
    ENDAST via 🌟-knappen och "✅ Jag har testat"-flödet.

101. 🧹 VERIFIERING NOLLSTÄLLD + ADMIN-TEXT — ✔️ KLAR (2026-10-31,
    användarens order "rensa i alla recept; när verifierat ska det
    stå om admin verifierat den, annars aldrig"): engångsrensning
    strippade recept:verifierad/recept:testad ur ALLA receptfiler
    (1 träff: glassreceptet) – ren spelplan, admin återverifierar
    efter verkligt bak. All verifierings-text säger nu ADMIN:
    🌟-badgen "Admin har verifierat receptet DATUM", inforutan,
    maskinrutans bock/klartext "✅ Admin har verifierat i denna
    maskin: X (tid)" och receptkortens stjärn-tooltip. Overifierat
    → ingen märkning alls (grindvakten, punkt 100). OBS: rensningen
    är en ENGÅNGSÅTGÄRD – roboten strippar ALDRIG metas (admins 🌟/✅
    skrivs ju dit avsiktligt).
    🧟 LÄRDOM SAMMA RUNDA (zombie-incidenten): cp -r repo→workspace
    SPEGLAR INTE BORTTAGNINGAR – en av ägaren raderad fil låg kvar i
    arbetsytan och återuppstod när recept/ helkopierades vid push.
    NY HELIG SYNKRUTIN: arbetsytan ERSÄTTS helt varje synk
    (rm -rf site && cp -r klon). Vid push av receptträdet: kopiera
    ALDRIG hela recept/-mappen från arbetsytan – endast namngivna
    ändrade filer.

102. 🧩 VERIFIERING PER MASKINDEL — ✔️ KLAR (2026-10-31, användarens
    regel "om recept har fler maskiner ska man verifiera var
    maskindel"): i FLERMASKINSRECEPT räcker 🌟 INTE för grön bock på
    maskinrutorna – varje del kräver egen ✅-markering med tid
    (recept:testad, maskinens id). Overifierade delar får en diskret
    "✅ Verifiera denna maskindel"-knapp i rutan (admin, lösenord via
    markeraTestad-dialogen; programförslaget förifylls ur rubriken).
    ETT-maskinsrecept: 🌟 ELLER ✅ räcker som förut (hela receptet =
    den maskinen). Knappen är runtime (.mk-verifdel) – städas av
    buildCleanHtml.

103. 🔁 SAMMA MASKIN FLERA GÅNGER + 🦠 JÄST I KOCKLÄGET — ✔️ KLAR
    (2026-10-31, användarens regler): A) HTML-analysen fångar nu
    maskinrubrikerna som MASKINDIREKTIV med stegposition (PARSED.
    mbox) – varje rubrik i källan blir en EGEN maskinruta med
    explicit program; Clatronic "8 Dough" + Clatronic "12 Bake" =
    TVÅ rutor på rätt platser (tidigare försvann Dough-steget helt:
    "Starta Program 8 Dough" nämner ingen maskin → inget ankare).
    Direktiven vinner; stegMaskiner fyller bara på för maskiner/
    positioner som saknas. B) Kockläget visar jästkonverteringen:
    ny hjälpare __MK_JAST_ALT i jast.js (heltalsregel + flingskydd)
    används i stegchipsen ("Färsk jäst · 12 g (≈ 4 g torrjäst)"),
    och 🧾-panelen läser tabellen FÄRSKT vid öppning så radtipsen
    följer med.

104. 🎯 VÄLJ DINA MASKINER (förslag 711, användarens beställning):
    onboarding första besöket – besökaren bockar i sina maskiner →
    HELA sajten filtreras till deras kök (receptsamling, förslag),
    localStorage utan konto, synlig "visa allt"-växel. Killer-
    funktionen för återbesök.

105. 🌍 ENGELSK STATISK SPEGEL (förslag 712, användarens beställning):
    språkroboten genererar riktiga statiska /en/-sidor (inte bara
    runtime-översättning) + hreflang-alternates i sitemapen →
    utländska maskinägare googlar in på sina modellnamn.

106. ⭐ STJÄRNOR I GOOGLE-TRÄFFEN (förslag 713) — ✔️ VAR REDAN BYGGD
    (upptäckt 2026-10-31 vid granskning): seo.js injicerar
    AggregateRating i Recipe-schemat ur ÄKTA Abacus-betyg, endast
    när count > 0 (ärlighetsprincipen). Inget att bygga.

107. 🧲 QR-KLISTERMÄRKEN FÖR MASKINERNA (förslag 717, användarens
    beställning): utskrivbart ark (print-optimerat) med en etikett
    per maskin – namn + typ + QR till maskinens recept på sajten.
    Klistras på maskinerna, delbart till vänner med samma modell.

108. 🔀 ALTERNATIVMASKINER FÖR SAMMA MOMENT — ✔️ KLAR (2026-11-01,
    användarens regel "maskiner för samma sak, t.ex. gräddning i
    olika maskiner → ska tydligt stå att det funkar i dessa, men ej
    vara verifierat innan admin verifierar"): maskinmatch grupperar
    receptets egna maskinrutor på programordet efter '·' (bake/
    dough/grill...). ≥2 rutor med OLIKA maskiner på samma nyckel =
    alternativgrupp → varje ruta får klartextraden "🔀 Gräddningen
    funkar även i: X · Y – välj EN maskin" + "⏳ Ej verifierad av
    admin ännu" tills just DEN delen ✅-markerats (då grön bock som
    vanligt, punkt 101/102). Runtime (.mk-altinfo), städas av
    buildCleanHtml.

109. 📍 MASKINPLACERAREN — ✔️ KLAR (2026-11-01, användarens order
    "utforma alla befintliga och kommande recept så"): sjalvlakning
    steg10, körs varje körning FÖR ALLTID. Hittar klungor (≥2 ⚙️-
    maskinrutor i rad följda av odelad <ol>) och flyttar rutorna
    till sina steg med delad lista (start="N") – exakt nytt-recept-
    formatet. Position härleds ALDRIG på gissning: a) ägarens
    "Steg N"-etikett i rubriken, b) rubrikens program/nummer finns i
    EXAKT ETT steg. Olösta rutor kvar överst; rutor utan ⚙️ (⭐-tips)
    och redan sektionerade recept röres aldrig; idempotent.
    SÄKERHETSNÄT: anagram-jämförelse av all text (flytt ändrar
    ordning avsiktligt men varje tecken måste finnas kvar exakt
    en gång) – annars avbryts filen med loggrad. Första körningen:
    5 recept omformade (pulled kyckling, squash, gröna tomat-chips,
    lantbrödet, snabba frallor), 32/32 teckenidentiska, pizzadeg
    (redan sektionerad) orörd. KOMMANDE recept: nytt-recept bygger
    redan formatet; 📋-inklistrade klungor fixas av roboten vid push.

110. 🎨 NY LOGOTYP + 💳 VISITKORT + 🔧 MASKIN-THUMBS — ✔️ KLAR
    (2026-11-01, användarens order): A) Ny logotyp (användaren valde
    mellan 2 AI-kandidater) → images/logo.png (512px, optimerad till
    ~214 kB); inbytt på stod.html, index.html (nav+hero+footer) och
    site.js-faviconen. B) visitkort.html: dubbelsidigt 85×55 mm –
    framsida logo+namn+tagline, baksida QR till sajten + tre USP:ar;
    print-exakt (@page 85mm 55mm, en sida/ark, dubbelsidig-
    instruktion). C) BUGGFIX "Verifierad med <maskiner>" i kokboks-
    remsan (recept.js) var ett OSANT påstående (listade bara metans
    maskiner) → BORTTAGEN. Istället: 🔧 MASKIN-THUMBS ÖVER RECEPTET
    (#mk-maskintop i maskinmatch.js): bild + namn (med typ) + länk
    till maskindatabasen per använd maskin, rubrik "Maskiner som
    används i receptet", status ✅ ENDAST när delen är admin-
    verifierad, annars ⏳ (= "overifierad tills man säger till").
    Runtime – städas av buildCleanHtml.

111. 🍽️ PORTIONSVAKTEN — ✔️ KLAR (2026-11-01, användarens order
    "står det st i receptet är portionsstorleken st och LÅST;
    kalkylen visar kcal/makro för HELA och PER STYCK; annars väljer
    man själv – in i roboten, alla befintliga och kommande"):
    A) sjalvlakning steg11 (för alltid): extraherar antalet ur
    ÄGARENS text – total-raden ("· 8 frallor à 110 g") →
    beskrivningen ("8 kompakta frallor") → titeln ("4×250 g") –
    och skriver <meta name="recept:portioner" content="8 frallor">.
    Aldrig gissning (explicita mönster, 2–48), aldrig överskrivning.
    Första körningen: 20 recept fick metan (8 frallor, 4 bollar,
    12 skivor, 5 st pita...). B) kalkyl.js portionsInfo läser METAN
    FÖRST (last:true = låst, rubrik "Per styck (1 av 8 frallor)") –
    kalkylen visar redan båda kolumnerna (hela + per styck);
    reserv-regexen utökad (frallor/bollar/skivor/st m.fl. saknades –
    majsfrallorna missades). Utan antal → fri portionering som förut.
    SAMMA RUNDA: majsfrallor-bakmaskin.html flyttad recept/sylt/ →
    recept/brod/ (felvald kategori vid publicering) + kategori-meta
    rättad till brod.

112. 🖨️ TRYCKSAKER I SVG + 📄 CHATT-MALL v2 — ✔️ KLAR (2026-11-01,
    användarens order): A) "För utvecklare & AI"-rutan på startsidan
    BORTTAGEN (SPEC/GitHub-länkarna; RECEPT-CHATT.md ligger kvar i
    repot för ägaren). B) visitkort-fram.svg + visitkort-bak.svg
    (85×55 mm) och flyer-a5.svg (148×210 mm) – HELT FRISTÅENDE:
    loggan inbäddad som data-URI och QR-koden genererad som rena
    SVG-rektanglar (inga externa anrop) → perfekta för tryckeri.
    visitkort.html har nedladdnings-/utskriftsrad + flyer-
    förhandsvisning. C) RECEPT-CHATT.md synkad till dagens standard
    (v179): regler 14–18 nya – styckeantal i beskrivning+totalrad
    (portionsvakten), maskinrutor VID sina steg med ol start=N
    (samma maskin får förekomma flera gånger), .alt-block för
    alternativmoment, jäst utan egen konvertering (sajten räknar),
    ALDRIG verifierings-metas/ord; självkollen utökad.

113. 🧹 FORMULÄRTÖMNING + 📱 PWA-IKONER UR NYA LOGGAN — ✔️ KLAR
    (2026-11-01, användarens order + fråga): A) nytt-recept:
    efter lyckad "💾 Spara direkt på sajten" töms HELA flödet
    (tomFormular: textarea, namn/emoji/beskrivning/filnamn/kategori,
    PARSED/SUGGESTED/EXTRA, förslagslistor, resultatkortet döljs) –
    bekräftelsebannern med länk till sparade receptet flyttas UPP
    till inklistringsrutan + "Formuläret är tömt – klistra in nästa!".
    B) Svar på frågan: PWA-ikonerna var INTE nya loggan → nu
    genererade ur images/logo.png: icon-192/512 (10 % marginal →
    säkra som maskable), apple-touch-icon 180, favicon-32. Samma
    filnamn → manifest.json orörd. (= autoförslag 728.)

114. 🌡️ INNERTEMPERATUR-TABELLEN (förslag 738, användarens
    beställning): liten modul på kött- och brödrecept som visar
    klar innertemperatur (t.ex. bröd 96–98 °C, kyckling 72 °C,
    fläskfilé 65 °C – endast webbverifierade värden från
    Livsmedelsverket e.d., aldrig gissade) + bockruta "jag har
    termometer" (localStorage) som styr om rutan visas framhävd.
    Centralt: ny modul i assets/, temperaturdata i json/.

115. 🔁 DUBBLA SATSEN-KNAPPEN (förslag 739, användarens beställning):
    ett klick dubblar alla gram i receptet (via befintliga
    skalningsmotorn) MEN kollar maskinens maxkapacitet ur
    maskindatabasen och varnar tydligt: "⚠️ Clatronic BBA 3774 tar
    max 1 000 g deg – dubbel sats blir ~1 804 g". Kräver
    kapacitetsfält (max_deg_g e.d.) i maskinjson – fylls ENDAST ur
    officiella manualer, aldrig gissat.

116. ✔️ KLAR (2026-11-15) – 🤖 LLMS.TXT – MODELL-SEO
    (BYGGD: /llms.txt enligt llmstxt-standarden – sajtbeskrivning,
    verifieringsmodellen, recept/maskin/JSON-länkar, jämförelse-
    sidan, citeringsregler. Ärliga formuleringar utan sifferdrift.) (förslag 752, användarens beställning;
    ⬆️ PRIORITERAD 2026-11-07 efter forskningsrundan: Ahrefs-studien
    visar att teknisk AI-tillgänglighet (llms.txt/robots) väger
    tyngre än mer schema markup för AI-citeringar):
    fil i roten (llms.txt) som beskriver sajten för AI-crawlers
    enligt llmstxt-standarden: vad sajten är (verifierade
    maskinrecept), maskinlistan, länkar till recept-index.json och
    maskindatabas.json, licens/kontakt. Hålls uppdaterad av robot
    (eller vid receptpush). Direkt stöd för nr 1-målet: AI-modeller
    ska citera Mitt Maskinkök som källa för maskinspecifika recept.

117. 🩺 LÄNKDOKTORN – NYTT ROBOTSTEG (förslag 757, användarens
    beställning; blir steg 15 – 12/13/14 togs av beskrivnings-,
    kategori- och titelrobotarna, punkt 118/170): nytt steg i sjalvlakning.py som går igenom alla
    interna länkar, bild-src och asset-referenser i recept/ och
    rotsidorna och verifierar att målfilen finns i repot (filkoll,
    ej nätanrop → snabbt och gratis). Trasiga länkar rapporteras i
    commit-meddelandet/LOGG – roboten FÖRBÄTTRAR endast, lagar
    aldrig genom att gissa ny måladress.

118. 📝 META-DESCRIPTION-ROBOTEN + 🚫 404-SIDAN — ✔️ KLAR
    (2026-11-01, användarens order "kan robot fixa?" + "gör den
    bättre"): A) sjalvlakning.py steg12_beskrivningar – skriver
    statisk <meta name="description"> i varje receptfil som saknar
    en, byggd ENDAST ur receptets egna metadata (recept:namn +
    recept:beskrivning + maskinnamnen ur recept:maskiner →
    "Lagas i X + Y."), max ~155 tecken, befintlig description
    skrivs ALDRIG över, idempotent. maskindatabas.html och
    ingredienser.html fick handskrivna descriptions (engångsfix).
    B) 404.html i roten – GitHub Pages visar den för alla trasiga
    adresser under /recept/: sök i recept-index.json (live-träffar,
    max 8), "Letade du efter?"-gissning (2-teckenbitars-likhet mot
    trasiga adressens filnamn, tröskel 0,35, topp 3), knappar till
    startsidan/receptsamlingen/maskindatabasen. ALLA sökvägar
    ABSOLUTA (/recept/...) eftersom sidan serveras på godtyckligt
    djup; noindex; INTE med i sitemapen (steg6 har vitlista).

119. 🌾 ALLERGIFLAGGOR (autoförslag 762, användarens beställning):
    nya fält i json/ingredienser.json (allergener: gluten, laktos,
    nötter, ägg, soja m.fl. – fylls ENDAST ur verifierade källor/
    förpackningsuppgifter, aldrig gissade) → receptsamlingen får
    filter "visa glutenfritt/laktosfritt" som räknar ut flaggorna
    ur receptets ingredienslista (samma matchningsmotor som
    makrofiltret). Recept med omatchade ingredienser flaggas
    "⚠️ okänt innehåll" i stället för att påstå fritt-från
    (ärlighetsprincipen – aldrig lova fel vid allergi).

120. 💤 JÄSNOTIS – RIKTIG PUSH-NOTIS (autoförslag 765, användarens
    beställning): när en timer (jäsning m.m.) är klar skickas en
    riktig systemnotis via service workern (Notification API +
    sw.js showNotification) – fungerar även med skärmen släckt
    eller annan flik öppen, i installerad PWA även på Android.
    Behörighet frågas FÖRST när användaren startar sin första
    timer (aldrig vid sidladdning), tyst reserv = dagens
    WebAudio-pip + vibration + blink i koksskarm.html behålls.

121. 📣 DELNINGSKORT + 🖼️ LÄTT LOGGA + ♿ KONTRAST — ✔️ KLAR
    (2026-11-01, användarens beställning "bygg A+B"):
    A) Statiska og:-taggar (type/site_name/locale/title/description/
    url/image 512) + canonical + twitter:card på ALLA 12 rotsidor –
    Facebook/WhatsApp-skrapare kör aldrig JS, så seo.js räckte inte;
    6 sidor som saknade meta description fick en (nytt-recept,
    maskin-import, forslag, status, koksskarm, visitkort).
    B) images/logo-nav.png (64 px) i nav+footer och logo-192.png i
    hero/stod – och site.js-favicon bytt från 220 kB-loggan till
    favicon-32.png (≈2 kB) på ALLA sidor. Kontrast: --muted
    #7f8c8d → #5f6e70 (≈5,3:1, klarar WCAG AA 4,5:1) i rotsidor,
    design.css, moduler och alla receptfiler (assets/logo.svg är
    grafik och rördes avsiktligt INTE).

122. 🐛 TRE UI-FIXAR (användarens felrapport med skärmbilder,
    2026-11-01): A) recept.html hade TVÅ "Nytt recept"-kort (båda
    → nytt-recept.html) – dubbletten borttagen, kvar: ett Nytt
    recept-kort + Importera recept. B) visitkort.html fick
    "🏠 Till startsidan"-knapp överst (no-print). C) Föräldralösa-
    skannern i redigera.js (dialogen "🧹 Omnämnda men saknas i
    tabellen") AVSTÄNGD – gav falsklarm ("socke") och föreslog
    radering av hela instruktionssteg och infotexter. Ska EJ visas
    automatiskt. Städpanelen vid aktiv radering av tabellrad är
    OFÖRÄNDRAD kvar; funktionen finns kvar bortkommenterad.

123. 🐛 VERIFIERINGS-LÄSFELET + 📥 IMPORT FLYTTAD (användarens
    felrapport "varför kan den inte läsa?" + order, 2026-11-01):
    A) "kunde inte läsa receptfilen" vid ✅ Testad & lyckad!:
    maskinmatch.js och verifierad.js läste recept/<BASNAMN> men
    recepten ligger i recept/<kategorimapp>/ sedan mappflytten –
    båda har nu redigera.js-mönstret (fsokvag ur rot-djupet via
    __MK_ROT). verifierad.js: fname (basnamn) används fortsatt för
    BILDNAMNET images/recept/<basnamn>.jpg. B) Importera recept
    bor nu INUTI nytt-recept.html: knapp "📥 Har du redan en färdig
    receptfil?" under Klistra in-rubriken → samma modal/kontroll
    som förr (alert() ersatt med inline-varning enligt regeln);
    kortet+modalen+JS borttagna ur recept.html (endast ETT kort
    kvar: Nytt recept).

124. 🏷️ KATEGORICHIPS PÅ STARTSIDAN (förslag 775, användarens
    beställning): klickbara chips (Bröd/Glass/Snacks...) på
    startsidan som hoppar direkt till kategorin i receptsamlingen.

125. 🔡 TEXTSTORLEKSVÄXLARE PÅ RECEPTSIDOR (förslag 782, användarens
    beställning): A−/A⁺-knappar på själva receptsidan (kockläget
    har redan egna) – köksavstånd & äldre ögon; sparas per besökare.

126. 🧲 "TILL TOPPEN"-KNAPP — ✔️ KLAR (2026-11-01, i site.js: endast recept-/maskindatabas-/ingredienser-/matratter-sidorna, vänstra hörnet (FAB:en äger högra), visas efter en skärmlängd, aria-label, smooth scroll). URSPRUNGSBESKRIVNING (förslag 790):
    flytande ⬆️-knapp på långa sidor (receptsamlingen, maskin-
    databasen, ingredienser) – visas först efter en skärmlängds
    skroll, aldrig i vägen för receptens verktygsrad.

127. 🏠 LOGGA+HEMKNAPP ÖVERALLT + 📖 ÄRLIG STATISTIKRAD +
    🧑‍🍳 BÄTTRE KOCKLÄGE — ✔️ KLAR (2026-11-01, användarens order):
    A) site.js-navets märke bytt från gamla logo-mark.svg till NYA
    logo-nav.png → nya loggan + hemlänk på ALLA sidor som laddar
    site.js (alla utom 404/visitkort/generator – 404 och visitkort
    har egna 🏠-knappar). B) Startsidans statistikrad sa "recept
    med verifierade program" trots 0 verifieringar → nu ärligt
    "recept med exakta maskinprogram" (båda ställena: statisk +
    livestatistiken). C) Kockläget: 🔘 klickbara stegprickar
    (grön=klarad/vit=nuvarande/grå=kvar, 3–30 steg) för direkthopp,
    👀 "Nästa:"-förhandstitt ovanför knapparna (HTML-escapad),
    📳 vibration vid timerklart (som köksskärmen). Befintligt
    (wake lock, svep, piltangenter, A−/A⁺, timers+beep, uppläsning,
    röststyrning, radio, 🧾-panel, position sparas) orört.

128. 🧊 FRYS-QR MED DATUM (autoförslag 808, användarens beställning):
    etikettvariant där QR-koden öppnar receptet OCH bär med sig
    infrysningsdatumet (t.ex. ?fryst=2026-11-01) → receptsidan
    visar "🧊 Infryst för X veckor sedan" vid skanning. Byggs ihop
    med frysetiketterna (93)/Etikett 2.0 – samma utskriftsflöde.

129. 🥛 INGREDIENSBYTEN (autoförslag 810, användarens beställning):
    recepten kan visa byten av typen "Ingen turkisk yoghurt hemma?
    Kvarg 10% funkar" – ENDAST ägarens EGNA testade byten (skrivs
    in via ✏️-redigering eller egen liten admin-dialog), ALDRIG
    gissade ersättningar. Lagras i receptfilen (recept:byten-meta
    eller .alt-block), visas diskret vid ingrediensraden.

130. 📲 KÖKSSKÄRM→MOBIL-QR (autoförslag 821, användarens
    beställning): liten QR i köksskärmens hörn som pekar på
    sajten/veckans recept → skanna med mobilen och fortsätt där.
    Ingen server behövs – koksskarm.html genererar QR-adressen
    lokalt (api.qrserver som övriga QR-koder).

131. ✅ HÅLL-INNE-VERIFIERING PÅ MASKINRADEN — ✔️ KLAR (2026-11-01,
    användarens order "klick tar en bara till maskinen – håll 3 sek
    ska verifiera, men behöver lösen då"): chipsen i #mk-maskintop
    behåller klick = maskindatabasen, men HÅLL INNE 3 sekunder
    (touch eller mus) → markeraTestad-dialogen med lösenordslåset
    som vanligt + vibration som kvittens. Programförslaget förifylls
    ur recept:maskiner-metan (matchning på varumärke/modellord).
    iOS-callout/textmarkering avstängd på chipsen; rubriken
    förklarar båda gesterna. Efter lyckad verifiering byggs raden
    om direkt (⏳ → ✅). Tidsgränsen styrbar via __MK_HALL_MS (test).

132. ⚖️ SKALNING SKILD FRÅN KALKYLEN + 🔄 FÄRSKT KOCKLÄGE +
    🍞 LIMPA-BILD — ✔️ KLAR (2026-11-07, användarens order
    "portionsvalen är endast för att räkna kcal i livekalkylatorn –
    ovanför receptet ska man välja dubbel eller halv sats" +
    "varför visar kockläget annorlunda?"):
    A) portion.js-panelen (portionsstorlek/portioner/önskad kcal)
    skalar ALDRIG ingredienserna längre – ren beräkningspanel
    (gamla ±-skalningen var källan till zombie-×0,13 som sparades
    och gjorde att tabell ≠ kockläge). B) NY SATSVÄLJARE
    (#mk-satsval i skala.js) ovanför receptet: ×½ / ×1 / ×2 via
    samma motor som Skala-verktyget, sparas per recept
    (mk-sats:<fil>), lila aktiv-markering, badge+Återställ som
    förr; skala.js exponerar __MK_SKALA_F + "mk-skala"-händelsen
    (portion.js räknar om "Hela satsen"-raden live). C) Kockläget
    läser ingredienstabellen FÄRSKT vid varje öppning
    (lasIngredienser() + "Ställ fram allt"-steget byggs om) →
    alltid samma mängder som sidan. Stegtexternas egna inbakade
    tal skalas av skala.js i .card/.machine-step som förr.
    D) images/recept-ai/snabba-frallor-bakmaskin.jpg omgjord till
    HEL LIMPA (användarens rättelse: bakmaskinsgräddning ger limpa,
    inte frallor). #mk-satsval i redigera.js-städlistan.

133. ⚖️ SATS I KOCKLÄGET + 📅 VERIFIERINGSDATUM + 🌟 ÄRLIG KNAPP +
    📱 IKON-V2 — ✔️ KLAR (2026-11-07, användarens order):
    A) ⚖️-knapp i kocklägets topprad (visar ×1/×2/½, klick cyklar)
    – samma skalmotor och samma sparade per-recept-val som
    satsväljaren på sidan; "Ställ fram allt"-steget byggs om direkt
    (uppdateraIngSteg()). Finns på ALLA recept (skala.js laddas
    överallt). B) markeraTestad sparar nu datum i recept:testad:
    "8. Dough, 1:30 h (verifierad 2026-11-07)" → syns i gröna
    bocktexten automatiskt. C) Kontroll på användarens fråga: INGA
    verifierings-metas fanns i något recept (datan var redan ren) –
    det som såg ut som ett påstående var 🌟-knappens etikett
    "Verifierat"; den heter nu "Verifiera" tills receptet faktiskt
    är verifierat. D) manifest-ikonerna fick ?v=2 så Android byter
    hemskärmsikon vid nästa manifestkoll; iOS kräver fortfarande
    ominstallation (ta bort från hemskärmen → Dela → Lägg till).
    E) Svar: smarta loggningen FINNS (assets/logg.js "Svarta
    lådan"): ?logg=1 i adressen eller tryck L 5 ggr → panel med
    live-logg + ⬇️ Export (mk-logg.json → klistra in i chatten).

134. 🍞 SKIVLÄGE = PRIMÄR PORTION PÅ LIMPOR — ✔️ KLAR (2026-11-07,
    användarens order "på alla brödrecept ska portionsstorlek
    räknas per skivor och skivbredd, om det inte står att det är
    en fralla"): portion.js skiljer nu LIMPA (brödord utan
    fralla/bulle/boll/muffin/scones i namn/taggar/portioner-meta/
    titel) från FRALLA. Limpa-läget: skivtjocklek + limpans längd
    är HUVUDKONTROLLERNA; skivans vikt och antal skivor är
    automatiska (readonly) – "Per skiva (1,5 cm ≈ 62 g): kcal,
    protein, kolh, fett, kr" + "Hela limpan → X skivor"; 🔥 Önskad
    kcal/SKIVA räknar baklänges till skivtjockleken. Frallor/
    styckrecept behåller gram/portioner-läget som förr. Satsvaktorn
    (×½/×2) räknas in i skivvikten.

135. 🤖 LOG.MD-RAPPORTEN + 🔪 SKIVANTAL UTAN LÄNGD — ✔️ KLAR
    (2026-11-07, användarens order): A) Svarta lådan-panelen har ny
    knapp "🤖 log.md → repot": sammanställer ALLA fel (FEL/
    FEL-promise/konsol-error/fetch-FEL/fetch-KRASCH) 100 % AI-vänligt
    (markdown: miljötabell + numrerade fel med data + 15 kontext-
    händelser före första felet) och APPENDAR till /log.md i repot
    via __MK_SPARA (adminlösen; spara.js efterladdas vid behov;
    tak ~140 kB → äldsta rapporter rensas). Basfilen /log.md
    skapad. B) Skivläget (134) förenklat på användarens order
    "limpans längd behövs inte": ANTAL SKIVOR är nu enda kontrollen
    (±-knappar; förval ur recept:portioner-metan, annars 20) →
    skivvikt = satsvikt/antal; önskad kcal/skiva räknar antalet
    baklänges. Inga cm-fält kvar.

136. 📋 KOPIERA FRÅN LOGGEN — ✔️ KLAR (2026-11-07, användarens
    order "kunna kopiera från loggen"): ny knapp i Svarta lådan-
    panelen som lägger AI-felrapporten (samma som log.md-sektionen)
    i urklippet – finns inga fel följer de 50 senaste händelserna
    med i stället. navigator.clipboard med execCommand-reserv;
    kvittens "✅ Kopierad!". Klistra in direkt i AI-chatten.

137. 📰 "NYTT PÅ SAJTEN" (autoförslag 854, användarens beställning):
    ruta på startsidan med de senaste tillskotten/ändringarna –
    byggs ur ÄKTA data (git-datum via robot som skriver
    json/nytt.json vid varje push, t.ex. "🍞 Majsfrallor – nytt
    recept 2026-11-05" / "🔧 Ninja AF500 uppdaterad"), aldrig
    handskrivna nyheter. Max 5 rader, länkade, med datum.
    Robotdelen i sjalvlakning.py (nytt steg), rutan i index.html.

138. 🔄 BAKGRUNDSSYNK AV BETYG (autoförslag 857, användarens
    beställning): röstar/betygsätter besökaren OFFLINE (stugan!)
    köas handlingen lokalt och skickas automatiskt när nätet
    kommer tillbaka – Background Sync API i sw.js där det stöds,
    annars online-händelsen som reserv. Gäller betyg.js (Abacus)
    och ev. kommentarer. Aldrig dubbelskick (kö med id:n).

139. 🖼️ iOS-SPLASHSKÄRMAR (autoförslag 858, användarens
    beställning): apple-touch-startup-image-länkar med genererade
    laddbilder (loggan på varm gradient) för de vanligaste
    iPhone-/iPad-storlekarna → appen startar snyggt i stället för
    vit ruta. Bilderna genereras ur images/logo.png (samma
    PIL-flöde som PWA-ikonerna), läggs i images/splash/.

140. 💚 DISKRET STÖD-NUDGE I KOCKLÄGET (autoförslag 859,
    användarens beställning): var 5:e "✅ Klart!" (saved.cooked-
    räknaren finns redan) visas en liten vänlig rad i stängnings-
    ögonblicket: "Gillar du sajten? ☕ Swish/Ko-fi" med länk till
    stod.html – ALDRIG modal/blockerande, lätt att vifta bort,
    visas aldrig två lagningar i rad.

141. 🍟 AF-TID & VÄNDNING I VERIFIERINGEN — ✔️ KLAR (2026-11-07,
    användarens order "alla recept som använder AF: registrera tid
    och om man ska vända – ska automatiskt hamna i instruktionerna
    och stå vilken maskin"): verifieringsdialogen får på AIRFRYER-
    maskiner (typ-fältet) två extrafält: ⏱️ Faktisk tid (min) +
    🔄 Vänd/skaka halvvägs. Vid sparning: A) vändningen följer med
    i recept:testad-metan ("· vänd halvvägs"), B) en grön
    .mk-aftid-rad skrivs PERMANENT in i receptfilen direkt efter
    maskinens ⚙️-rubrik (h3-matchning på varumärke/modellord;
    reserv: efter "Gör så här"-rubriken): "⏱️ COSORI …: 12 min ·
    🔄 vänd/skaka halvvägs (verifierad datum)" – syns för ALLA
    besökare, gammal rad för samma maskin ersätts (data-mid).
    Gäller automatiskt alla nuvarande och kommande AF-recept.

142. 🔢 PIN-LÅSET + 🔐 ADMINPANELEN — ✔️ KLAR (2026-11-07,
    användarens order "byt hela lösen till en pinkod som admin
    anger vid första inloggningen, ny efter 20 dagar, adminpanel
    för pin och epost bakom samma pin"):
    A) spara.js: FÖRSTA upplåsningen = gamla lösenordet en sista
    gång → "Skapa din PIN" (4–12 siffror, ×2) → json/las.json
    skrivs om med pin_hash (saltad SHA-256) + pin_datum + epost –
    legacy-lösenfälten försvinner HELT. Därefter frågar alla lås
    PIN (numerisk dialog, 3 fel → startsidan som förr).
    B) 20-DAGARSREGELN: är PIN:en äldre än 20 dagar tvingas nytt
    val direkt efter lyckad upplåsning (avbryt = förblir låst).
    C) losenord.html OMBYGGD till ADMINPANEL bakom samma PIN:
    status (satt-datum, dagar till tvingat byte, e-post), byt PIN,
    byt admin-e-post – allt sparas direkt till las.json via
    GitHub-flödet (inga manuella klistringar längre).
    D) ÄRLIGHETEN dokumenterad i både fil och panel: hashen är
    publik → grinden stoppar nyfikna; riktiga skyddet är GitHub-
    nyckeln i adminens webbläsare. API: __MK_SPARA.pinByt/lasInfo.

143. 🔐 PANEL-LÄNK + 🍟 AF-TILLBEHÖR + 🔑 BITWARDEN-AUTOFYLL —
    ✔️ KLAR (2026-11-07, användarens order): A) "🔐 Adminpanelen"
    ligger nu LÄNGST NER i Verktyg & data-rutan på startsidan.
    B) Panelen har ny sektion 🍟 AF-tillbehör: välj airfryer →
    chips-lista med ✕, ➕-fält – sparas i maskinens json
    (tillbehor: [...]) och visas automatiskt som 🧺-rader på
    maskinens kort i maskindatabasen. C) BITWARDEN: riktig
    Bitwarden-/passkey-INLOGGNING kräver server (statisk sajt har
    ingen) – MEN PIN-dialogen är nu autofyll-vänlig (dolt
    username-fält "maskinkok-admin" + autocomplete=current-password,
    nya PIN-fält = new-password) → Bitwarden/iOS/Chrome ERBJUDER
    att spara och autofylla PIN:en. Passkey-grind (WebAuthn,
    klientside) kan byggas som framtida roadmap-punkt om så önskas.

144. 🔁 PROGRAMÖVERSÄTTAREN (förslag 871, användarens beställning):
    central tabell över programsynonymer mellan maskiner ("8. Dough
    på Clatronic ≈ Knåddeg/Pizza Dough på andra bakmaskiner") –
    byggs ENDAST ur maskinernas manualverifierade programlistor
    (json/maskiner/), visas i maskindatabasen + som hjälp i 🔀-
    alternativrutorna på recepten. Data i json/, aldrig gissade
    kopplingar – okänd motsvarighet visas som "ingen direkt
    motsvarighet".

145. 💶 KOSTNAD PER KÖRNING + 📊 PER ANVÄNDNING (förslag 870+874,
    användarens beställning): A) maskinkortet visar kostnad per
    körning = effekt_w × programtid × elpris (elpriset ur energi-
    modulens befintliga källa). B) Nya ägarfält i maskinjson:
    kopt_ar och pris_kr (fylls av ägaren via maskindatabasens
    ✏️-dialog) → "har kostat X kr per användning hittills"
    (pris / antal loggade körningar ur energi/lagningsdata).
    Utan ifyllda fält visas inget – aldrig gissade priser.

146. 📦 RESERVDELSLÄNKAR (förslag 873, användarens beställning):
    valfritt reservdelar-fält per maskin (paddel, packning, korg,
    filter...) med namn + amazon-asin → 🛒-länkar på maskinkortet
    (affiliate.js taggar som vanligt). Hanteras i adminpanelens
    maskinsektion i stil med AF-tillbehören. Endast delar ägaren
    själv lagt in – inga autogissade produkter.

147. 📚 SYNLIGA MANUALCITAT (forskningsdrag 5, användarens
    beställning 2026-11-07): maskinsidorna och maskinrutorna ska
    citera bruksanvisningen SYNLIGT med namn + länk i brödtexten
    ("Program 8. Dough, 1:30 h – Clatronic BBA 3774 bruksanvisning,
    sid X") – inte bara som länk i länklistan. Forskningsstöd:
    sidor som själva citerar källor med namn+URL belönas i
    AI-citeringsurvalet (ChatGPT-studien 2026). Sidhänvisning
    endast där den faktiskt är känd – aldrig påhittade sidnummer.

148. 🎨 DESIGNRUNDA HÖG: SNABBVAL + GLOBALT SÖK + MASKINVÄLJARE —
    ✔️ KLAR (2026-11-07, användarens prioriterade designlista):
    A) Snabbvalsknappar byggdes – men TOGS BORT 2026-11-08 på
    användarens feedback ("bara repetition"): startsidans
    befintliga stora kort (Receptsamlingen/Maskindatabasen/
    Nytt recept) VAR redan de tre knapparna. Lärdomen: inventera
    befintlig UI innan nya element läggs till. B) 🔍 GLOBALT SÖK (assets/sok.js, laddas överallt av
    site.js): 🔍-knapp i navet på ALLA sidor → overlay som söker
    recept + maskiner + ingredienser samtidigt (grupperade
    träffar, Esc stänger, %2F-säkra länkar, maskinparken
    sessionStorage-cachas). C) recept.html: maskinFLIKARNA ersatta
    med kompakt 🔧-väljare ("Alla recept" standard) – skalar
    obegränsat och löser även mobilflik-problemet (designlistans
    Låg-punkt). setTab finns kvar som bakåtkompatibelt alias.

149. 🎯 "VAD SKA DU LAGA?"-FRAMTRÄDANDE (designlistan Medel,
    användarens beställning): köpguide/laga-flödet lyfts på
    startsidan och i receptvyn – matchar hur folk tänker.

150. 💚 STÖD SAJTEN SYNLIGARE (designlistan Medel, användarens
    beställning): hjärtknapp i headern + tydlig footer-placering
    (utan att vara påträngande – aldrig modal).

151. 📂 "MER"-MENY FÖR VERKTYGEN (designlistan Medel, användarens
    beställning): Hälsokontroll/Förslagslåda/Printables/Köksskärm/
    Visitkort samlas under en "Mer"-punkt i navigeringen →
    mindre rörigt huvudnav.

152. 🏠 STARTSIDERADER (designlistan Låg, användarens beställning):
    "Senast lagade" (lokalt) · "Populära just nu" (äkta räknare) ·
    "I säsong" – byggs ihop med 137 Nytt på sajten.

153. ⌨️ SÖKGENVÄG "/" (autoförslag 891, användarens beställning):
    tryck / på tangentbord (utanför inmatningsfält) → globala
    sök-overlayn öppnas, som på GitHub. Desktop/köksdator-vinst.

154. 📱 APP-GENVÄGAR I MANIFESTET (autoförslag 895, användarens
    beställning): manifest.json shortcuts – långtryck på PWA-ikonen
    ger "Vad ska jag laga?/Mina maskiner/Skapa recept" direkt
    (samma tre som startsidans snabbval).

155. ⌨️ PILTANGENTER I SÖKET (autoförslag 897, användarens
    beställning): ↑/↓ vandrar i träfflistan, Enter öppnar – utan
    att röra musen.

156. 🎤 RÖSTSÖK (autoförslag 898, användarens beställning):
    🎤-knapp i sökfältet (Web Speech, sv-SE – samma motor som
    kocklägets röststyrning); visas endast där API:t stöds.

157. 📊 SÖKSTATISTIK (autoförslag 899, användarens beställning):
    anonyma räknare (Abacus, samma som betygen) på sökfraser UTAN
    träff → admin ser "vad letar folk efter som saknas" =
    receptidéer ur verkligheten. Endast frasen räknas, aldrig
    något om besökaren; visas på status.html för admin.

158. 💚 STÖDRAD PÅ RECEPTSIDORNA (användarens beställning
    2026-11-08, ur stödanalysen): diskret rad under receptet:
    "Hjälpte receptet dig? [Swisha 20 kr] [50 kr] [☕ Ko-fi]" –
    Swish-knapparna öppnar C-format-QR/länk med FÖRIFYLLT belopp
    (befintliga stod-modulens motor), aldrig modal/blockerande.
    Byggs ihop med 150 (stöd synligare) och respekterar 140-
    regeln: aldrig mitt i kockläget.

159. 🌶️ STYRKEPROFIL (autoförslag 906, användarens beställning):
    mild/medel/het-badge per recept, härledd ENDAST ur receptets
    egna ingrediensrader (chili/cayenne/peppar-mängder) – aldrig
    smakgissningar. Visas på kort + receptsida.

160. ⚖️ ×3/×4 I SATSVÄLJAREN (autoförslag 923, användarens
    beställning): storbakslägen i #mk-satsval – kräver att
    maxkapacitetsvarningen (115, maskinjsonens kapacitetsfält)
    byggs först eller samtidigt så ingen dubblar sönder maskinen.

161. 💤 KÖKSSKÄRMENS NATTVILA (autoförslag 915, användarens
    beställning): koksskarm.html släcker/dimmar skärmen kl 00–05
    (klockan kvar svagt synlig), väcks direkt vid touch – skonar
    surfplattans panel. Tiderna justerbara i en liten kugghjuls-
    inställning, sparas lokalt.

162. 🔔 PIN-PÅMINNELSEBANNER — ✔️ KLAR (2026-11-14 i punkt 176:
    popup efter upplåsning när ≤3 dagar återstår, Byt nu/Senare,
    max en gång per session). URSPRUNGSBESKRIVNING: adminpanelen + första upplåsningen visar en
    vänlig banner när ≤3 dagar återstår till 20-dagarsgränsen
    ("byt nu och slipp tvånget mitt i baket").

163. 📦 KOMPAKTA VERKTYGSPANELER + ⋯ MER-TRAY + 🔧 PIN-STATUSFIX —
    ✔️ KLAR (2026-11-08, användarens order "A + C" + PIN-buggrapport):
    A) portion.js: portionspanelen + satsväljaren bor nu bakom EN
    smal rad ("⚖️ ×1 · 🍽️ 8 port à 110 g · 🔥 246 kcal/port ▾
    Ändra") → ingredienserna syns på första skärmen. Expanderat
    läge minns per session; raden liveuppdateras vid skalning/
    portionsändring; #mk-satsval flyttas in i expandern (lyssnare
    följer med). C) receptnav.js: 6 primära knappar (🏠 ← 👨‍🍳 → 📤 ⋯)
    – ALLT annat (Skriv ut/Skala/°C·dl/Etiketter/Redigera/Verifiera)
    flyttas AUTOMATISKT till Mer-trayen via MutationObserver, så
    framtida moduler sorteras rätt utan egna ändringar. Trayen
    fälls upp ovanför raden (⋯→✕). PIN-BUGGEN: sparningen funkade
    hela tiden (commit 0e254ed) – statusrutan läste gamla filen ur
    Pages-CDN:n. Fix: optimistisk statusvisning efter byte,
    cache-buster i getLock, feltoast i första-gången-flödet.

164. 🥫 INGREDIENSSIDAN 2.0 + 🧩 RUTORDNINGEN — ✔️ KLAR
    (2026-11-08, användarens order): A) ingredienser.html:
    ⬇️ EXPORT-knappar (JSON med allt + CSV för kalkylark, BOM för
    svensk Excel) – "inget ska kunna försvinna när vi jobbar";
    🏷️ FILTERCHIPS "📦 Alla / ✖ Saknar länk / ⚠️ Saknar pris-kcal"
    med antal (hemgjorda 🫙 räknas aldrig som länklösa);
    🔤 BOKSTAVSGRUPPER i tabellen vid namnsortering (A/B/C-rader).
    B) snabba-frallor: maskinrutorna omsorterade till logisk
    ordning – 8. Dough FÖRE steg 1, de två gräddningsrutorna
    (Clatronic 12. Bake + COSORI Bake, 🔀-alternativ) EFTER
    formningssteget – rutor i den ordning man använder dem.

165. 🛒 BULKIMPORT AV BUTIKSLÄNKAR (användarens fråga "kan robot
    skanna willys.se?", 2026-11-08): HELA butikssajten skannas
    ALDRIG (tusentals irrelevanta varor, tungt mot butikens
    villkor – samma anda som Amazon-regeln). I stället: A) klistra
    FLERA produktlänkar på en gång (en per rad) → ingrediens-
    importroboten köar och lägger alla; B) "Saknar länk"-filtret
    får en 🔍-knapp per rad som öppnar butikens söksida med
    varunamnet ifyllt → hitta+kopiera+klistra på sekunder.
    Halvautomatiskt, ärligt och butiksvänligt.

166. 🚰 "BEHÖVER INGEN LÄNK"-MARKERING — ✔️ KLAR (2026-11-08,
    användarens order "en del ingredienser saknar länk, t.ex.
    vatten – ska kunna markera det i ingrediensen"): ny kryssruta
    i ✏️-dialogen → lank_onodig i json/ingredienser.json. Effekt:
    räknas INTE i "Saknar länk"-filtret, grå lugn 🚰-badge i
    stället för röd varning, grön radbakgrund. Avbockning rensar
    flaggan (post byggs färsk vid varje sparning).

167. 🏛️ NÄRING FRÅN LIVSMEDELSVERKET — ✔️ KLAR (2026-11-08, "bygg
    167"): INGEN robot behövdes – SLV:s API har ÖPPEN CORS mot
    tokke2.github.io → hämtas direkt i webbläsaren! ✏️-dialogen
    har knappen "🏛️ Hämta näring från Livsmedelsverket": sök bland
    2 606 livsmedel (listan cachas per session), välj träff →
    kcal/protein/kolhydrat("tillgängliga")/fett("totalt")/fiber
    fylls i (per 100 g ätbar del), ADMIN granskar och sparar =
    bekräftelsen. Endast fält som FINNS i svaret fylls (aldrig
    0-skrivning av saknade). Källan loggas per vara ("näring:
    Livsmedelsverket \"Banan\" (CC BY 4.0)") + synlig attribution
    under tabellen. Verifierat live: Banan #553 = 95 kcal/1,1 p/
    21,3 k/0,1 f/1,4 fiber. URSPRUNGSPLAN (robotvarianten):
    färskvaror (banan m.fl.) saknar näringsdata hos butikerna
    (lagkravet gäller endast förpackat – verifierat mot Willys
    API: nutritionsFactList=None). Lösning: Livsmedelsverkets
    Livsmedelsdatabas – öppet myndighets-API (dataportal.
    livsmedelsverket.se, CC BY 4.0, 2300+ livsmedel, per 100 g
    ätbar del). Flöde: för varor med kcal=0 utan noll_ok föreslår
    roboten/sidan SLV-träffar på namnet → ADMIN BEKRÄFTAR
    matchningen i UI:t (aldrig automatisk gissning: "Banan Klass 1"
    ↔ SLV "Banan rå") → näring skrivs in med kalla
    "Livsmedelsverket (CC BY 4.0)" + synlig attribution.
    OBS SLV-noten: vissa D-vitaminfält kan saknas – saknade
    värden får ALDRIG skrivas som 0.

168. 📱 DELA-KNAPP PÅ INGREDIENSSIDAN (autoförslag 935, användarens ✔️
   KLART 2026-07-05: assets/dela.js: diskret 📤-knapp nere till höger på ingredienser.html, samma delningsark/kopiering som recepten.
    beställning): delningsknapp ("kolla vår öppna ingrediensdatabas
    – priser & näring med källor") via Web Share API på mobil,
    kopiera-länk-reserv på dator. Samma mönster som receptens
    📤 Dela. Lyfter sajtens öppna data = förtroende + spridning.

169. 🏷️ TYDLIGARE KATEGORIRAD — ✔️ KLAR (2026-11-08, användarens
    order "tydligare" om kategoripillren i receptsamlingen):
    varje chip har nu SIN kategorifärg (samma palett som hero.js
    kortbilder: bröd=brun, glass=blå, sylt=vinröd...), större
    tryckytor (9px padding, 0.92rem), emoji förstorad, antalet i
    vit rund badge i stället för "(3)", aktiv chip = HELFYLLD i
    sin färg med skugga, "🏷️ Kategori:"-etikett framför raden
    (symmetri med 🔧 Maskin:). Hover-lyft. Ingen logikändring –
    setKat/filtrering orörda.

170. 📸 AI-BILDER TILL ALLA + 🏷️ TITELROBOT + 🗂️ KATEGORIVAKT —
    ✔️ KLAR (2026-11-08, användarens trippelorder):
    A) AI-BILDER: 10 nya genererade (äppelkaka, pajdeg, äppelbröd,
    lökbröd, majsbröd, ostbröd, pitabröd, rostbröd, wheybröd,
    havresmuldeg) → 16 av 35 recept täckta. ⚠️ Plattformsgräns:
    max 10 bilder/tur – 19 ÅTERSTÅR, användaren säger "fortsätt"
    (2 turer till). BONUSFYND: ananaskakans RIKTIGA foto hette
    ananaskaka.jpg ≠ filnamnet och visades aldrig – kopierad till
    rätt namn (riktigt foto > AI > SVG-kedjan funkar nu).
    B) steg14 TITELSTANDARD (robot, varje körning): namn får
    " – Maskintyp" ENDAST när receptets alla maskiner har samma
    typ OCH varken typord eller modellnamn redan finns i namnet;
    tvetydiga varumärkesnycklar kastas ("ninja" = 3 olika typer);
    exakt strängbyte i hela filen. 12 recept titlade (t.ex.
    "Hundglass – Ananas & Yoghurt – Glassmaskin", "Klassisk
    hamburgdressing – Blender").
    C) steg13 KATEGORIVAKTEN (robot, varje körning): kategori-METAN
    styr – fil i fel mapp flyttas till metans mapp (PLATS-raden
    uppdateras, gamla raderas enligt ren mapp-policyn). One-off:
    squash-chips efterratt→snacks, hamburgdressing sylt→ovrigt.
    Länkdoktorn (117) blir steg 15.
    UPPDATERING (batch 2): +10 AI-bilder (pizzadeg u. protein,
    biscoff-smuldeg, squashchips, mjukglass, hundglass,
    tomatketchup, raggmunk, slush, proteinshake, makaronichips)
    → 26 av 35 täckta. SLUTBATCH 3 (2026-11-08): +9 (tomat-chips,
    stekta gröna tomater, dressing, svartvinbärssylt, våfflor,
    tomatsås, fläskytterfilé, ris, kycklinggryta) → 🏁 100 %
    BILDTÄCKNING: alla 35 recept har foto eller märkt AI-bild.
    Punkt 170 därmed HELT KLAR ✔️.

171. 🥣 KATEGORIN "SÅS & DRESSING" — ✔️ KLAR (2026-11-08,
    användarens order "egen kategori, sås/dressing"): nytt id
    "sas" (🥣, färg #b03a2e) registrerat i ALLA sex kategorilistor:
    recept.html (KATEGORIER + chips-färg + ordgissning),
    hero.js (kortfärger + ordlista), redigera.js (✏️-väljaren),
    nytt-recept.html (väljare + gissning), 404.html (emoji),
    sjalvlakning.py (steg8-ordlistan "dressing/ketchup/majonnäs/
    aioli" + steg13-GILTIGA). Flyttade via metan+kategorivakten:
    klassisk-hamburgdressing + grön tomatketchup → recept/sas/.

172. 🍏 iOS-SÄKER HÅLLGEST + 📏 ÖVERBREDDSVAKT + 🍞/🥯 LIMPA-VÄXEL —
    ✔️ KLAR (2026-11-08, användarens mobilfeedback):
    A) Maskinradens chips är nu BUTTONS (inte <a>) – iOS långtrycks-
    förhandsvisning på länkar kunde sluka 3-sekundersgesten; klick
    navigerar via data-href som förr, håll 3 sek = verifiera.
    B) "Ej bredare än skärm": html/body får overflow-x:clip (stoppar
    sidledsscroll UTAN att bryta sticky-nav, till skillnad från
    hidden) + jästkonverteringen "(≈ 3 g torrjäst)" bryter till egen
    rad i måttkolumnen i stället för att spränga tabellen. Centralt
    i site.js → gäller alla sidor.
    C) "Om det är en limpa ska det ej kallas fralla": portions-
    panelen på brödrecept har växeln "Bakas som: [🍞 Limpa (skivor)]
    [🥯 Styck (frallor)]" – limpa-läget räknar per skiva, styck-läget
    per fralla; valet sparas per recept (merge-spara så inga nycklar
    tappas); panelen byggs om direkt vid byte. Standardval som förr
    (frall-ord i namnet → styck).

173. 🔪 SKIVMASKINEN ERBJUDS I LIMPA-LÄGET — ✔️ KLAR (2026-11-08,
    användarens order "ifall man bakar limpa ska den skivas med
    skivmaskin vid val – erbjud i alla brödrecept + räknare för
    antal skivor → kcal per skiva"): limpa-läget i portionspanelen
    (finns på ALLA brödrecept sedan 172, även AF-gräddade som kan
    bli frallor) visar nu raden "🔪 Skivas jämnast med kökets
    skärmaskin: VEVOR SUS420 →" (typ Skärmaskin slås upp LIVE ur
    maskinparken – ingen hårdkodning; saknas typen visas inget).
    Skivräknaren (± antal → vikt & kcal/skiva) fanns sedan punkt
    135 och är limpa-lägets kärna. Styck-läget (🥯 frallor) visar
    ingen skärmaskinsrad. BUGGFIX i samma runda: arBrod-regexen
    matchade "fralla" men INTE "frallor" → frallrecept utan ordet
    bröd missade hela växeln; nu frall/bull/boll (köttbullar
    undantagna) – AF-bröd som görs till frallor täcks överallt.

174. 🐛 MER-TRAY-REGRESSIONEN — ✔️ KLAR (2026-11-14, FÅNGAD AV
    AUTOFELRAPPORTEN från en iPhone-besökare – systemet fungerar!):
    punkt 163 flyttade Skriv ut m.fl. in i Mer-trayen, men
    redigera.js/enheter.js/skala.js gjorde insertBefore(bar,
    rnPrint-referens) → NotFoundError (referensen är inte längre
    direkt barn till raden) → ✏️/°C·dl/⚖️-knapparna försvann på
    receptsidor. Fix: appendChild i alla fyra modulerna (även
    etikett.js för konsekvens) – MutationObservern sorterar ändå
    automatiskt in allt i trayen. LÄRDOM inskriven: moduler får
    ALDRIG positionera mot syskonknappar i mk-rnav – appendChild
    gäller, trayen äger ordningen.

175. 🎤 RÖSTINSTRUKTION VID VERIFIERING — ✔️ KLAR (2026-11-14,
    användarens order "efter att man verifierat en maskin ska man
    kunna lägga till instruktioner via röst"): verifieringsdialogen
    har nytt fält "📝 Egen instruktion (valfri)" med 🎤-knapp
    (Web Speech, sv-SE, kontinuerlig tills ⏹/stängning – samma
    motor som kockläget; knappen visas bara där API:t stöds,
    texten kan alltid skrivas/redigeras för hand). Vid sparning
    skrivs noteringen PERMANENT in vid maskinens ⚙️-ruta:
    AF-maskiner: "⏱️ Namn: 12 min · 🔄 vänd · 📝 noteringen",
    övriga maskiner: "📝 Namn: noteringen" (verifierad datum).
    HTML-escapas, max 300 tecken, gammal rad för samma maskin
    ersätts som förr (data-mid). Mikrofonen stängs ALLTID vid
    avbryt/spara (kocklägesregeln).

176. ➕/✔ INSTRUKTIONSFRÅGAN + 🔣 PIN-SPECIALTECKEN + 🔔 POPUP —
    ✔️ KLAR (2026-11-14, användarens order):
    A) Verifieringsflödet är nu TVÅSTEGS: efter "✅ Testad &
    lyckad!" frågar appen "Vill du lägga till ytterligare
    instruktioner?" med EXAKT två val: [➕ Lägg till] [✔ Klar].
    Lägg till → textarea + 🎤-diktering (sv-SE) → 💾 sparar
    instruktionen till maskinens ⚙️-ruta (ersätter via data-mid,
    tid/vändning från steg 1 bevaras i raden) → frågan igen
    (kan utöka/rätta tills ✔ Klar). 175-fältet flyttades hit.
    ENDAST ADMIN: hela flödet ligger bakom PIN-låset som förr.
    B) PIN får nu innehålla SPECIALTECKEN: 4–20 valfria tecken
    (pinOk längdregel i stället för sifferregex; numerisk-
    tangentbordstvånget borttaget; adminpanelens validering
    uppdaterad). C) 20-dagarsbytet har nu POPUP-påminnelse
    (= roadmap 162 ✔): ≤3 dagar kvar → "Byt nu/Senare" efter
    upplåsning, en gång per session; tvånget vid >20 kvarstår.
    D) LAGRINGEN: PIN:en ligger som SALTAD SHA-256-HASH i
    json/las.json på GitHub (aldrig klartext – repot är publikt);
    via DENNA CHATT kan agenten alltid verifiera status eller
    NOLLSTÄLLA/sätta ny PIN på beställning (push-access) – glömd
    PIN är aldrig ett lås-ute.

177. 🔔 POPUP ENDAST VID ADMIN-INLOGGNING — ✔️ KLAR (2026-11-15,
    användarens förtydligande av 162/176): 20-dagars-påminnelse-
    popupen visas ENDAST när upplåsningen sker på adminpanelen
    (losenord.html) – aldrig mitt i verifiering/redigering ute i
    köket (stör bakflödet). Tvingade bytet vid >20 dagar gäller
    fortsatt ÖVERALLT (säkerhetsregeln orörd); panelens statusruta
    visar dagarna som förr.

178. 🍞 "SNABB LIMPA" – OMDÖPT & OMSORTERAD — ✔️ KLAR (2026-11-15,
    användarens order "detta är ett bröd, robot ska sortera och ej
    kalla det frallor om det är en limpa"): snabba-frallor-recepten
    omdefinierat: namn "Snabba frallor – Bakmaskin" → "Snabb limpa
    – Bakmaskin" (alla förekomster: title/h1/og/schema/metas),
    emoji 🥖→🍞, beskrivning i limp-språk, portioner-metan "8
    frallor"→"1 limpa" (skivläget blir default – inga frall-ord
    kvar), gamla description-metan raderad (steg12 genererar ny ur
    nya namnet), kategori deg→brod via metan → KATEGORIVAKTEN
    (steg13) flyttade filen till recept/brod/. FILNAMNET behålls
    (länkar/QR/AI-bild består). PRINCIP INSKRIVEN: robotar kan
    ALDRIG själva avgöra limpa vs frallor – ägarens order styr via
    namn/metas, robotarna verkställer (sortering/titel/description).

179. 🍞/🥯 DUBBELVERIFIERING + ⏳ AF-TIDER + 🌟 OVERIF-LISTA +
    🎤 DIKTERA RECEPT — ✔️ KLAR (2026-11-15, användarens storder):
    A) ALLA brödrecept (brödord i namn/taggar/titel, köttbullar
    undantagna) visar i gräddningsrutorna: "Går att baka som limpa
    ELLER frallor – degen verifieras en gång, gräddningen per
    variant" + statusrad 🍞 Limpa ✅/⏳ · 🥯 Frallor ✅/⏳ + separata
    verifieringsknappar per variant. Metanycklar: id#limpa /
    id#fralla (legacy id räknas som limpa); mk-aftid-rader per
    variant med 🍞/🥯-prefix; degrutor oförändrade (en ✅).
    Toppchipsens ✅ tänds av valfri nyckel. B) AF-REGELN: brödrecepts
    AF-gräddningsrutor med NOLL verifierade varianter döljer
    programmets förinställda tid/temp runtime ("⏳ tid & temp sätts
    vid admin-verifiering") – ägarens original återställs av
    redigera.js vid sparning (data-mk-orig) och röjs aldrig i filen.
    C) Adminpanelen listar alla OVERIFIERADE recept (läser metas
    live): "Helt overifierade" + "Delvis (✅ finns, 🌟 saknas)" med
    länkar. D) nytt-recept.html: 🎤 Diktera receptet-knapp (sv-SE)
    rakt in i inklistringsfältet. .mk-brodstatus i städlistan.

180. 👕 MERCH-SIDA (användarens fråga 2026-11-15): utreds/byggs på
    order – rekommenderad väg UTAN lager/backend: Ko-fi Shop
    (finns redan konto tokke2) eller Spreadshirt/Printful-spegel
    med loggan; sidan merch.html länkar enbart ut (inga påhittade
    priser – hämtas när butiken skapats). Vänta tills trafiken
    bär? Ägarens beslut.

181. 🧭 HOPP-PILLS PÅ RECEPTSIDOR (designrundans B, användarens
    "enklare navigering – funkar det?"): [🧾 Ingredienser]
    [🥣 Gör så här] [💰 Kalkyl] [💬 Kommentarer] under rubriken,
    mjukscroll. Nästa naturliga navigeringsvinst.

182. 🗣️ SIRI-GENVÄGAR & APP-STYRNING (användarens fråga): riktig
    Siri-integration kräver native app – MEN: A) manifest-
    genvägarna (154) ger långtrycksval; B) dokumentationssida
    "Styr med Siri": iOS Genvägar-appen → Öppna URL (kockläge/
    recept) → "Hej Siri, starta kockläget" fungerar idag;
    C) sajtens EGEN röststyrning finns redan i kockläget och
    nytt-recept/verifieringen (179/175). Byggs som guide-sektion
    på order.

183. ✔️ KLAR – 🦠 JÄST ÖVERALLT (användarens order 2026-11-15: "alla
    recept som innehåller jäst ska alltid visa färsk jäst g /
    torrjäst g i ingredienser + kockläge + överallt där jäst
    står"): sedan tidigare täcks ingredienstabellen (radtips
    .mk-jastalt + 🦠-omvandlaren) och kockläget (__MK_JAST_ALT).
    NYTT: stegTips() i jast.js – även "Gör så här"-stegen med
    gramsatt jäst får tillägget "(≈ X torrjäst/färsk jäst)".
    Samma heltalsregel (torr = 1/3 av färsk), samma flingskydd,
    städas ur sparade filer av buildCleanHtml.

184. ✔️ KLAR – 🧁 BAKPULVERERSÄTTAREN (användarens order: "visa så
    man kan ersätta med bikarbonat och om citronsyra behövs om det
    inte ingår yoghurt"): NY MODUL assets/bakpulver.js (laddas av
    site.js på receptsidor). Webbverifierad regel (Santa Maria,
    Kockens, Lindas bakskola): 1 tsk bakpulver = ½ tsk bikarbonat.
    A) Radtips på bakpulverraden "(≈ ½ tsk bikarbonat)".
    B) Panel "🧁 Slut på bakpulver?" under ingredienskortet: total
    ersättning + SYRAKOLLEN – finns sur ingrediens i tabellen
    (yoghurt/fil/kefir/gräddfil/crème fraiche/citron/lime/vinäger/
    ättika/lingon m.fl.) → "✅ ingen citronsyra behövs (syran finns
    i X)"; annars "⚠️ tillsätt ½ tsk citronsaft/vinäger – eller
    lika mycket citronsyra – per tsk bakpulver" (Samarin-regeln
    50/50). C) Stegtips i "Gör så här". D) Kockläget via
    __MK_BAKP_ALT (recept.js). Mängder läses i tsk/msk/krm –
    oläsbar mängd → inget visas (inga gissningar). #mk-bakp +
    .mk-bakpalt i buildCleanHtml-städlistan.

185. ✔️ KLAR – 🫕 UNDERKATEGORIN DIPP (användarens order: "underkategori
    till Sås – dipp för chips, grönsaker m.m."): första under-
    kategorin i systemet. Lagras som EGEN meta
    <meta name="recept:underkategori" content="dipp"> – kategorin
    är fortfarande sas och FILEN LIGGER KVAR i recept/sas/
    (kategorivakten steg13 opåverkad). A) recept.html: chip
    "↳ 🫕 Dipp" direkt efter Sås-chippen (syns när minst 1 dipp
    finns), filtret förstår sas:dipp, metan vinner – annars
    namngissning på "dipp". B) redigera.js 🗂️-väljaren: valet
    "Sås → Dipp" (värde sas:dipp) sätter båda metas; mappen
    splittas ALLTID på ':' vid sparning/flytt. C) nytt-recept.html:
    samma val i kategoridropdownen + valdKatMapp()/valdUnder() –
    mapp/PLATS/spara-sökväg använder aldrig ':'-värdet;
    gissningsordet dipp → sas:dipp.

186. ✔️ KLAR – 🎤 DIKTERINGEN v2 (användarens order: "funka och kunna
    koppla ingredienser"): parseText är RADBASERAD – gamla
    dikteringen klistrade allt på EN rad så inget parsades. Nu:
    A) varje taluttag = egen rad → ingrediensrader hittas av
    ING_RE, hamnar i tabellen och kopplas automatiskt till
    ingrediensdatabasen (pris/kcal/butikslänkar) som vanligt.
    B) Röstrubriker: säg "ingredienser" / "gör så här" ensamt →
    egen rubrikrad; "ny rad" → radbrytning. C) Enhetsnormalisering:
    "2 deciliter"→"2 dl", "3 matskedar"→"3 msk", "en halv"→"0,5"
    osv. Knappens title förklarar kommandona.

187. ✔️ KLAR – 🍞 BRÖDTITELREGELN (användarens order: "skriv alltid
    limpa/fralla i titeln vid bröd"): A) Alla 8 bakmaskinbröd som
    gräddas i maskinen fick "(limpa)" i titel/h1/og/recept:namn/
    schema (endast titelytor – aldrig brödtexten). Majsfrallor,
    Snabb limpa och Pitabröd var redan rätt (pita = eget formord).
    B) ROBOTVAKT steg14b i sjalvlakning.py: brödrecept utan formord
    (limp/frall/bull/boll/pita/baguett/knäck/skorp/scon/tortilla)
    i namnet kompletteras ENDAST när ägarens recept:portioner-meta
    entydigt säger "limpa"/"frallor" – annars loggas varning
    (roboten kan ALDRIG själv avgöra limpa vs frallor). C) Regel
    för agenten: alla NYA brödrecept namnges alltid med limpa/
    frallor (eller annat formord) i titeln.

188. 🧂 SALTVAKTEN (förslag 946, beställd till listan 2026-11-15):
    röd flagga direkt på saltraden i ingredienstabellen när
    receptet passerar FSA-ampelns höga gräns (1,5 g salt/100 g) –
    ampel.js äger gränserna, radvarningen är ny. Byggs på order.

189. 🫕 DIPPBIBLIOTEKET (förslag 947, beställd till listan
    2026-11-15): 5 startrecept till underkategorin Dipp (tzatziki,
    vitlöksdipp, ranch, sweet chili-kesodipp, varm ostdipp) med
    exakta maskinprogram (blender/riskokare). Recepten skrivs som
    OVERIFIERADE tills admin bakat/blandat. Byggs på order.

190. ✔️ KLAR (2026-11-15) – 🏷️ UNDERKATEGORI-MOTORN: central definition window.__MK_UNDERKAT i site.js driver ALLA tre UI:n (recept.html-rullgardinen, redigera 🗂️, nytt-recept). Definierade nu (punkttextens exempel): sas→Dipp, glass→Sorbet, brod→Söta bröd. NY underkategori = EN rad i site.js på ägarorder. — URSPRUNGSTEXT: (förslag 952, beställd
    till listan 2026-11-15): dipp-motorn (recept:underkategori +
    ↳-chip + 🗂️-val, punkt 185) återanvänds för fler: t.ex.
    Glass → Sorbet, Bröd → Söta bröd. Varje ny underkategori
    kräver ägarens order (aldrig robotgissning). Byggs på order.

191. ✔️ KLAR (2026-11-15) – 🖨️ UTSKRIFT "INKÖPSLISTA" (assets/inkopslista.js, 🛒-knapp i verktygsraden) (förslag 955, beställd till listan
    2026-11-15): utskriftsläge med ENDAST ingredienstabellen +
    kryssrutor i A5 – att ta med till butiken. Egen knapp bredvid
    befintliga utskriften, print.css-regler återanvänds. Byggs på
    order.

192. 🎄 SÄSONGSFLAGGOR (förslag 956, listad 2026-11-15): meta
    recept:sasong → badge (🎄☀️🎃) på kort/receptsida + "säsongens
    hylla" överst på startsidan under rätt månader. Byggs på order.

193. 🔗 RECEPTKEDJOR (förslag 958): "samma deg blir pizzabotten" –
    meta som länkar basrecept ↔ variationer, kedjesymbol på båda
    sidorna. Ägaren anger kopplingen, aldrig gissning. Byggs på order.

194. 🌡️ INNERTEMP-TABELLEN (förslag 964): central json (bröd 96°,
    kyckling 72°, fläskytterfilé 68°...) – ALLA värden webbverifieras
    mot Livsmedelsverket före inläggning; 🌡️-chip på receptsidor där
    termometer nämns. Byggs på order.

195. 🧲 LIKNANDE RECEPT (förslag 966): 3 kort längst ner på varje
    receptsida – samma kategori + minst en gemensam maskin, aldrig
    gissning, läses ur recept-index. Byggs på order.

196. ✔️ KLAR (2026-11-15, FANNS REDAN via roadmap 12-röststyrningen: "nästa"/"tillbaka"/"timer"/"läs upp"/"tyst"/"stäng" – verifierad i koden, ingen ny kod behövdes) – 🗣️ HANDSFREE-BLÄDDRING I KOCKLÄGET (förslag 971): säg "nästa"/
    "tillbaka"/"läs upp" (sv-SE, samma SpeechRecognition-mönster som
    175/179) – degiga fingrar behöver aldrig röra skärmen. Byggs på order.

197. ✔️ KLAR (2026-11-15, kockläges-chips klickbara → genomstruket, sessionStorage mk-avbock:<fil> per recept-session, följer med genom alla steg – jsdom-testat inkl. persistens) – ✅ INGREDIENS-AVBOCKNING (förslag 976): tap på ingredienschip i
    kockläget = genomstruken, följer med genom ALLA steg (per
    recept-session). Byggs på order.

198. 🧽 KOCKLÄGETS SLUTVY (förslag 978): "Klart! Du använde bunke,
    visp, form – dags att diska" – redskapen plockas ur stegtexterna
    (ordlista, inga gissningar utanför den). Byggs på order.

199. 📸 VERIFIERINGSKAMERAN (förslag 981): ta foto direkt i
    verifieringsflödet (input capture) → sparas som receptets
    riktiga bild via spara.js, ersätter AI-bilden i hero-kedjan.
    Byggs på order.

200. ✔️ KLAR (2026-11-15, första sidan: jamforelse-bakmaskin-vs-ugn.html – 550 W vs 2000–3000 W, källor Kraftval/OBH Nordica, svar i första 50 orden, FAQ; fler sidor på order) – ⚔️ JÄMFÖRELSESIDOR (förslag 1004): "Bakmaskin vs ugn för limpa"
    m.fl. i listicle-format (43,8 % av ChatGPT-citeringar enligt
    Ahrefs-forskningen i business/) – alla påståenden webbverifieras.
    Byggs på order.

201. 📆 SYNLIGT UPPDATERAD-DATUM (förslag 1005): "uppdaterad ÅÅÅÅ-MM-DD"
    på receptsidor + lastmod i sitemap.xml (robotsteget som bygger
    sitemapen utökas) – färskhetssignal för Google/AI. Byggs på order.

202. ✔️ KLAR (2026-11-15, robotsteg 17: exakt titelmatch ≥10 tecken, endast textnoder i <li>, aldrig i befintliga länkar, max 1/receptpar, sandlådetestad) – 🔗 INTERNLÄNK-ROBOTEN (förslag 1006): robotsteg som länkar
    stegtexter som nämner ett annat recepts EXAKTA titel – exakt
    strängmatch, aldrig fuzzy (gissningsförbudet). Byggs på order.

203. 🌍 HREFLANG-TAGGAR (förslag 1008): sv/en/de-alternativ i head på
    alla sidor språkroboten redan översätter (json/sprak/) – robotsteg
    skriver taggarna. Byggs på order.

204. 🖼️ AUTO-DELNINGSBILDER (förslag 1012): robotsteg bygger og-bild
    per recept (receptfotot + titel-overlay, PIL i Actions) →
    images/og/ + og:image-tagg. Byggs på order.

205. ✔️ KLAR (2026-11-15, 🔠 A/A+/A++-knapp sist i verktygsraden på ALLA sidor, rem-skalning 100/112/125 %, sparas i mk-textskala, appliceras tidigt mot hopp) – 🔠 TEXTSTORLEKSVÄXEL (förslag 1014): A/A+/A++ i verktygsraden,
    sparas i localStorage, påverkar brödtext + ingredienstabell
    (site.js-css-variabel). Byggs på order.

206. 🔄 DRA-FÖR-ATT-UPPDATERA (förslag 1016): pull-to-refresh i
    PWA-läget (standalone) – touchstart/move vid scrollTop 0,
    aldrig i kockläget (140-regeln: stör inte kocken). Byggs på order.

207. 🖼️ DÖD-BILD-ROBOTEN (förslag 1021): robotsteg som listar img-src
    som pekar på filer som inte finns i repot → rapportrad per träff.
    Byggs på order.

208. 🔤 STAVNINGSROBOTEN MED AUTO-RÄTTNING (förslag 1022, ÄNDRAD av
    ägaren 2026-11-15: "rätta ord auto även andra språk"): robotsteg
    som rättar stavfel AUTOMATISKT – MEN endast ord på en fast,
    ägargodkänd felstavningslista (t.ex. "ingridienser"→"ingredienser",
    "youghurt"→"yoghurt"); allt utanför listan RAPPORTERAS bara
    (gissningsförbudet gäller även språk). Gäller svenska sidorna OCH
    språkrobotens en/de-texter i json/sprak/. Listan byggs ut i SPEC
    allteftersom ägaren godkänner nya ord. Byggs på order.

209. ✔️ KLAR (2026-11-15, robotsteg 18: ingrediensernas lank + maskinernas lankar, HEAD→GET-fallback, endast 404/410 = DÖD (botskydd 403/405/429/503 larmar ALDRIG), max 80/körning, endast rapport – sandlådetestad mot riktiga URL:er) – 🔗 AFFILIATE-RÖTVAKTEN (förslag 1023): robotsteg som kollar
    produkt-/affiliatelänkar (HEAD-anrop): 404/301-kedjor/utgångna →
    rapport, aldrig autoborttagning. Byggs på order.

210. 📋 ROBOT-DASHBOARD I ADMINPANELEN (förslag 1024, ÄNDRAD av
    ägaren: ska ligga på ADMINPANELEN, inte statussidan): losenord.html
    får sektion som visar senaste robotkörningens alla åtgärdsrader
    (läser robotrapporten ur repot) – bakom PIN-grinden. Byggs på order.

211. 🏋️ BILDVIKTSVAKTEN (förslag 1027): robotsteg som rapporterar
    bilder över 170 kB-taket med komprimeringsorder (PIL-kedjan
    quality 82→52 finns dokumenterad). Byggs på order.

212. 💬 VECKANS KOMMENTAR (förslag 1031): admin väljer en kommentar i
    adminpanelen → lyfts i egen ruta på startsidan. Byggs på order.

213. ✔️ KLAR (2026-11-15, onskelista.html: Web3Forms-önskningar → admin godkänner i panelens nya 🙏-sektion → json/onskelista.json → publik röstning via Abacus onske-<id>, 1 röst/webbläsare; länkad från startsidans verktygsruta) – 🙏 RECEPTÖNSKELISTAN (förslag 1032): besökare önskar recept
    (Web3Forms) → publik önskelista med röstning (abacus-räknarna),
    admin godkänner innan publicering. Byggs på order.

214. ✔️ KLAR (2026-11-15, assets/tipsa.js: 💌-knapp i verktygsraden → mailto med namn+maskinrad+länk, noll tracking) – 💌 TIPSA EN VÄN (förslag 1033): mailto-knapp med färdigt
    receptkort i brödtexten (namn, maskin, tid, länk) – ingen
    tracking, inga tredjepartstjänster. Byggs på order.

215. 🗃️ RECEPTKORT A6 (förslag 1039): utskriftsläge som kondenserar
    hela receptet till ett A6-kort (print.css-variant + egen knapp).
    Byggs på order.

216. 📕 PÄRMLÄGET (förslag 1040): bocka valfria recept → en samlad
    utskriftsvänlig "kokbok"-sida med innehållsförteckning. Byggs på order.

217. 📱 QR PÅ UTSKRIFTER (förslag 1041): varje utskrift får QR
    (api.qrserver, redan använd) tillbaka till receptet/kockläget.
    Byggs på order.

218. ❄️ FRYSETIKETTEN (förslag 1042): etikettmotorn (etikett.js) får
    frysvariant: namn + infrysningsdatum + QR. Byggs på order.

219. ✔️ KLAR (2026-11-15, 🎁-kryss i etikettdialogen → innehållsförteckning ur städade ingrediensnamn på etiketten, alla storlekar/skrivare) – 🎁 GÅVOETIKETTEN (förslag 1043): etikettvariant för bortskänkta
    burkar: "hemgjord sylt" + ingredienslista + bäst före. Byggs på order.

220. 👓 LÄTTLÄST-VÄXELN (förslag 1047): dyslexivänligare systemtypsnitt
    + ökat radavstånd/ordmellanrum som växel (ingen CDN – systemfonter).
    Byggs på order.

221. 📳 HAPTIKPROFILER (förslag 1049): olika vibrationsmönster för
    timer-klar / fel / verifierat-sparat (navigator.vibrate-mönster,
    iOS-begränsningar dokumenteras ärligt). Byggs på order.

222. 💪 KR PER GRAM PROTEIN (förslag 1054): ny sortering i recept.html
    (kalkylens pris ÷ proteingram) – gymnischen hittar sajten. Byggs
    på order.

223. 👍 TUMME UPP/NER PER RECEPT (förslag 1055): anonym 👍/👎 (abacus-
    räknare per recept) → adminpanelen visar sämst rankade = förbättra
    först. Byggs på order.

224. ✔️ KLAR – 🛡️ SIDLEDSLÅSET (användarens felrapport 2026-11-15:
    "går ändå att skjuta appen åt sidan på mobil, ska ej va
    möjligt"): BOVEN var receptnav.js som satte
    overflow-x:hidden!important på html/body och därmed körde ÖVER
    site.js-clippet – på iOS går hidden fortfarande att panorera/
    gummibanda, endast CLIP förbjuder scroll (172-lärdomen).
    A) receptnav.js: hidden → clip!important + overscroll-behavior-x:
    none. B) site.js: globala låset förstärkt (clip!important +
    max-width:100% + overscroll-behavior-x:none på ALLA sidor).
    C) 📏 SIDLEDSVAKTEN i site.js: 1,5 s efter load mäts om sidan är
    bredare än skärmen → de yttersta bovarna (max 3, med bredd)
    loggas via console.warn → Svarta lådan → 🤖-rapporten. Endast
    mätning – ändrar aldrig layout. Inre ytor (navrad, karusellen,
    breda tabeller i .card) scrollar vidare som vanligt – låset
    sitter på body-nivån. jsdom-testat med stubbad layout. sw v219.

225. ✔️ KLAR – 🚫 BAKMASKINEN = ENDAST DEG (ägarens order 2026-11-15,
    bekräftad i frågerundan: tolkning B + airfryer-ersättning +
    spärr överallt): bakmaskinens gräddande program används ALDRIG
    mer i recepten – endast 8. Dough (Deg). All gräddning sker i
    COSORI-airfryern med ⏳-regeln (tid/temp sätts först vid admin-
    verifiering, 179-maskeringen gäller – inga påhittade tider).
    A) 10 recept konverterade: protein-ostbröd, toastbröd, whey-
    bröd, rostbröd, grekiskt lantbröd, rivet äpple, lökbröd (alla
    Sandwich→Dough + formning/jäsning + AF-gräddning), majsbröd
    (Cake-smet → helt utan bakmaskin, AF-gräddning, omtitlad till
    COSORI), majsfrallor + ostfyllda frallor (bakmaskinsgräddnings-
    alternativen borttagna, stegen omnumrerade), Snabb limpa
    (12. Bake-rutan → "Gräddning (limpa)" i COSORI). Schema-steg
    städade. Energitabellernas gamla programrader uppdateras av
    energiroboten från nya metan.
    B) SPÄRREN: clatronic-bba3774.json – 10 program märkta
    anvands_ej + skäl (8. Dough och 9. Jam kvar.
    ÄGARBESLUT 2026-11-15: Jam GODKÄND – "endast bakning förutom
    deg ska spärras". Spärren ligger exakt så.). maskindatabas.html
    visar "🚫 används ej"-badge (fakta döljs aldrig), nytt-recept
    och maskinmatch filtrerar bort spärrade program ur alla förslag.
    C) ROBOTVAKT steg16: spärrat program i någon recept-meta →
    rapportrad, aldrig autoändring.
    D) UNDANTAG mägarens granskning: pajdeg + biscoff-smuldeg kör
    10. Cake ENDAST som kort knådning (6 min, avbryts före all
    gräddning) – de flaggas nu av steg16 tills ägaren beslutat
    (byt till Dough eller godkänn undantag). sw v220.

226. ✔️ KLAR – 🧹 KOCKLÄGET VISAR ENDAST INGREDIENSERNA (användarens
    felrapport 2026-11-15, pizzadeg-exemplet: omatchad ingrediens
    gav chipet "Falksalt Mineralsalt ✖ saknas 🔽 Matcha mot..." +
    HELA ingrediensrullistan som text): kocklägets lasIngredienser
    läste cellens råa textContent – en <select> har ju ALLA options
    som textinnehåll. Fix i recept.js: cellText() läser en KLON av
    cellen där UI_SKRAP städats (select/button/.mk-saknas/
    .mk-prodlank/.drop/.mk-rowbtn/.mk-bytsmak/.mk-smakval/
    .mk-kallval/.mk-gruppval/.mk-ingsub/.no-print) – skalade
    mk-skala-spann och jäst/bakpulver-tips behålls (äkta innehåll).
    Även kocklägets 🧾-ingredienspanel renderar nu renTabellHtml()
    (städad klon) istället för rå outerHTML. Matchnings-UI:t på
    själva receptsidan är orört – det ska finnas där, bara inte i
    kockläget. jsdom-integrationstestat (riktiga recept.js, stubbad
    vibrate): chip = namn+mängd, noll skräp. sw v221.

227. ✔️ KLAR – 📈 ADMINSTATISTIK + 🧩 OMATCHADE INGREDIENSER
    (användarens beställning 2026-11-15): tre nya funktioner i
    adminpanelen (losenord.html, bakom PIN-grinden).
    A) 🧩 "Recept med omatchade ingredienser": skannar alla recept
    live (recept-index → DOMParser → ingredienstabellen) och
    matchar varje rad mot ingrediensdatabasen med en SPEGEL av
    kalkyl.js norm()/matchAll() (alias=100, exakt=100, prefix=80,
    ordöverlapp 60/40/30 – ändras kalkyl.js MÅSTE spegeln ändras,
    kommenterat i båda). Rader utan träff listas som röda piller
    per recept med länk.
    B) 📈 BESÖKSRÄKNAREN (site.js): anonym sidvisningsräknare via
    Abacus (samma API/namnrymd som betygen). Ärlighetsregler:
    endast tokke2.github.io, 1 räkning per sida och session
    (sessionStorage), SIDVISNINGAR inte personer (panelen skriver
    ut det), räknas sedan 2026-11-15. Nycklar besok-total +
    besok-<slug>; sluggen exporteras som __MK_BESOK_SLUG så
    adminpanelen bygger EXAKT samma (paritet jsdom-testad).
    C) 📈 Statistiksektionen: totalsiffra + 🥇🥈🥉 mest besökta
    recept + HELA receptlistan sorterad + sidornas räknare.
    Laddas när panelen låses upp (pollning på #panel, körs en
    gång). 7 jsdom-tester gröna (syntax, prod-räkning, preview
    räknar ALDRIG, slug-export, skanner, total, topplista).
    sw v222.

228. ✔️ KLAR – 📊 BESÖKSGRAF I ADMINPANELEN (förslag 1056, byggd
    2026-11-16 på ägarens "bygg dessa"): NY nattlig logg-robot
    (.github/workflows/besokslogg.yml + besokslogg.py, cron 03:17)
    läser besok-total/kop-total ur Abacus (GET /get/ – ökar inget)
    och lägger en rad per natt i json/besok-historik.json (ROBOT-
    ÄGD, max en rad/datum, API nere → natten hoppas över helt,
    aldrig ljugande nollor, 400 dagar behålls). Adminpanelen ritar
    stapelgraf (ren SVG) av NYA sidvisningar/dag + 🟢-prick för
    dagar med köpklick – ENDAST adminpanelen, aldrig publikt.
    Grafen fylls på dag för dag (ägarens val 2026-11-16).

229. ✔️ KLAR – 🏷️ KATEGORIRULLGARDIN + 🖼️ MINIATYRVY (användarens
    order: "visa kategorier i rullgardinsmeny + anpassad meny som
    anpassar sig efter alla skärmar" + "visa recepten som
    thumbnails"): kategorichipsen ersatta av <select id=katVal>
    (samma stil som maskinväljaren – krymper naturligt på alla
    skärmar; Dipp som indragen underpunkt). NY VYVÄXEL: 🖼️
    Miniatyrer (standard – kompakta bildrutor: bild/AI-reserv +
    namn + ★-verifiering, auto-fill-grid 130px) / 🗂️ Kort (gamla
    vyn med beskrivning+näring). Valet sparas per besökare
    (mk-receptvy). setKat finns kvar som API mot rullgardinen.

230. ✔️ KLAR – 🔁 OMMATCHA INGREDIENS I RECEPTET (användarens order):
    även MATCHADE rader får diskret 🔁-knapp (klass mk-rowbtn →
    städas redan överallt) som öppnar samma matchningsdialog som
    ✖ saknas-flödet – valet sparas som alias och vinner (poäng 100).

231. ✔️ KLAR – 🩹 SVARTA LÅDANS SKÖRD 2026-11-15 (tre äkta buggar ur
    användarens exporterade logg) + KATEGORIFLYTT:
    A) energi.js hårdkodade base='../' → 404 på json/energi.json +
    json/maskindatabas.json från kategorimappar → __MK_ROT.
    B) "Se även"-chips byggde länkar utan rotprefix → 404 som
    /recept/deg/bakning/... → __MK_ROT + 'recept/'. Samma fix på
    kalkyl.js FEM ingredienser.html-länkar.
    C) Abacus-nycklar >64 tecken gav 400 PERMANENT för långa
    receptnamn (toastbrödet m.fl.): betyg.js slug kapas till 56
    (+-cnt/-sum), besöksslugen till 50 ('besok-'+50) – admin ärver
    automatiskt via __MK_BESOK_SLUG.
    D) ostfyllda-frallor-bakmaskin.html flyttad recept/deg/ →
    recept/brod/ + kategori-meta brod (ägarens order "- bröd");
    robotarna (index/sitemap/energi) läker resten. sw v223.

232. 🧩 STEGRADSFILTER I OMATCHAD-SKANNERN (putsen, beställd till
    listan 2026-11-15): i äldre recept med print-layout (äppelkakan,
    tomatsåsen, lökbrödet m.fl.) ligger "Gör så här"-stegen som
    RADER I SAMMA TABELL som ingredienserna → adminpanelens
    🧩-skanner (SPEC 227) listar stegtexter som "omatchade
    ingredienser". Fix när den byggs: återanvänd parseText-reglerna
    (serUtSomMening: slutar med skiljetecken / >7 ord / innehåller
    verb som häll/blanda/grädda; rubrikrader 🥣/⚙️/💡/📊; numrerade
    steg "1.") för att HOPPA ÖVER icke-ingrediensrader i skannern –
    och samma filter i kalkylens "Ej i databasen"-varning. Endast
    filtrering vid LÄSNING – receptfilerna rörs aldrig. Byggs på
    order.

233. ✔️ KLAR – 🔔 INDEXNOW-ROBOTEN (förslag 1010, ägarens order
    2026-11-15 efter Bing-registreringen: sajten verifierad,
    sitemap Success med 51 URL:er samma dag): varje push till main
    anmäler ÄNDRADE HTML-sidor till api.indexnow.org (når Bing
    m.fl. – ChatGPT kör Bings index).
    · Nyckelfil i sajtroten (991bf49e43471533d8b76c6b68c1581f.txt,
      innehåll = nyckeln; publik per IndexNow-standarden, inget
      hemligt). keyLocation ger scope /recept/*.
    · .github/workflows/indexnow.yml (on: push main) kör
      indexnow.py: git diff HEAD^ (core.quotepath=off – åäö-
      filnamn citeras aldrig sönder, DRY-testat med test-bröd →
      %C3%B6), endast *.html + startsidan vid sitemap/llms-ändring,
      max 100/push, sover 120 s så Pages hinner publicera, fel
      fäller ALDRIG bygget.
    · DRY=1-läge för tester. Ingen sw-bump (ingen klientkod).

234. ✔️ KLAR – 📱 MOBILRUNDAN 2026-11-16 (ägarens skärmdumps-
    rapport IMG_0861/IMG_0897, 3 fixar i ett svep, sw v226):
    a) HÅLLTOLERANSEN (maskinmatch.js): håll-inne-3-sek-
       verifieringen på maskinchipsen avbröts ALLTID på mobil –
       fingret darrar några px → touchmove dödade timern → kvar
       blev bara klicket (till maskinsidan) och PIN-dialogen kom
       aldrig. Nu avbryter touchmove först vid RIKTIG svepning
       (>12 px från startpunkten). Jsdom-testat: darr 5 px +
       håll → unlock anropas; svep 50 px → avbryts.
    b) SKALBADGEN (skala.js): ⚖️ "Satsen ×N + Återställ"-pillen
       (position:fixed, top/right 12px) kunde sticka utanför
       mobilskärmen → max-width:calc(100vw - 24px) +
       box-sizing:border-box + flex-wrap:wrap + left:auto.
    c) STYCKORDET (maskinmatch.js + portion.js): 🍞 BRÖDTITEL-
       REGELNS syskon – en limpa får ALDRIG kallas fralla.
       Ny hjälpare styckOrd() (exporterad som __MK_STYCKORD,
       IIFE-toppnivå – används i både markeraTestad och bröd-
       statusen) läser recept:portioner-metan: frall→"frallor",
       bull→"bullar", annars (t.ex. "1 limpa") neutrala "bitar".
       Dubbelverifierings-texten "limpa ELLER frallor", ⏳-raden,
       verifieringsknappen och portion.js-växeln "🥯 Styck (…)"
       använder alla ordet. DATANYCKLARNA (id#limpa/id#fralla)
       RÖRS ALDRIG – endast visningsorden (robotar förbättrar,
       gissar aldrig: ordet kommer ur ägarens egen portionsmeta).

235. ⏳ 🗣️ RÖSTUPPLÄSNING AV HELA STEGET (förslag 1079, beställd
    2026-11-16): "läs upp" i kockläget läser inte bara stegtexten
    utan även inbakade jäst-/bakpulvertips och maskinalternativ
    som hör till steget – allt kökshjälp i ett svep.

236. ⏳ 📳 VIBRATIONSPULS VID TIMERSLUT (förslag 1080, beställd
    2026-11-16): kocklägestimern vibrerar mobilen (navigator.
    vibrate-mönster) utöver plinget – hörs inte alltid över
    airfryerfläkten. Tyst fallback där API saknas (iOS Safari
    saknar vibrate – då extra tydlig visuell blink i stället).

237.  🌙 MÖRKT LÄGE (förslag 1081, beställd 2026-11-16): ✔️
   KLART 2026-07-05: Mörkt läge live: site.js sätter html.mk-dark FÖRE första målningen (sparat val, annars systemets – följer live-byten), knapp i assets/morkt.js (receptnavet/flytande), färger i design.css. JÄRNREGEL hålls: etiketter & ALL utskrift tvingas ljusa i @media print. JS-dialogerna förblir medvetet ljusa kort.
   TILLÄGG 2026-07-05 (ägarorder): TREVALSLÄGE – knappen vandrar Mörkt (🌙) → Ljust (☀️) → System/Auto (🖥️, följer enheten live); system-valet = inget sparat värde.
    prefers-color-scheme: dark följs automatiskt + manuell
    växel i menyn (sparas lokalt). Hela paletten (krämvit/
    träbrun) får mörk tvilling – kvällsbak utan bländning.
    Etiketter/utskrift förblir ALLTID ljusa (A5/skrivare).

238.  🖐️ SVEP-NAVIGERING I KOCKLÄGET (förslag 1082, beställd ✔️
   KLART 2026-07-05: Svep vänster/höger i kocklägesoverlayen byter steg (recept.js): 60 px-tröskel vågrätt, max hälften lodrätt → krockar aldrig med scroll; återanvänder cmPrev/cmNext-knapparnas logik.
    2026-11-16): svep vänster/höger byter steg (touchstart/
    touchend-delta, generösa trösklar så scroll inte krockar) –
    snabbare än knapptryck med mjöliga fingrar. Samma 12 px-
    darrtolerans-tänk som SPEC 234a.

239.  🌡️ DEGTERMOMETER-FÄLTET (förslag 1084, beställd ✔️
   KLART 2026-07-05: maskinmatch.js verifieringsdialog: frivilligt 🌡️-fält (innertemp °C) – bakas in i programtexten (" · 🌡️ 96°C") och syns överallt där verifieringen visas.
    2026-11-16): verifieringsdialogen får frivilligt fält
    "innertemp när klar" (t.ex. 96 °C limpa) → visas som extra
    kvalitetsmärke på receptet ("🌡️ 96 °C vid admin-bak").
    Ägarens egna siffror – aldrig gissade.

240. ⏳ 📅 BAKLOGGEN (förslag 1086, beställd 2026-11-16):
    "jag bakade detta"-knapp sparar datum lokalt (localStorage,
    per recept) → "🧑‍🍳 Du har bakat detta 4 ggr, senast 12 nov"
    + samlad bakhistorik på en egen sida. Endast lokalt på
    enheten – ingen molnlagring.

241. ⏳ 🧊 FRYSMÄRKNINGEN (förslag 1087, beställd 2026-11-16):
    receptmeta "fryser bra ✅/❌ + antal månader" (ägarens bedöm-
    ning) → visas på receptsidan OCH bakas automatiskt in på
    etiketten med beräknat bäst-före-datum (bakdatum + månader).

242. ⏳ 🖨️ 62 MM-ETIKETTMALLEN FÖR BROTHER QL (förslag 1090,
    beställd 2026-11-16 efter skrivardiskussionen): etikett-
    modulen får AirPrint-vänlig 62 mm-layout – receptnamn,
    bakdatum, allergirad i RÖTT (QL-seriens tvåfärg), QR till
    receptet. Skrivs ut direkt från Safari via AirPrint –
    ingen app-brygga. (Byggs klokast när skrivaren finns
    hemma så den kan provtryckas på riktigt.)

243. ⏳ 📦 BATCHETIKETTER (förslag 1091, beställd 2026-11-16):
    dubbel/trippel sats → skriv ut X likadana etiketter med
    löpnummer (1/4, 2/4 …) i ett svep. Antalet föreslås ur
    satsfaktorn (__MK_SKALA_F).

244.  🎨 ETIKETT-TEMA PER KATEGORI (förslag 1092, beställd ✔️
   KLART 2026-07-05: etikett.js temaSvg(): diskret inline-SVG per kategori (bröd=veteax, sylt=bär, glass=snöflinga, sås/dipp=droppe, övrigt=visp) nere i hörnet, opacitet .13, print-color-adjust – etiketten förblir ljus.
    2026-11-16): etiketterna får diskret motiv ur receptets
    kategori – bröd=vete, sylt=bär, glass=snöflinga osv.
    Inline-SVG (inga externa bilder), gåvoläget behåller sitt.

245.  📊 VECKORAPPORTEN MED FELLOGGAR (förslag 1094 + ägarens ✔️
   KLART 2026-07-05: veckorapport.py + .yml: mejl via Web3Forms varje söndag 06:00 UTC – veckans besök (besok-historik.json), köpklick (abacus), receptläge + ROBOTFLAGGORNA ur sjalvlakning-LOGG.md. Ärlig gräns: klientfel (Svarta lådan) bor i besökarens webbläsare → ses i adminpanelen.
    tillägg "felloggar", beställd 2026-11-16): robot (GitHub
    Actions, söndagar) mejlar sammanfattning via Web3Forms:
    besökssiffror, nya verifieringar, trasiga länkar, omatchade
    ingredienser SAMT FELLOGGARNA – sidledsvaktens bovar,
    JS-fel ur Svarta lådan och robotarnas flaggor, så fel
    upptäcks utan att öppna devtools/adminpanelen.

246. ⏳ 🎥 15-SEKUNDERS STEGFILMER (förslag 1098, beställd
    2026-11-16): kritiska moment (degkonsistens!) får kort
    film inbäddad i steget – ägarens egna klipp, lazy-laddade,
    aldrig autoplay med ljud. Det ingen annan maskinrecept-
    sajt har.

247. ⏳ 💬 FRÅGA OM RECEPTET → FAQ (förslag 1099, beställd
    2026-11-16): besökare ställer fråga via Web3Forms direkt
    på receptsidan → ägaren godkänner/besvarar i adminpanelen
    → publiceras som FAQ-sektion på receptet (med FAQPage-
    schema = SEO-guld). Inget publiceras utan ägargodkännande.

248. ⏳ 🏅 VERIFIERINGSBADGEN SOM DELNINGSBILD (förslag 1100,
    beställd 2026-11-16): og:image genereras med "✅ Verifierad
    i [maskin]"-märke för verifierade recept – syns vid delning
    och i sökresultat. Endast ÄKTA verifieringar får badgen
    (aldrig förverifierat – verifieringsmodellen gäller).

249.  🛡️ PIN-HÄRDNINGEN (förslag 1101, beställd 2026-11-16): ✔️
   KLART 2026-07-05: PIN-låset säkrat: (1) PBKDF2-SHA256 310 000 varv + slumpad salt (offline-knäckning av publika las.json: sekunder → år), las.json migrerad utan PIN-byte; (2) uthållig felspärr 6 fel=5 min/9=30 min/12+=2 h (3-fel-regeln → startsidan kvar); (3) upplåsning gäller 30 min, inte hela fliken; (4) TÄPPT HÅL: redigera.js släppte in ✏️ HELT utan PIN sedan PIN-migreringen – delegerar nu till centrala låset. Ärlighet: UI-grind, riktiga skrivskyddet är GitHub-nyckeln.
    (a) hashen byts till PBKDF2 med 300 000 varv (WebCrypto) –
    offline-gissning mot publika las.json blir tusentals gånger
    långsammare, (b) 3 sekunders väntetid efter fel PIN i
    dialogen, (c) PIN-styrkemätare i adminpanelen som föreslår
    8+ tecken vid nästa byte. Datalagret rörs inte – bara
    hashmetoden. (Lager 2 – GitHub-nyckeln – är oförändrat det
    riktiga skrivskyddet.)

250. ✔️ KLAR – 💰 INTÄKTSROBOTEN A+B (ägarens order 2026-11-16
    "robot som genererar intäkt", frågerunda besvarad: C=båda):
    A) INTÄKTSVAKTEN – självläkningsroboten steg19: varje maskin
       ska ha en köpväg (giltig ASIN / lankar.kop / butiker-post),
       annars rapportrad; trasigt ASIN-format flaggas. ENDAST
       RAPPORT – roboten hittar ALDRIG på produktlänkar.
    B) KÖPKLICKS-RÄKNAREN – NY assets/intakt.js (laddas överallt
       av site.js): klick på Amazon-/butiksknappar räknas anonymt
       (Abacus kop-total + kop-<maskin-id>, keepalive-fetch,
       endast tokke2.github.io). 💰 Intäktsrapporten i ADMIN-
       PANELEN: topplista per maskin + ärlig affiliatestatus ur
       json/affiliate.json (🟢 Amazon-tag aktiv · ⏳ väntar på
       Adtraction/Awin-avtal). Aldrig publikt. sw v227.

251.  📖 E-KOKBOKEN (förslag 1102, beställd 2026-11-22): roboten ✔️
   KLART 2026-07-05: kokbok.html: bygger boken i webbläsaren ur recept-index, tar ENDAST recept med meta recept:testad (järnregeln), framsida+innehåll+en sida per recept, "Spara som PDF"=print-CSS. Länkad från recept.html. Växer automatiskt med varje verifiering.
    genererar automatiskt en säljbar PDF av alla 🌟-verifierade
    recept (titel, bild, ingredienstabell, maskininställningar,
    jäst-/bakpulvertipsen) → säljs via Ko-fi/Gumroad. Roboten
    bygger om PDF:en vid varje ny verifiering – köparna har
    alltid senaste versionen, ägaren gör ingenting. Endast
    VERIFIERADE recept får plats (verifieringsmodellen = bokens
    säljargument). Byggs när det finns 🌟-recept att fylla den
    med (idag 0 – bakhelgen först!).

252. ⏳ 🎄 SÄSONGSPAKETET (förslag 1105, beställd 2026-11-22):
    tematiska mini-PDF:er ("Julbaket i maskinerna", påsk,
    midsommar) ur samma PDF-motor som 251 – filtrerat på
    säsongstaggar. Säsongsroboten (förslag 1097) påminner i
    adminpanelen när det är dags att paketera. Samma regel:
    endast verifierade recept.

253. ✔️ KLAR – 🔬 SKÄRPE- & PRESTANDAPASSET (ägarens order
    2026-11-22: "anpassa sig till skärm, bättre layout/design,
    bättre skärpa/DPI, tydligare text/font/bild/kolumn, ej
    grumlig, bättre minneshantering, snabbare, energisnålare"):
    a) SKÄRPAN (design.css v4): font-smoothing på high-DPI-
       skärmar + optimizeLegibility; miniatyrbilder får
       -webkit-optimize-contrast (Chrome/Edge smetar annars
       vid nedskalning).
    b) FLYTANDE RUBRIKER: h1/h2 skalar mjukt med clamp() mellan
       mobil och jätteskärm – rem-baserat (respekterar 🔠 text-
       skalan), utan !important (sidors egna storlekar vinner).
    c) TYDLIGARE KOLUMNER: zebraränder, markerad rubrikrad,
       tabular-nums (siffror i lod), hover-markering endast på
       muspekar-enheter, allt vitt i print.
    d) SURFPLATTEPASSET: 641–1024px utnyttjar bredden (96vw).
    e) ⚡ PRESTANDA (site.js): bilder nedanför vikningen lazy-
       laddas (mindre data/minne/batteri – bilder i synfältet
       rörs aldrig = ingen LCP-skada), decoding=async överallt,
       preconnect till räknar-API:t. sw v228.
    ÄRLIG GRÄNS: AI-källbilder med låg upplösning kan CSS inte
    skärpa – omgenerering i högre upplösning = förslag 1157.

254. ⏳ 🥫 SKAFFERISÖKET (förslag 1133, beställd 2026-11-22):
    "vad har jag hemma?"-sök – bocka i ingredienser du har →
    recepten du kan baka UTAN att handla (matchar mot recept-
    index/ingredienslistor, samma matchningsmotor som kalkylen).

255.  🔀 SMART SORTERING (förslag 1155, beställd 2026-11-22): ✔️
   KLART 2026-07-05: Sorteringsvalet på recept.html sparas i localStorage (mk-sort) och återställs vid nästa besök – alla sorter (betyg/billig/snabb/verifierad/protein/kcal…) fanns redan i apply().
    receptlistan kan sorteras på "senast verifierad" / "högst
    betyg" / "snabbast" (total tid ur portionsmeta) utöver
    dagens ordning. Valet sparas lokalt per besökare.

256. ⏳ 🎓 NYBÖRJARSKOLAN (förslag 1148, beställd 2026-11-22):
    grundteknik-sidor (knåda, jäsa, vika, degkänsla) med egna
    URL:er (SEO!) – länkas automatiskt från stegtexter där
    tekniken nämns. Ägarens egna beskrivningar/bilder, aldrig
    påhittat innehåll.

257. ⏳ 📺 TV-LÄGET (förslag 1153, beställd 2026-11-22): kock-
    läget i jätteformat för köksskärm/surfplatta på avstånd –
    extrastor text, maxkontrast, stegknappar i fullbredd.
    Växel i kocklägets meny, inget nytt läge att underhålla
    (samma data, annan kostym).

258. ⏳ 🧒 KIDS-LÄGET (förslag 1154, beställd 2026-11-22): barn-
    anpassad stegvisning – symboler, korta meningar, "vuxen-
    steg"-märkning där het ugn/maskin kräver vuxen. Ägaren
    väljer per recept om kids-läget erbjuds.

259.  📤 DELNINGSKNAPPEN (förslag 1142, beställd 2026-11-22): ✔️
   KLART 2026-07-05: Täcks helt av punkt 94 (assets/dela.js – delningsark + kopieringsfallback på alla receptsidor).
    mobilens delningsark (Web Share API) på receptsidor –
    delar titel + länk (+ receptkort-bild när 248-badgen
    finns). Diskret fallback: kopiera länk-knapp på datorer.

260. ⏳ 🇬🇧 ENGELSKA LÄGET (förslag 1144, beställd 2026-11-22):
    EN-version av recepten – robotöversatt till json/sprak/
    (robotägd), publiceras ENDAST efter ägargranskning i
    adminpanelen (samma modell som stavningsroboten 1022).
    hreflang + egna URL:er. Nischen är oexploaterad på
    engelska = stor räckviddschans.

261. ⏳ 🇺🇸 CUPS/OZ-LÄGET (förslag 1145, beställd 2026-11-22):
    enhetsväxel dl/g ↔ cups/oz för utländska besökare (bygger
    på enheter.js-motorn). Visas främst i engelska läget (260);
    omvandlingstabeller webbverifieras per ingredienstyp –
    cups är volym, så mjöl/socker får egna faktorer.

262. ⏳ 🪄 RECEPTIMPORTERAREN (förslag 1152, beställd 2026-11-22):
    klistra in valfritt recept (text/URL) i nytt-recept-flödet →
    tolkas och konverteras till maskinformatet (ingredienstabell,
    steg, maskinmappning via dikterings-/fixaEnheter-motorn).
    ALLTID utkast som ägaren granskar – roboten publicerar
    aldrig själv. Killer-differentiator i nischen.

263. ⭐ Favoritstjärnan (förslag 1158) ✔️
   KLART 2026-07-05: assets/favorit.js – ⭐-knapp i receptnavet (174-regeln), lista i localStorage mk-favoriter (stadar-vitlistad); recept.html fick ⭐ Favoriter-filterknappen bredvid 💪/🍃 som läser samma lista. Flyttas mellan enheter via 📦-kortet (265).

264. ⏲️ Köksklockan i kockläget (förslag 1161) ✔️
   KLART 2026-07-05: FANNS REDAN – kockläget har multitimers (⏱️ Starta-knappar per tidsangivelse i steget, cmTimers-raden överlever stegbyten) med pling (AudioContext) + vibration. Bockas av utan nybygge.

265. 📦 Flytta till ny telefon (förslag 1164) ✔️
   KLART 2026-07-05: kort på status.html – exporterar ALLA lokala poster (betyg, favoriter, tema, textskala, bockar; även framtida nycklar) som JSON-fil, import med formatkontroll. Spärrlista som ALDRIG följer med (ens vid import): mk-gh-token, mk-edit-unlocked, mk-pin-sparr.

266. 🌙🖼️ Mörkt delningskort (förslag 1165) ✔️
   KLART 2026-07-05: delningskort-generatorn i dela.js följer temat – mörkt läge ger mörk kortvariant (mörk platta, dämpad varumärkesram, ljus text).

267. ⬆️ Tillbaka till toppen (förslag 1166) ✔️
   KLART 2026-07-05: rund knapp nere till höger (site.js) efter 2 skärmhöjders scroll, mjuk scroll upp; bottom 84px → krockar aldrig med 📤-knappen eller verktygsraden.

268. 🎤 Röstverifiering (ägarorder 2026-07-05, "röststyrning när man verifierar maskin med tider, tex af") ✔️
   KLART 2026-07-05: 🎤 Tala in alltihop-knappen i verifieringsdialogen (maskinmatch.js) – säg t.ex. "Air fry 12 minuter 200 grader vänd halvvägs" så fylls fälten själva: tid → ⏱️-fältet (AF) eller programtexten, grader ≤110 → 🌡️-innertemp, >110 → ugnstemp i programtexten, vänd/skaka → bocken (negation "inte vända" vinner), resten → programnamnet. Grön "Uppfattat"-kvittorad. Svenska (sv-SE), knappen visas bara i webbläsare med taligenkänning (Chrome/Edge/Safari); mikrofonen stoppas ALLTID vid spara/avbryt.

269. 🔗 Maskin → recept-kopplingen (ägarorder 2026-07-05, "bättre recept/maskinhantering") ✔️
   KLART 2026-07-05: självläkningens steg 21 bygger json/maskin-recept.json nattligen ur recept:maskiner-metan (samma matchning som energisteget); varje maskinkort i databasen listar nu sina recept som klickbara chips (📖 Recept med denna maskin + antal); recept utan koppling visas i eget ägarkort under korten (just nu 0 – alla recept är kopplade). Motsatta riktningen fanns redan (maskinlank.js). Robotägd fil – ändras aldrig för hand.

270. 🎨 Layoutpasset v5 (ägarorder 2026-07-05, "bättre layout" – helheten, mobil & dator) ✔️
   KLART 2026-07-05: design.css – synligt tangentbordsfokus (:focus-visible i varumärkesorange), ::selection i varumärkesfärg, kort som lyfter + knappar som svarar vid hovring (ENDAST hover-kapabla pekare – aldrig på touch), mjuk ankarrullning, smala eleganta rullister (ljust+mörkt), sticky tabellrubriker i långa korttabeller (ej print), tunn kortkant i mörkt läge, jämnare kortluft på mobil/surfplatta. Inget flyttat, inget gömt.

271. 🔄 Ingrediens-synken (ägarorder 2026-07-05, "bättre synk av ingredienser mot recept") ✔️
   KLART 2026-07-05: självläkningens steg 22 matchar nattligen VARJE ingrediensrad i VARJE recept mot json/ingredienser.json med EXAKT kalkyl.js-poängtrappan (alias/exakt=100, prefix=80, ordöverlapp 60/40/30) → json/ingrediens-synk.json (robotägd). Ingredienser.html visar 🔄-kortet: osynkade rader (namn + antal + receptchips; pris/kcal kan ej räknas → lägg till vara eller alias-koppla via 🔗 i kalkylen), 💤 oanvända poster i hopfällbar detalj. Första körningen: 25 osynkade (Bakpulver-bristen bekräftad!), 0 tvetydiga, 36 oanvända. Meningsheuristik rensar stegtext ur gamla blandtabeller.

272. 🗄️🛡️ Ingrediens-backupen & raderingsskyddet (ägarorder 2026-07-05) ✔️
   KLART 2026-07-05: (1) backup-ingredienser.yml körs nu VARJE DYGN 04:00 svensk tid med ägarregeln: arkivkopia ENDAST när NYA ingredienser tillkommit; saknas poster vs senaste kopian → 🚨-larmrad i LOGG.md och INGEN arkivering (senaste kopian behåller de borttagna = räddningsplanka); tysta dygn ger ingen commit. (2) Länkkopplade ingredienser (butikslänk, recept-alias eller används av recept enligt nattsynken; synkfil saknas → räknas som använd) kan ENDAST raderas av admin: PIN-låset (SPEC 249) krävs FÖRE dialogen + stark bekräftelse – skriv RADERA för att låsa upp knappen, som listar de skyddade med 🔗. Oanvända okopplade poster raderas som förr.

273. 📉 Prishistoriken (förslag 1169) ✔️
   KLART 2026-07-05: självläkningens steg 23 kokar json/prishistorik.json ur dygnsbackuparna (datum ur filnamnet + dagens läge; oförändrade mittenpunkter komprimeras bort – 8,7 kB för 68 varor). Ingredienser.html fick 📉-kortet: dropdown (⬆️⬇️-varor med prisrörelse först), SVG-graf med min/max-linjer, punkt-tooltips och "+X % sedan DATUM"-rad (röd upp/grön ner). Växer automatiskt för varje backup – 18 varor har redan rörelse.

274. 📬 Synk-plinget i veckorapporten (förslag 1170) ✔️
   KLART 2026-07-05: söndagsmejlet innehåller nu även 🗄️ backupläget (antal nya kopior ELLER 🚨-larm om borttagna poster senaste 7 dagarna, ur backup/ingredienser/LOGG.md) och 🔄 ingrediens-synken (antal osynkade rader + topp 5-namn, eller 🎉-rad när allt är kopplat).

275. 🧱 Standardkonverteraren (ägarorder 2026-07-05, "robot ska konvertera alla recept till samma standard") ✔️
   KLART 2026-07-05: självläkningens steg 24 konverterar gamla blandtabellrecept till sajtstandarden: stegrader → Gör så här-kortets <ol> (egna rubriker som 🔥 FORMNING blir <h3>-sektioner), tipsrader → 💡 Tips-kortet, ingredienstabellen behåller ENDAST rader med mängd. Trygghet: original till backup/recept-standard/ FÖRE ändring (skrivs aldrig över), mk-ing2-recept röres aldrig, idempotent, JSON-LD/meta orörda. Första körningen: 5 recept konverterade (applekakan 22 rader, äppelbrödet 17, tomatsåsen 19, lökbrödet 9, havresmuldegen 7). BONUS: steg 22-synken läser nu även mk-ing2-tabeller (data-namn/data-mangd) + rubrikvarianter → täckning 143 → 232 rader.

276. 🕵️ Hemliga adminpanelen + nyheter/galleri/some/merch (ägarorder 2026-07-05) ✔️
   KLART 2026-07-05: admin.html – PIN-låst (spara.js sidlås), noindex, ALDRIG i meny/sitemap. Fem flikar: 📝 Inlägg (→ json/inlagg.json → nyheter.html), 🖼️ Galleri (bilduppladdning till images/galleri/ via GitHub API → json/galleri.json → galleri.html, båda med delad lightbox assets/lightbox.js: pilar/svep/Esc/bildtext), 📣 Sociala medier (robotens steg 25 skriver utkast + passande hashtags per recept i json/some-utkast.json – ROBOTEN PUBLICERAR ALDRIG SJÄLV, ägaren kopierar/delar FB/X/Pinterest med ett klick; Buffer/Zapier-webhook förberedd i localStorage), 🛍️ Merch (json/merch.json, FÖRBEREDD men EJ lanserad – besökare ser "öppnar snart" på merch.html, butiks-/betallösning väljs vid lansering per ägarorder), 📬 Inkorg (alla formulär går redan till EN adress via Web3Forms-nyckeln; arkivering till json/inkorg.json). Nyheter + Galleri i centralmenyn och sitemapen; ägarredigerade some-utkast bevaras alltid (bevarandetest grönt).

276b. 🩹 Fix (ägarorder 2026-11-28, skärmdump): Adminpanelen-raden BORTTAGEN ur "Verktyg & data" på startsidan (hemlig sida listas inte publikt – nås via losenord.html-vägen eller direkt-URL) + 📰 Nyheter och 🖼️ Galleri tillagda i startsidans EGNA toppmeny (site.js centralmeny hoppar över sidor med egen .topnav – därför saknades flikarna just där). sw v240. ✔️

277. 🕵️ Adminpanelen flyttad till hemliga /bw-admin/ (ägarorder 2026-11-28) ✔️
   KLART 2026-11-28: admin.html borttagen; panelen bor nu på /bw-admin/ (index.html i undermapp – svårgissad adress), PIN-sidlåset i spara.js täcker /bw-admin med och utan index.html. Aldrig i meny/sitemap, noindex.

278. 🎨 10 tryckoriginal i vektor-SVG (ägarorder 2026-11-28) ✔️
   KLART 2026-11-28: merch/svg/01–10 – handbyggda, 100 % redigerbara (lager-id, text som <text>, palettkommentar, tryck-tips om text→banor). Motiv: logga-emblemet, Degen sköter sig själv, Riskokarmagi, Knaprigt utan krångel, Mjukglass MAX, Maskinerna jobbar – jag tar äran, Bakad inte köpt, 100 % HEMBAKAT, Köksvapenskölden, Först kaffe sen bakmaskinen. Visas med förhandsvisning + ⬇️-nedladdning i /bw-admin merchfliken (json/merch.json → tryckoriginal). Visuellt kvalitetsgranskade (renderade + finputsade i 2 varv).

279. 🔐 Automatiskt PIN-byte var 20:e dag med mejl (ägarorder 2026-11-28) ✔️
   KLART 2026-11-28: pin-rotation.yml (nattligt cron) + pinrotation.py – när pin_datum är ≥20 dagar genereras ny PIN (4 siffror + 2 tecken), MEJLAS till ägaren via Web3Forms (tokke2@gmail.com) FÖRE skrivning (mejlfel ⇒ inget byte, aldrig utelåst), därefter skrivs PBKDF2-hash+salt+datum till json/las.json och committas. Hashformatet bitverifierat mot spara.js (Python-hash == live-hash för nuvarande PIN). Koden loggas aldrig.

280. 📸 Galleri ↔ recept-synk (ägarorder 2026-11-28) ✔️
   KLART 2026-11-28: galleribilder kan kopplas till recept i /bw-admin (dropdown ur recept-index). Kopplad bild: 📖-länk i galleriet + i lightboxen, och receptsidan får automatiskt ett "📸 Ur galleriet"-kort (site.js; lightbox lazy-laddas vid klick). Okopplade bilder = noll förändring.

281. 🚀 Lanseringsväxeln för butiken (ägarorder 2026-11-28: "admin ska väljas när han vill lansera" + "ska ej länkas innan varor lagts till") ✔️
   KLART 2026-11-28: 🚀 Lansera-knapp i /bw-admin (SPÄRRAD tills ≥1 vara har status AKTIV), ⏸️ Stäng-knapp när lanserad. Lansering skapar automatiskt ett nyhetsinlägg. Självläkningens steg 26 länkar in/ut butiken (startsidans toppmeny + centralmenyn + noindex-växel i merch.html + sitemap-villkor i steg 6) – idempotent åt båda håll, roboten verkställer inom ett dygn.

282. 👕 Mockupgeneratorn (förslag 1179) ✔️
   KLART 2026-11-28: mockups.py + mockups.yml – renderar varje tryckoriginal på passande produkt (t-shirt/mugg/förkläde, handritade vektorprodukter) → merch/mockups/<stem>-mockup.png (1000 px). 10 butiksbilder genererade och visuellt granskade; 👕-länk per original i /bw-admin. Regenereras automatiskt när original ändras.

283. 📬 Inkorgs-webhooken (förslag 1180) ✔️
   KLART 2026-11-28: inkorg.yml – repository_dispatch (event_type: inkorg, client_payload {kalla, text}) arkiverar inkommande meddelanden till json/inkorg.json (max 300, äldst ut) → syns direkt i 📬-fliken. Manuell testkörning via Actions-fliken. ÄRLIGT: Web3Forms webhook kräver deras betalplan ELLER gratis Pipedream/Make-brygga (lägger på Authorization-headern) – instruktion i panelen.

284. 🗜️ Galleri-miniatyrer (förslag 1182) ✔️
   KLART 2026-11-28: galleribild.py (del 1) – mini/<filnamn>.webp (max 480 px, q70) för varje galleribild; galleri.html laddar miniatyren först med automatisk fallback till originalet (onerror). Original raderas aldrig.

285. 🖼️ OG-delningsbilder (förslag 1183) ✔️
   KLART 2026-11-28: ogbilder.py + og-bilder.yml – 1200×630-delningsbild per recept (emblemet + radbruten titel + sajtrad) → images/og/, og:image/twitter:image skrivs in i recepthuvudet (recepten saknade og:image helt). Bygger ENDAST det som saknas (ägarens egna bilder skrivs aldrig över). Första fullkörningen sker i natt (cron 04:20 UTC) eller vid nästa receptpush; lokal provbild kvalitetsgranskad.

286. 🕵️ EXIF-tvätten (förslag 1186) ✔️
   KLART 2026-11-28: galleribild.py (del 2) – alla jpg/png i images/galleri/ sparas om UTAN metadata (GPS, kameramodell) via galleri-webp.yml (triggas av adminuppladdningar + nattligt). Integritetsskydd för hemmabilder.

287. 📱 Adminpanelen som egen PWA-app (ägarorder 2026-11-28) ✔️
   KLART 2026-11-28: bw-admin/manifest.json (MK Admin, standalone, scope ./) + egna appikoner (emblemet på mörk platta med ADMIN-band, 192+512 maskable) + apple-touch-ikon. Installeras via "Lägg till på hemskärmen" på /bw-admin – egen app-ikon skild från huvudappen. sw cachear aldrig /bw-admin (alltid färsk panel).

288. 📱 Mobilpolishen – hela sajten (ägarorder 2026-11-28) ✔️
   KLART 2026-11-28: central designhöjning för mobil/pekskärm. design.css: tumvänliga träffytor (knappar ≥46 px, fält ≥44 px + 16 px font = inget iOS-zoomhopp), bättre textkontrast på små skärmar (.mini/.muted/.under), större flytande knappar (≥52 px), tydligt :focus-visible-fokus på hela sajten. Menyerna (centralmenyn + startsidans topnav + appens bottenflikar): ikoner 1.3–1.4rem, fliketiketter .58→.68rem, träffytor 60 px, loggan 32 px, större 🔠-knapp. /bw-admin i mobilen: sticky flikrad, fullbreddsknappar, 44px+-flikar. Mörkt läge opåverkat (morkt.js läggs efter design.css och vinner).

289. 🌙 Mörkt läge-fixar ur ägarens mobilskärmdump (2026-11-28) ✔️
   KLART 2026-11-28: (1) topp-/bottenmenyn + startsidans topnav mörknar nu med temat (var kvar ljus → osynliga fliketiketter), temaknappen likaså. (2) Bottenkrocken: Fortsätt-pillret lyfts till egen våning (92 px) ovanför temaknapp + FAB på mobil, 158 px i appläge med bottenflikar. (3) Veckans recept/Billigast just nu-korten följer temat (css-variabler i hem.js i stället för hårdkodat vitt). (4) Egenfix: 288:s kontrasthöjning av gråtext skopad till ENBART ljust läge. sw v244.

290. 🗺️ Krockfria zoner – hela mobilappen (ägarorder 2026-11-28) ✔️
   KLART 2026-11-28: fullständig inventering av ALLA flytande element (grep på position:fixed i samtliga assets) → central våningskarta i design.css. Riktiga krockar lösta: ⬆️ till-toppen låg PÅ temaknappen (båda nere till vänster) → egen våning 76px; 📤 dela-knappen på ingredienssidan låg i FAB-hörnet → våning 90px; kokbokens lila valbar täckte knapparna → allt lyfts när body.mk-kb-val är aktiv; appens bottenflikar lyfter numera HELA kartan (+72px); språkflaggan hålls under menyn på mobil; env(safe-area-inset-bottom) överallt (iPhone-hemindikatorn). Innehållsskydd: overflow-x:clip + overflow-wrap + max-width på bilder/tabeller/iframes i kort. sw v245.

291. 🗂️ Snyggare adminflikar (ägarorder 2026-11-29) ✔️
   KLART 2026-11-29: flikraden i bw-admin fick inramad list (2px ram, rundade hörn, skugga) och varje flik egen 2px-ram med hover-lyft; aktiv flik mörk med skugga.

292. 🤖 Maskinkrav överst + verifieringsruta under instruktionerna ✔️
   KLART 2026-11-29: nytt assets/maskinkrav.js på alla receptsidor: (1) chips "Maskiner som behövs" direkt under h1 (ur recept:maskiner-metan, dubbletter slås ihop, roll visas); (2) grön "✅ Verifierat i köket"-ruta under Gör så här med datum + maskiner – ENDAST när recept:verifierad finns, annars visas ingenting alls.

293. 🧬 Receptvarianter i stället för dubblettrecept (ägarorder 2026-11-29) ✔️
   KLART 2026-11-29: nytt assets/varianter.js + json/varianter.json. Ägaren kan på valfri receptsida (upplåst läge, PIN-låst sparning) lägga en VARIANT – t.ex. knåda in morot/lök före gräddningen – i stället för att ladda upp samma recept igen. Visas för alla besökare som 🧬-ruta under instruktionerna; utan varianter visas inget för besökare. Maskinord tvättas automatiskt ur variantnamnet (ägarregeln "ej maskin i titelnamnet" – maskinerna står redan överst via 292).

294. ✂️ Korttexten klipptes i miniatyrvyn ✔️
   KLART 2026-11-29: .rm-namn i recept.html höjd från 2 till 4 rader (-webkit-line-clamp) – långa namn som "Hundglass – Ananas & Yoghurt – Glassmaskin" syns nu hela. sw v246.

295. 🧬 Variantvakten i nytt recept (förslag 1188) ✔️
   KLART 2026-11-29: varianter.js bevakar receptnamnet på nytt-recept.html mot recept-index.json (ordlikhet i filnamnen, maskinord ignoreras) – vid träff visas lila tipsruta med länk till befintliga receptet: "gör hellre en variant".

296. 🥕 Variantingredienser → inköpslistan (förslag 1189) ✔️
   KLART 2026-11-29: varianter kan ha extraingredienser (en per rad i dialogen). 🧪 Testa varianten lägger dem som 🧬-rader i ingredienstabellen → följer automatiskt med i inköpslistan och "Ställ fram allt". Mängd/namn delas med regex ("1 dl riven morot" → mängd "1 dl").

297. 🤖 Klickbara maskinchips (förslag 1190) ✔️
   KLART 2026-11-29: chipsen "Maskiner som behövs" länkar till maskindatabas.html#id (matchning mot modellnamn/namn i json/maskiner/); omatchade chips förblir olänkade.

298. 🧑‍🍳 Testa varianten i kockläget (förslag 1192) ✔️
   KLART 2026-11-29: aktiv variant (sessionStorage mk-variant-test) blir ett eget 🧬-steg först i kockläget med ändringen + extraingredienserna. ÄGARREGEL: besökare ser 🧪-knappen ENDAST på varianter som ägaren ✅-verifierat (knapp i upplåst läge, PIN-låst sparning); overifierade visar "🧪 ej verifierad ännu". Ägaren kan alltid testa.

299. 🖼️ Variantbilder (förslag 1194) ✔️
   KLART 2026-11-29: valfri bild per variant (URL eller repo-sökväg, t.ex. ur galleriet) – visas som miniatyr i variantrutan, klick öppnar bilden i full storlek. sw v247.

300. 📊 Statistikflik i adminpanelen (ägarorder 2026-11-29) ✔️
   KLART 2026-11-29: ny flik 📊 Statistik i bw-admin: besök totalt + butiksklick (Abacus GET), nya sedan igår, 30-dagarsgraf ur robotägda besok-historik.json, 🏆-topplista över mest besökta recepten (en anonym räknare per receptsida, samma slug-algoritm som site.js). INTEGRITET: endast anonyma räknare – inga IP, inga kakor, inga personuppgifter; laddas först när fliken öppnas.

301. 🔐 PIN återställd + eget val + Bitwarden (ägarorder 2026-11-29) ✔️
   KLART 2026-11-29: las.json återställd (pin_lage=aterstalld, engångskod PBKDF2-hashad; koden gavs ENDAST i chatten). Första upplåsningen: engångskod → ägaren väljer EGEN PIN i Bitwarden-vänligt formulär (riktig form + username + autocomplete new-password/current-password; Enter submit-säkrad). Egen PIN sparas med egen_pin=true → pinrotation.py roterar ALDRIG egen PIN och klientens 20-dagarstvång+påminnelse hoppar över den (annars skulle Bitwarden-posten sluta stämma – säg till om rotationen ska återaktiveras). sw v248.

302. 🔄 Rotation + Bitwarden i samspel (ägarorder 2026-11-29 "funkar med rotation + bitwarden") ✔️
   KLART 2026-11-29: 20-dagarsrotationen är TILLBAKA även för egen PIN – men bytet sker i KLIENTEN vid nästa upplåsning (tvångsbyte i Bitwarden-vänligt new-password-formulär → Bitwarden uppdaterar den sparade posten själv). Roboten mejlar en påminnelse vid dag 20 (EN gång per PIN-period, rotation_pamind-markör) och tar över som säkerhetsnät först efter 40 dagar utan inloggning (roterar + mejlar koden + ber ägaren uppdatera Bitwarden-posten manuellt; egen_pin nollas). Robotvald PIN roteras som förr var 20:e dag. sw v249.

303. 🚨 SÄKERHETSFIX: återställd PIN öppnade låset helt (ägaren upptäckte 2026-11-29) ✔️
   KLART 2026-11-29: requireUnlocks "lås avstängt"-genväg (tom pin_hash = inget lås) kördes FÖRE SPEC 301:s engångskodsgren → hela låset stod öppet under återställningsläget. Fix: genvägen kräver nu även att engangs_hash saknas. Engångskodsgrinden + 3-felspärren gäller därmed som tänkt. (GitHub-nyckelkravet för allt SPARANDE var aldrig påverkat – men grinden ska stoppa nyfikna och gjorde det inte.) sw v250.

304. 🔐 spara.js alltid nätverk-först i service workern ✔️
   KLART 2026-11-29: förklaring till ägarens "inget pin igen": assets serveras stale-while-revalidate, så gamla (hålade) spara.js kunde köras EN sista gång ur cachen trots att fixen låg live. Nu hämtas säkerhetsfilen ALLTID från nätet först (cache endast offline-reserv) – säkerhetslagningar slår igenom omedelbart. sw v251.

305. 🏪 Butiksklick per butik (förslag 1199) ✔️
   KLART 2026-11-29: intakt.js pingar kop-butik-<butik> (hostname→partner-id, annars domännamnsslug) vid varje köpklick; statistikfliken fick kortet "Butiksklick per butik" (partnerlistan ur affiliate.json, aktiv-märkning). Anonymt: endast butiksnamnet räknas.

306. 📬 Veckorapporten++ (förslag 1205) ✔️
   KLART 2026-11-29: veckorapporten innehåller nu 🧬 nya varianter senaste 7 dagarna, 🏆 populäraste receptet (Abacus-toppen) och 🔐 PIN-läget (återställd/egen/robotvald + ålder).

307. 🛡️ Grindtestet i varje push (förslag 1198) ✔️
   KLART 2026-11-29: nytt workflow lastest.yml + lastest.py – körs vid varje push som rör assets/spara.js eller json/las.json: validerar las.json-schemat (hashformat, ≥310000 varv, tomt lås kräver aktivt engångsläge, inga klartextfält), att SPEC 303-gardet finns kvar i spara.js, och att ingen GitHub-token läckt i spårade filer. Rött = bygget stoppas + GitHub mejlar.

308. 🔗 Plattformskopplingar i some-fliken (ägarorder 2026-11-29) ✔️
   KLART 2026-11-29: egen webhook per plattform (Facebook/Instagram/TikTok/YouTube Shorts) + standard-webhook; status "kopplad/via standard/ej kopplad"; utkasten får 📘→FB/📸→IG-knappar. ÄRLIGHET: posten går via ägarens eget gratis Make/Zapier/Pipedream-scenario (kontot kopplas DÄR en gång) – sidan kan aldrig posta själv; URL:er endast i webbläsaren, aldrig i repot.

309. 🎬 Shorts-roboten (ägarorder 2026-11-29) ✔️
   KLART 2026-11-29: shorts.py+yml (startas ENDAST av admin via knappen i panelen – inget schema, ägarorder 2026-11-29): bygger 1080×1920-videor (~15 s, 3 kort: titel+receptbild, beskrivning+maskiner, CTA; PIL-kort + ffmpeg, max 2/körning) → some/shorts/ + json/shorts.json. Publicerar ALDRIG själv (regel 260/262), endast ägarens innehåll (256). Panelen listar utkasten med 🎵 TikTok/▶️ YT Shorts/📘 FB Reels-knappar via kopplingarna; skickat-markering lokalt.

310. 🚪 Logga ut i adminpanelen (ägarorder 2026-11-29) ✔️
   KLART 2026-11-29: knapp uppe till höger – rensar både 30-minuterssessionen och 24h-läget (spara.js exporterar loggaUt) och laddar om till låsskärmen.

311. 🕐 24h-kryssrutan (ägarorder 2026-11-29) ✔️
   KLART 2026-11-29: PIN-dialogen fick "Håll upplåst i 24 h på den här enheten" – localStorage mk-unlock-24h med utgångstid, kollas först i arUpplast, städas när tiden gått ut; panelen visar "🕐 24h-läget: upplåst till HH:MM". Utan kryss gäller 30 minuter som förr. sw v252.

312. 🎬 Egen Shorts-flik + ⚙️ Inställningar-flik (ägarorder 2026-11-29) ✔️
   KLART 2026-11-29: shorts fick egen flik i panelen; webhook-kopplingarna för sociala medier (standard + FB/IG/TikTok/YT) flyttade till ny ⚙️ Inställningar-flik; some-fliken länkar dit. Rättade samtidigt att shorts-kortet låg utanför panelsektionerna. sw v253.

313. 🧹 Luftigare adminpanel utan överlapp (ägarorder 2026-11-29, skärmdump) ✔️
   KLART 2026-11-29: site.js laddas inte längre i /bw-admin – den injicerade publika toppmenyn/språkväljaren/FAB:en/stödraden som låg ÖVER panelinnehållet, och dess Abacus-ping räknade ägarens egna adminbesök i besöksstatistiken (nu renare siffror). Egen 🏠 Till sajten-länk i stället. Luftigare mått: större kortmellanrum/padding, mer label- och flikluft. sw v254.

314. 🎨 Receptdelens layout + flikar + översättning (ägarorder 2026-11-29) ✔️
   KLART 2026-11-29: recept.html-flikarna i SPEC 291-ramstilen (vit inramad flikrad, aktiv flik mörk med skugga – samma som adminpanelen), verktygsraden (sök/sortering/makrofilter) i eget inramat kort, mer luft (större grid-gap, marginaler). Översättning: ~50 handrättade/nya EN-poster + ~30 DE (bl.a. "Auto"→"Car" rättad, "Gör så här"→Method/Zubereitung, alla sorteringsval, saknade UI-ord). _handfixade-lista i sprak-json; sprak-roboten skriver aldrig över befintliga nycklar. sw v255.

315. 🌬️ Luftigare toppmeny (ägarorder 2026-11-29, skärmdump "lite trångt där uppe") ✔️
   KLART 2026-11-29: #mk-nav radbryter nu på desktop när länkarna inte får plats (flex-wrap) i stället för att klämma loggan bakom aktiva fliken och klippa högerikonerna (doldes av överbreddsvaktens overflow-clip). Loggan har fast bredd + nowrap. Mobilen behåller sidoskrollen (nowrap). Språkpillret följer automatiskt menyhöjden (sprak.js placeBelowNav). sw v256.

316. 🔞 Captain Morgan → Systembolaget med åldersmärkning (ägarorder 2026-11-29) ✔️
   KLART 2026-11-29: ingrediensen rom länkad till ägarens exakta Systembolagsadress (regel: produktlänkar hittas aldrig på – endast exakt länk via ✏️). Nytt alkohol:true-fält: ingredienstabellen visar röd 🔞 Länkad 20+-badge, receptsidornas kalkyl visar 🔞 i stället för 🛒, båda med bekräftelsedialog före öppning. ÄRLIGHET: Systembolagets åldersgräns är 20 år i butik (18 år gäller servering) – dialogen anger båda. Referenslänk: prisroboten (willys/hemkop) rör den aldrig. sw v257.

317. 🔞💰 Systembolagspriser i prisroboten (ägarorder 2026-11-29) ✔️
   KLART 2026-11-29: fetch_systembolaget i ingrediens-import.py (klistra in SB-länk → vara med kr/kg ur __NEXT_DATA__: pris/volym/alkohol%, spritdensitet 1−0.0015×alk%) + självläkningens steg27 uppdaterar SB-priser månadsvis (≥30 dagar). Näringsskyddet: uppdateringar får ALDRIG nolla befintliga näringstal (gäller nu ALLA butiker). Rom-posten: 327 → 399.55 kr/kg (riktiga priset 265 kr/700 ml). sw v258.

318. 🌍 Open Food Facts som andra näringskälla (ägarorder 2026-11-29 "finns det något mer än livsmedelsverket?") ✔️
   KLART 2026-11-29: lila 🌍-knapp i ✏️-dialogen – söker Open Food Facts (öppet ODbL-API, ingen nyckel, CORS) och fyller kcal/protein/kolh/fett/fiber per 100 g. Bra för märkesvaror (bikarbonat m.m.) som saknas hos SLV. ÄRLIGHET: användarinlagd data – granska före spara (texten säger det).

319. 🧃 Barnvänlig-raden (förslag 1209) ✔️ – recept med alkoholingrediens får automatiskt "funkar även utan X – hoppa över den" under ingredienstabellen (kalkyl.js, en per sida).

320. 🎬 Shorts-statistik i 📊-fliken (förslag 1210) ✔️ – byggda utkast + skickade per plattform (lokala markeringar).

321. 📬 Inkorgsbadge (förslag 1211) ✔️ – rött olästa-antal på 📬-fliken; nollas när fliken öppnas (mk-inkorg-sedd).

322. 💹 Senaste prisändringarna (förslag 1213) ✔️ – publik lista under prishistoriken på ingredienser.html (senaste ändringen per vara, ±%).

323. 📲 Admin-PWA-genvägar (förslag 1214) ✔️ – manifest-shortcuts (Shorts/Inkorg/Statistik) + ?flik=-öppning i panelen.

324. 🧹 Översättningsvakten (förslag 1216) ✔️ – sprak-roboten skriver json/sprak/granskning.json (oöversatta rader + svenska tecken kvar, max 60/språk, handfixade undantas); listas i ⚙️-flikens nya kort. sw v259.

325. 🛠️ Open Food Facts-sökningen lagad (ägarorder 2026-11-29, skärmdump "kunde inte nå") ✔️
   KLART 2026-11-29: gamla cgi/search.pl svarar 503 (nedlagt hos OFF) – bytt till officiella search-a-licious-API:et (search.openfoodfacts.org, CORS verifierat mot tokke2.github.io) med cgi som reserv. Söktips i dialogen: bäst träffar på engelska ("baking soda" = 184 träffar). Min 3 tecken + 700 ms skrivpaus (API-budget ~10 sök/min). sw v260.

326. 📏 OFF-mått till gram + auto-0kcal (ägarorder 2026-11-29) ✔️
   KLART 2026-11-29: träfflistan omvandlar amerikanska förpackningsmått (oz/lb → g, fl oz/gallon/quart/pint → ml, "16 oz ≈ 454 g"); metriska lämnas orörda. Väljs en träff med 0 kcal kryssas "varan har verkligen 0 kcal" (ei-nollok) i automatiskt + notis. Näringsvärdena var redan per 100 g. sw v261.

327. 🏷️ Bättre receptfiltrering (ägarorder 2026-11-29) ✔️
   KLART 2026-11-29: ⏱️ tidsfilter (≤30 min/≤1 h/≤2 h ur verifierade maskintider – recept utan utläsbar tid döljs ärligt när filtret är på), 🌟 Verifierade-knapp, aktiva filterchips med ✕ per filter + "Rensa alla", och delbara filterlänkar (?q=&m=&k=&tid=&f=&sort= speglas i adressraden och läses vid sidladdning). sw v262.

328. 🧭 Receptbläddring/tillbaka/topp-pil lagade (ägarorder 2026-11-29, skärmdumpar) ✔️
   KLART 2026-11-29: (1) sidopilarnas/piltangenternas receptbyten byggde relativa länkar utan kategorimapp → 404 mellan kategorier – nu central gaTill() med __MK_ROT; (2) rnHome pekade på ../recept.html (fel djup från kategorimappar) → nu ↩️ Tillbaka-knapp (historik om man kom inifrån sajten, annars receptsamlingen) + 🏠 Startsida/📖 Alla recept i Mer-trayn med rätt djup; (3) topp-pilen fick sitt id (mk-top – CSS-reglerna träffade aldrig knappen), visas nu ÄVEN på receptsidor ovanför verktygsraden, tröskel 2→1 skärmhöjd + koll direkt vid laddning; (4) receptnavs sessionscache matchade aldrig (basnamn vs kategoriväg) → basnamnsmatch. sw v263.

329. 🗂️ Kategoriknappar för maskinkortens kopplade recept (ägarorder 2026-11-29) ✔️
   KLART 2026-11-29: maskindatabasens "Recept med denna maskin" grupperas per receptkategori (ur filvägen) – knapprad 🗂️ Alla + en knapp per kategori med antal, klick visar bara den kategorin. Knappraden visas bara när kortet har ≥2 kategorier. Racefix: reservlistan (byggMaskinRecept) skriver inte längre över kart-renderingen (data-mrec-karta-flaggan). CSS i design.css inkl. mörkt tema. sw v264.

330. 🗂️ Ingredienskategorier (ägarorder 2026-11-29) ✔️
   Databasen indelad i 12 kategorier (Pålägg/Skafferi/Mejeri & ägg/Kött fisk protein/Mjöl gryn/Socker/Bak & kryddor/Grönsaker/Frukt/Olja/Dryck/Övrigt) via prioriterad regex-ordlista + alkohol-flaggan; fältet kategori i json övertrumfar. Knapprad med antal; vald kategori filtrerar; standardvyn grupperas med kategorirubriker i stället för bokstäver. sw v265.
331. 🛒 Ingrediensklick i recepten (ägarorder 2026-11-29) ✔️
   Varje ingrediensrad i recepten får 🛒-knapp → dialog: "Till butiksdiskarna" (ingredienser.html#ing=<namn> som söker fram + markerar raden) eller "Lägg i inköpslistan" (localStorage mk-inkop, avbockning/radering/töm i egen vy, badge med antal). Byggd i assets/inkopslista.js.
332. 🛟 Meny-livboj (förslag 1218) ✔️ – statisk mini-CSS för #mk-nav inbakad i receptsidor med statisk meny → menyn ser aldrig trasig ut om site.js inte laddar.
333. 🧠 Kategoriminne maskinsidan (förslag 1219) ✔️ – senast valda receptkategorin per maskin sparas (mk-mrec-kat-<id>) och återställs.
334. 📱 QR för filterlänkar (förslag 1225) ✔️ – "📱 QR"-knapp i receptfiltrens chipsrad → overlay med QR (api.qrserver.com) för aktuell delbar vy.
335. 🖼️ OFF-miniatyrer (förslag 1226) ✔️ – produktbilder (image_front_small_url) i Open Food Facts-träfflistan, onerror-städning, cgi-reserven hämtar fältet.

336. 🧩 Ingrediensdelar i recepten (ägarorder 2026-11-30) ✔️
   Rader med VERSAL-prefix ("🥯 FYLLNING: Strösocker", "🎨 DEKORATION: Ägg") grupperas automatiskt under delrubriker i ingredienstabellen; raderna utan prefix rubriceras "🥖 Bak". Kända delar får namn+emoji (Fyllning/Dekoration & pensling/Topping/Glasyr/Sås/Marinad/Garnering m.fl.), okända kapitaliseras. Recept utan prefix lämnas orörda. Körs sent (1,2 s) så kalkyl/skala/avbockning hunnit läsa tabellen; rubrikraden har 1 td → kockläget ignorerar den naturligt. Skydd: inkopslista (utskrift + 🛒) och etikett hoppar över .mk-del-rubrik; ✏️-städlistan tar bort .mk-del-rubrik + .mk-ing-shop + .ink-bdg ur sparade filer (den sista var en SPEC 331-bugg – 🛒-knappar hade annars bakats in vid ✏️-spar). Nya delar märks med "DELNAMN:" i ingrediensnamnet. sw v266.

337. 👁️ Bättre synlighet på startsidan (ägarorder 2026-11-30, skärmdump) ✔️
   Inget nytt byggt – tre synlighetsfixar: (1) kortrubriker klipptes mitt i ordet ("Receptsamlinge/n") av overflow-wrap:anywhere → rubriker får break-word + svensk avstavning (hyphens:auto); (2) huvudkorten går till 1 kolumn redan ≤480 px (tidigare 380) – rymligare på vanliga mobiler; (3) språkpillret visar bara flaggan+pilen på mobil (≤640) så det inte täcker knapparna under (hero-CTA i skärmdumpen). sw v267.

338. 🌍 Språkpillret: inget göms (ägarorder 2026-11-30, rättelse av 337:3) ✔️
   337:s mobilregel som dolde "Svenska"-texten BORTTAGEN (ägarorder: inget ska gömas). I stället ligger pillret nu i DOKUMENTFLÖDET: egen högerställd rad (#mk-lang-rad) direkt under toppmenyn (eller överst i body när menyn är i bottenläge) – hela texten alltid synlig och pillret kan aldrig täcka knappar. Dessutom borttagen: receptsidornas gamla döljregel för #mk-lang (receptnav.js) – pillret syns nu även på recepten. sw v268.

339. 👁️ Mörkt tema-kontrast (ägarorder 2026-11-30, skärmdump recept.html) ✔️
   Huvudfelet: maskin-/kategorirullgardinerna hade inline background:#fff → vit ruta med ljus ärvd text (oläsligt). Fix: (1) väljarna temadrivna (var(--card)/var(--dark)); (2) design.css-mörkerregler med !important för input/select/textarea (mörk bakgrund, ljus text, synlig ram #55606c) + option-färger + ljusare placeholder + orange fokusring; (3) kort får skönjbar kant i mörkt läge, th-text ljusare, --muted höjd a9b3b5→bac5c7; (4) print-skydd: mörka fälten blir ljusa på papper (etiketter/utskrift alltid ljusa-regeln). sw v269.

340. 👁️ Mörkt tema-kontrast på ALLA sidor (ägarorder "gör samma på alla sidor") ✔️
   design.css fångar nu gamla hårdkodade vita inline-stilar i mörkt läge med attributselektor + !important: `html.mk-dark [style*="background:#fff"] { background:var(--card)!important; color:var(--dark)!important }` – träffar modaler, chips, knappar m.m. på samtliga sidor utan att röra varje fil. nytt-recept.html #fKat temadriven. Print-blocket nollställer (etiketter/utskrift alltid ljusa).

341. 🧰 sw-självläkning med rätt djup (förslag 1230) ✔️
   healAndCache injicerade alltid `../assets/site.js` – fel för recept i underkategorimappar. Ny siteSnippetFor(request) räknar djupet från sw-scopet och bygger rätt antal `../`. sw v270.

342. 🔤 Textstorleksväljare A/A+/A++ (förslag 1229) ✔️
   Ny assets/syn.js: ⚙️-knapp (verktygsraden på receptsidor, flytande rund knapp ovanför temaknappen annars) med panel "Syn & läsbarhet". Textknapparna styr befintliga motorn mk-textskala (100/112/125 %, appliceras tidigt i site.js). mk-textskala vitlistad i stadare.js.

343. 🔦 Hög kontrast-läge (förslag 1237) ✔️
   Samma ⚙️-panel: "Hög kontrast PÅ/AV" → html.mk-hc (mk-kontrast i localStorage, appliceras tidigt i site.js utan blink). design.css: svarta/vita ramar 2px på kort & fält, understrukna länkar, knallgul fokusring; egen variant ovanpå mörkt tema (#000-bakgrund, vita ramar). Print nollställer. syn.js i sw-CORE.

344. 🛡️ Temakontrast-vakt i grindtestet (förslag 1228) ✔️
   lastest.py sektion 4: bygget faller om någon spårad HTML-fil har select/input/textarea med hårdkodad vit inline-bakgrund (339-felet), eller om design.css tappar mörkt-tema-!important-reglerna (339) eller inline-vit-fångaren (340).

345. 🕵️ Receptskaparen flyttad till den hemliga adminpanelen ✔️
   Hela text-/HTML-importen, parsning, maskinförslag, förhandsvisning, nedladdning och direktuppladdning finns nu under `/bw-admin/nytt-recept.html`, nås via 🍳 Recept i `/bw-admin/`. `assets/spara.js` PIN-skyddar ALLA `/bw-admin/`-undersidor; adminrecept-sidan laddar spara.js + varianter.js men aldrig site.js. `nytt-recept.html` i repo-roten är endast en noindex-informationssida utan formulär, filfält eller uppladdningslänkar. Publik toppmeny, startsida, recept-/maskinsidor, PWA-genväg och sitemap länkar inte längre dit; receptönskemål går via den publika önskelistan. Maskin-/recept-JSON och förhandsvisning använder korrekt `../`-rot från adminmappen. Grindtestet stoppar återinförande av uppladdning/länkar på offentliga sidor. sw v271.

## ⏸️ ARBETSREGEL FÖR ROADMAPEN (användarens beställning)

- 🛡️ REGRESSIONSKOLL VID VARJE KODÄNDRING: när kod skrivs eller
  uppdateras ska AI:n ALLTID kontrollera att inget befintligt
  försvunnit eller slutat fungera:
  1) Före/efter-jämförelse av filen (befintliga funktioner, API:er
     (window.__MK_*), event-kopplingar och städlistor ska finnas kvar)
  2) node --check / python ast på ALLA ändrade filer
  3) jsdom-test som även rör vid NÄRLIGGANDE funktioner (inte bara
     den nya) – t.ex. vid ändring i kalkyl.js testas att smakval,
     källval och underrader fortfarande byggs
  4) Vid minsta tvekan: grep efter funktionen/ID:t i hela assets/
     för att se att inga beroenden brutits.
  Raderingar av befintlig kod får ENDAST ske avsiktligt och ska då
  nämnas uttryckligen i leveransen ("borttaget: X, därför att Y").

- Roadmap-punkter byggs ENDAST när användaren uttryckligen beställer
  dem ("bygg 44", "bygg kryddskåpskollen" e.d.). Skriv ingen kod för
  en roadmap-funktion i förväg.
- KOMMANDE-punkter TAS ALDRIG BORT ur roadmapen. Endast när en punkt
  är IMPLEMENTERAD flyttas/märks den som ✔️ KLAR i specen.
- Kommandon ("förslag"/"töm"/"checklista"/"lista"/"kommande"/"filer"):
  se 🗣️ KOMMANDON-tabellen under ARBETSRUTINER.

## BACKUP AV INGREDIENSDATABASEN (automatisk, veckovis)

Ingrediensdatabasen ska ALDRIG kunna gå förlorad. Robot:
`.github/workflows/backup-ingredienser.yml` körs varje söndag
kl 04:00 svensk tid (och manuellt via Actions → "Veckobackup
ingredienser" → Run workflow).

- Arkiverar `json/ingredienser.json` → `backup/ingredienser/ingredienser-ÅÅÅÅ-MM-DD.json`
  och `json/ingrediens-lankar.txt` → `backup/ingredienser/ingrediens-lankar-ÅÅÅÅ-MM-DD.txt`.
- Vägrar arkivera trasig JSON eller tom databas (skyddar arkivet).
- Oförändrat innehåll ⇒ ingen dubblettfil, men körningen loggas alltid
  i `backup/ingredienser/LOGG.md` (tabell: datum/fil/resultat).
- Gamla kopior raderas ALDRIG automatiskt.
- ÅTERSTÄLLNING: öppna datumfilen i `backup/ingredienser/` på GitHub,
  kopiera innehållet till `json/ingredienser.json`, committa.


## FÖRSLAGSLÅDAN v3 (forslag.html)

- 🚀 DIREKTSÄNDNING FRÅN SIDAN (inget mailprogram!): Web3Forms-API
  (gratis 250/mån). ÄGARSTEG: web3forms.com → ange tokke2@gmail.com →
  Create Access Key (inget konto) → klistra nyckeln i json/forslag.json
  → "web3forms_nyckel". Formuläret POST:ar direkt, bekräftelse visas
  på sidan, användarens adress blir svara-till. Nyckeln är ofarlig
  publikt (kan endast skicka till din adress). TOM NYCKEL/API-fel =
  mailto-RESERV (mailprogram öppnas förifyllt). Användarens e-post
  obligatorisk i båda lägena.
- 🗳️ RÖSTLISTAN: json/forslag-lista.json (id/titel/beskrivning/
  status/datum). Röster = Abacus idea-<id>, en per webbläsare.
  Sortering: öppna först (flest röster överst) → kommande → färdiga
  (nedtonade).
- 🛠️ ADMIN (endast upplåst session, spara.js): ➕ Lägg till förslag
  (från inkomna mail) · 🔜 Kommande · ✅ Färdig · ↩️ Öppen · 🗑️ Ta bort.
  Allt sparas lösenordsskyddat till json/forslag-lista.json.

## UPPLADDNINGSRUTINER

1. En logisk ändring = EN commit (undvik deploy-krockar; vänta på grön bock i Actions)
2. Skriv beskrivande commit-text (visas i startsidans ändringslogg!): "Nytt recept: köttgryta"
3. Nya recept → recept/ · nya maskiner → json/maskiner/ · bilder → images/ resp. images/recept/
4. Energidata → json/energi.json (glöm inte!)
5. Reservlistorna (maskiner-index/recept-index) behöver INTE uppdateras på GitHub Pages,
   men det skadar inte (krävs bara på andra webbhotell utan GitHub API).

## INSTRUKTION TILL AI SOM FÅR DENNA SPEC

När användaren ber om ett recept:
1. Välj maskin(er) ur maskinparken ovan – mest dedikerat program vinner
2. Respektera maskinernas VIKTIGT-varningar
3. Producera: (a) komplett recept-HTML enligt skelettet, (b) energirad för json/energi.json,
   (c) ev. instruktion om receptbild
4. Följ designsystemet och platsmärkningen
5. Ange alltid var varje fil ska laddas upp

När användaren ber om en maskin:
1. Sök upp OFFICIELL bruksanvisning, verifiera programtider
2. Producera json-fil enligt maskinmallen med effekt_w och bild-instruktion
