"""Batch 22: city clocks, cooking conversions by ingredient, VAT/GST by country, event countdowns."""
import json
from tools._h import I, S, X
from tools.more_v import K

ONE = '<div class="pane" style="grid-column:1/-1" id="box"></div>'
TOOLS = []

# ---------------- 1. current time in a city ----------------
CITIES = """New York|USA|America/New_York
Los Angeles|USA|America/Los_Angeles
Chicago|USA|America/Chicago
Houston|USA|America/Chicago
Phoenix|USA|America/Phoenix
Denver|USA|America/Denver
Seattle|USA|America/Los_Angeles
San Francisco|USA|America/Los_Angeles
Miami|USA|America/New_York
Boston|USA|America/New_York
Washington DC|USA|America/New_York
Atlanta|USA|America/New_York
Dallas|USA|America/Chicago
Las Vegas|USA|America/Los_Angeles
Honolulu|USA|Pacific/Honolulu
Anchorage|USA|America/Anchorage
Toronto|Canada|America/Toronto
Vancouver|Canada|America/Vancouver
Montreal|Canada|America/Toronto
Calgary|Canada|America/Edmonton
Mexico City|Mexico|America/Mexico_City
Havana|Cuba|America/Havana
Kingston|Jamaica|America/Jamaica
Panama City|Panama|America/Panama
Bogota|Colombia|America/Bogota
Lima|Peru|America/Lima
Quito|Ecuador|America/Guayaquil
Caracas|Venezuela|America/Caracas
Santiago|Chile|America/Santiago
Buenos Aires|Argentina|America/Argentina/Buenos_Aires
Sao Paulo|Brazil|America/Sao_Paulo
Rio De Janeiro|Brazil|America/Sao_Paulo
Montevideo|Uruguay|America/Montevideo
London|United Kingdom|Europe/London
Manchester|United Kingdom|Europe/London
Edinburgh|United Kingdom|Europe/London
Dublin|Ireland|Europe/Dublin
Paris|France|Europe/Paris
Berlin|Germany|Europe/Berlin
Munich|Germany|Europe/Berlin
Frankfurt|Germany|Europe/Berlin
Madrid|Spain|Europe/Madrid
Barcelona|Spain|Europe/Madrid
Lisbon|Portugal|Europe/Lisbon
Rome|Italy|Europe/Rome
Milan|Italy|Europe/Rome
Amsterdam|Netherlands|Europe/Amsterdam
Brussels|Belgium|Europe/Brussels
Zurich|Switzerland|Europe/Zurich
Geneva|Switzerland|Europe/Zurich
Vienna|Austria|Europe/Vienna
Prague|Czech Republic|Europe/Prague
Warsaw|Poland|Europe/Warsaw
Budapest|Hungary|Europe/Budapest
Bucharest|Romania|Europe/Bucharest
Sofia|Bulgaria|Europe/Sofia
Athens|Greece|Europe/Athens
Belgrade|Serbia|Europe/Belgrade
Zagreb|Croatia|Europe/Zagreb
Stockholm|Sweden|Europe/Stockholm
Oslo|Norway|Europe/Oslo
Copenhagen|Denmark|Europe/Copenhagen
Helsinki|Finland|Europe/Helsinki
Reykjavik|Iceland|Atlantic/Reykjavik
Kyiv|Ukraine|Europe/Kyiv
Moscow|Russia|Europe/Moscow
Istanbul|Turkey|Europe/Istanbul
Ankara|Turkey|Europe/Istanbul
Dubai|UAE|Asia/Dubai
Abu Dhabi|UAE|Asia/Dubai
Riyadh|Saudi Arabia|Asia/Riyadh
Jeddah|Saudi Arabia|Asia/Riyadh
Doha|Qatar|Asia/Qatar
Kuwait City|Kuwait|Asia/Kuwait
Manama|Bahrain|Asia/Bahrain
Muscat|Oman|Asia/Muscat
Tehran|Iran|Asia/Tehran
Baghdad|Iraq|Asia/Baghdad
Amman|Jordan|Asia/Amman
Beirut|Lebanon|Asia/Beirut
Jerusalem|Israel|Asia/Jerusalem
Tel Aviv|Israel|Asia/Jerusalem
Cairo|Egypt|Africa/Cairo
Casablanca|Morocco|Africa/Casablanca
Tunis|Tunisia|Africa/Tunis
Algiers|Algeria|Africa/Algiers
Lagos|Nigeria|Africa/Lagos
Abuja|Nigeria|Africa/Lagos
Accra|Ghana|Africa/Accra
Dakar|Senegal|Africa/Dakar
Nairobi|Kenya|Africa/Nairobi
Addis Ababa|Ethiopia|Africa/Addis_Ababa
Kampala|Uganda|Africa/Kampala
Dar Es Salaam|Tanzania|Africa/Dar_es_Salaam
Kinshasa|DR Congo|Africa/Kinshasa
Johannesburg|South Africa|Africa/Johannesburg
Cape Town|South Africa|Africa/Johannesburg
Karachi|Pakistan|Asia/Karachi
Lahore|Pakistan|Asia/Karachi
Islamabad|Pakistan|Asia/Karachi
Delhi|India|Asia/Kolkata
Mumbai|India|Asia/Kolkata
Bangalore|India|Asia/Kolkata
Chennai|India|Asia/Kolkata
Kolkata|India|Asia/Kolkata
Hyderabad|India|Asia/Kolkata
Dhaka|Bangladesh|Asia/Dhaka
Colombo|Sri Lanka|Asia/Colombo
Kathmandu|Nepal|Asia/Kathmandu
Kabul|Afghanistan|Asia/Kabul
Tashkent|Uzbekistan|Asia/Tashkent
Almaty|Kazakhstan|Asia/Almaty
Baku|Azerbaijan|Asia/Baku
Tbilisi|Georgia|Asia/Tbilisi
Bangkok|Thailand|Asia/Bangkok
Hanoi|Vietnam|Asia/Ho_Chi_Minh
Ho Chi Minh City|Vietnam|Asia/Ho_Chi_Minh
Phnom Penh|Cambodia|Asia/Phnom_Penh
Yangon|Myanmar|Asia/Yangon
Kuala Lumpur|Malaysia|Asia/Kuala_Lumpur
Singapore|Singapore|Asia/Singapore
Jakarta|Indonesia|Asia/Jakarta
Bali|Indonesia|Asia/Makassar
Manila|Philippines|Asia/Manila
Hong Kong|China|Asia/Hong_Kong
Beijing|China|Asia/Shanghai
Shanghai|China|Asia/Shanghai
Shenzhen|China|Asia/Shanghai
Taipei|Taiwan|Asia/Taipei
Seoul|South Korea|Asia/Seoul
Tokyo|Japan|Asia/Tokyo
Osaka|Japan|Asia/Tokyo
Ulaanbaatar|Mongolia|Asia/Ulaanbaatar
Sydney|Australia|Australia/Sydney
Melbourne|Australia|Australia/Melbourne
Brisbane|Australia|Australia/Brisbane
Perth|Australia|Australia/Perth
Adelaide|Australia|Australia/Adelaide
Auckland|New Zealand|Pacific/Auckland
Wellington|New Zealand|Pacific/Auckland
Suva|Fiji|Pacific/Fiji
Male|Maldives|Indian/Maldives
Port Louis|Mauritius|Indian/Mauritius
Philadelphia|USA|America/New_York
San Diego|USA|America/Los_Angeles
Detroit|USA|America/Detroit
Minneapolis|USA|America/Chicago
Orlando|USA|America/New_York
Austin|USA|America/Chicago
Nashville|USA|America/Chicago
Portland|USA|America/Los_Angeles
Salt Lake City|USA|America/Denver
New Orleans|USA|America/Chicago
Ottawa|Canada|America/Toronto
Edmonton|Canada|America/Edmonton
Winnipeg|Canada|America/Winnipeg
Halifax|Canada|America/Halifax
Guadalajara|Mexico|America/Mexico_City
Cancun|Mexico|America/Cancun
San Juan|Puerto Rico|America/Puerto_Rico
Santo Domingo|Dominican Republic|America/Santo_Domingo
Guatemala City|Guatemala|America/Guatemala
San Jose|Costa Rica|America/Costa_Rica
Medellin|Colombia|America/Bogota
La Paz|Bolivia|America/La_Paz
Asuncion|Paraguay|America/Asuncion
Brasilia|Brazil|America/Sao_Paulo
Birmingham|United Kingdom|Europe/London
Glasgow|United Kingdom|Europe/London
Hamburg|Germany|Europe/Berlin
Lyon|France|Europe/Paris
Naples|Italy|Europe/Rome
Porto|Portugal|Europe/Lisbon
Krakow|Poland|Europe/Warsaw
Riga|Latvia|Europe/Riga
Vilnius|Lithuania|Europe/Vilnius
Tallinn|Estonia|Europe/Tallinn
Minsk|Belarus|Europe/Minsk
St Petersburg|Russia|Europe/Moscow
Izmir|Turkey|Europe/Istanbul
Sharjah|UAE|Asia/Dubai
Mecca|Saudi Arabia|Asia/Riyadh
Medina|Saudi Arabia|Asia/Riyadh
Damascus|Syria|Asia/Damascus
Alexandria|Egypt|Africa/Cairo
Khartoum|Sudan|Africa/Khartoum
Luanda|Angola|Africa/Luanda
Harare|Zimbabwe|Africa/Harare
Lusaka|Zambia|Africa/Lusaka
Durban|South Africa|Africa/Johannesburg
Peshawar|Pakistan|Asia/Karachi
Pune|India|Asia/Kolkata
Ahmedabad|India|Asia/Kolkata
Chittagong|Bangladesh|Asia/Dhaka
Chiang Mai|Thailand|Asia/Bangkok
Cebu|Philippines|Asia/Manila
Guangzhou|China|Asia/Shanghai
Busan|South Korea|Asia/Seoul
Kyoto|Japan|Asia/Tokyo
Canberra|Australia|Australia/Sydney
Darwin|Australia|Australia/Darwin
Christchurch|New Zealand|Pacific/Auckland"""
CJS = r"""const P=NT,Z='__Z__',C='__C__';P.$('#box').innerHTML=`<p class="lbl">Current Time In ${C}</p><p class="big num" id="t" style="font:800 clamp(40px,9vw,84px) system-ui;letter-spacing:-.03em;margin:4px 0">--:--:--</p><p id="d" style="font-size:18px;font-weight:600"></p><div class="stat-row" style="margin-top:18px" id="st"></div><div class="row" style="margin-top:16px"><button class="btn ghost sm" id="f">Switch To 12 / 24 Hour</button><button class="btn sm" id="cp">Copy Time</button></div>`;let h12=P.store.get('h12',true);const off=(z,d)=>{const s=d.toLocaleString('en-US',{timeZone:z,timeZoneName:'longOffset'}).split('GMT')[1]||'+00:00';const m=s.match(/([+-])(\d+):?(\d+)?/);return m?(m[1]==='-'?-1:1)*(+m[2]*60+(+m[3]||0)):0};const tick=()=>{const n=new Date();P.$('#t').textContent=n.toLocaleTimeString('en-US',{timeZone:Z,hour12:h12});P.$('#d').textContent=n.toLocaleDateString('en-GB',{timeZone:Z,weekday:'long',day:'numeric',month:'long',year:'numeric'});const o=off(Z,n),me=-n.getTimezoneOffset(),df=(o-me)/60,ab=n.toLocaleString('en-US',{timeZone:Z,timeZoneName:'short'}).split(' ').pop();P.$('#st').innerHTML=[['UTC Offset','UTC'+(o>=0?'+':'−')+String(Math.floor(Math.abs(o)/60)).padStart(2,'0')+':'+String(Math.abs(o)%60).padStart(2,'0')],['Time Zone',ab],['Compared With You',df===0?'Same Time':Math.abs(df)+' h '+(df>0?'Ahead':'Behind')],['Your Local Time',n.toLocaleTimeString('en-US',{hour:'numeric',minute:'2-digit',hour12:h12})]].map(([l,v])=>`<div class="stat"><b class="num" style="font-size:18px">${v}</b><span>${l}</span></div>`).join('')};tick();setInterval(tick,1000);P.$('#f').onclick=()=>{h12=!h12;P.store.set('h12',h12);tick()};P.$('#cp').onclick=()=>P.copy(P.$('#t').textContent+' — '+P.$('#d').textContent+' ('+C+')');"""
_seenc = set()
for i, ln in enumerate(CITIES.split('\n')):
    c, co, z = ln.split('|'); sl = 'time-in-' + c.lower().replace(' ', '-')
    if sl in _seenc: continue
    _seenc.add(sl)
    TOOLS.append(X(sl, f'Current Time In {c}', 'date', f'See the exact local time and date in {c}, {co} right now, with the UTC offset and the difference from your own time.', ONE,
      CJS.replace('__Z__', z).replace('__C__', c.replace("'", '')),
      [f'This live clock shows the current time in {c}, {co}, to the second, together with today’s date there, the time zone abbreviation and the offset from UTC.',
       f'It also compares {c} with the clock on your own device, so you can see at a glance whether it is a sensible hour to call, message or schedule a meeting. Daylight saving changes are applied automatically.'],
      ['Open the page: the clock starts at once.', 'Read the date, UTC offset and the difference from your time.', 'Switch between 12 and 24 hour format, or copy the time.'],
      [(f'What Time Zone Is {c} In?', f'{c} uses the {z.replace("_", " ")} time zone. The current abbreviation and UTC offset are shown under the clock.'),
       (f'Does {c} Use Daylight Saving Time?', 'If it does, the clock and the offset on this page change automatically on the right dates.')],
      8 if i < 40 else 4, f'time in {c.lower()} current time {c.lower()} now {co.lower()} time what time is it in {c.lower()} local time', rel=['world-clock', 'time-zone-converter', 'meeting-planner']))

# ---------------- 2. cooking conversions by ingredient (grams per US cup) ----------------
ING = [('Flour', 'flour', 120, 'all-purpose flour, spooned and levelled'), ('Sugar', 'sugar', 200, 'white granulated sugar'), ('Brown Sugar', 'brown-sugar', 213, 'packed brown sugar'), ('Powdered Sugar', 'powdered-sugar', 113, 'unsifted icing sugar'),
       ('Butter', 'butter', 227, 'butter (two US sticks per cup)'), ('Milk', 'milk', 245, 'whole milk'), ('Water', 'water', 237, 'water'), ('Honey', 'honey', 340, 'honey'), ('Oil', 'oil', 218, 'vegetable or olive oil'), ('Rice', 'rice', 185, 'uncooked long-grain white rice'),
       ('Oats', 'oats', 90, 'rolled oats'), ('Cocoa Powder', 'cocoa-powder', 85, 'unsweetened cocoa powder'), ('Salt', 'salt', 288, 'fine table salt'), ('Yogurt', 'yogurt', 245, 'plain yogurt'), ('Cream', 'cream', 238, 'heavy or double cream'),
       ('Peanut Butter', 'peanut-butter', 258, 'smooth peanut butter'), ('Chocolate Chips', 'chocolate-chips', 170, 'chocolate chips'), ('Almond Flour', 'almond-flour', 96, 'blanched almond flour'), ('Cornstarch', 'cornstarch', 128, 'cornstarch (cornflour)'), ('Bread Flour', 'bread-flour', 127, 'bread flour'),
       ('Cake Flour', 'cake-flour', 114, 'cake flour'), ('Maple Syrup', 'maple-syrup', 322, 'maple syrup'), ('Cream Cheese', 'cream-cheese', 232, 'cream cheese'), ('Shredded Cheese', 'shredded-cheese', 113, 'shredded cheddar or mozzarella'), ('Breadcrumbs', 'breadcrumbs', 108, 'dry breadcrumbs')]
for n, sl, g, what in ING:
    for a, b, f, lab in (('cups', 'grams', g, 'Cups'), ('grams', 'cups', 1 / g, 'Grams'), ('tablespoons', 'grams', g / 16, 'Tablespoons'), ('grams', 'tablespoons', 16 / g, 'Grams')):
        A, B = a.title(), b.title(); ex = {'cups': 1, 'grams': 100, 'tablespoons': 2}[a]
        rows = ';'.join(f"['{v} {A if v != 1 else A[:-1]}',f({v}*{f!r})+' {B}']" for v in ({'cups': (0.25, 0.5, 0.75, 1.5, 2, 3), 'grams': (50, 150, 200, 250, 500), 'tablespoons': (1, 3, 4, 8)}[a])).replace(';', ',')
        TOOLS.append(K(f'{sl}-{a}-to-{b}', f'{n} {A} To {B} Converter', 'life', f'Convert {a} of {n.lower()} to {b} for baking and cooking. 1 US cup of {what} weighs about {g} g.',
          [I('v', f'{n} ({lab})', ex)],
          f"const f=x=>NT.fmt(x,x<10?2:1);v=>{{if(isNaN(v.v))return[];return[['{n} In {B}',f(v.v*{f!r})+' {b}'],{rows}]}}",
          f'{b} = {a} × {round(f, 4)}  (1 US cup of {n.lower()} ≈ {g} g, 1 cup = 16 tablespoons)', f'{n.lower()} {a} to {b} how many {b} in a {a[:-1]} of {n.lower()} baking conversion {sl}',
          f'A cup measures volume, a gram measures weight, so the conversion is different for every ingredient. These figures are for {what}. Scooping straight from the bag packs more into the cup, so for baking it is always more reliable to weigh.',
          [(f'How Many Grams Is 1 Cup Of {n}?', f'About {g} grams for {what}.'), ('Is This For US Or Metric Cups?', 'US cups (237 ml). A metric cup is 250 ml, about 5 percent more.')], 5, rel=['cooking-measurement-converter', 'oven-temperature-converter']))

# ---------------- 3. VAT / GST by country (standard rate, editable) ----------------
VAT = [('United Kingdom', 'uk', 20, 'VAT'), ('Germany', 'germany', 19, 'VAT'), ('France', 'france', 20, 'VAT'), ('Italy', 'italy', 22, 'VAT'), ('Spain', 'spain', 21, 'VAT'), ('Netherlands', 'netherlands', 21, 'VAT'), ('Belgium', 'belgium', 21, 'VAT'), ('Ireland', 'ireland', 23, 'VAT'),
       ('Portugal', 'portugal', 23, 'VAT'), ('Austria', 'austria', 20, 'VAT'), ('Sweden', 'sweden', 25, 'VAT'), ('Denmark', 'denmark', 25, 'VAT'), ('Norway', 'norway', 25, 'VAT'), ('Finland', 'finland', 25.5, 'VAT'), ('Poland', 'poland', 23, 'VAT'), ('Czech Republic', 'czech', 21, 'VAT'),
       ('Hungary', 'hungary', 27, 'VAT'), ('Greece', 'greece', 24, 'VAT'), ('Bulgaria', 'bulgaria', 20, 'VAT'), ('Croatia', 'croatia', 25, 'VAT'), ('Slovenia', 'slovenia', 22, 'VAT'), ('Latvia', 'latvia', 21, 'VAT'), ('Lithuania', 'lithuania', 21, 'VAT'), ('Luxembourg', 'luxembourg', 17, 'VAT'),
       ('Malta', 'malta', 18, 'VAT'), ('Cyprus', 'cyprus', 19, 'VAT'), ('Switzerland', 'switzerland', 8.1, 'VAT'), ('Turkey', 'turkey', 20, 'VAT'), ('UAE', 'uae', 5, 'VAT'), ('Saudi Arabia', 'saudi', 15, 'VAT'), ('Bahrain', 'bahrain', 10, 'VAT'), ('Oman', 'oman', 5, 'VAT'),
       ('Egypt', 'egypt', 14, 'VAT'), ('South Africa', 'south-africa', 15, 'VAT'), ('Nigeria', 'nigeria', 7.5, 'VAT'), ('Kenya', 'kenya', 16, 'VAT'), ('Morocco', 'morocco', 20, 'VAT'), ('Bangladesh', 'bangladesh', 15, 'VAT'), ('Sri Lanka', 'sri-lanka', 18, 'VAT'), ('Nepal', 'nepal', 13, 'VAT'),
       ('China', 'china', 13, 'VAT'), ('Thailand', 'thailand', 7, 'VAT'), ('Philippines', 'philippines', 12, 'VAT'), ('Mexico', 'mexico', 16, 'VAT'), ('Argentina', 'argentina', 21, 'VAT'), ('Chile', 'chile', 19, 'VAT'), ('Colombia', 'colombia', 19, 'VAT'), ('Peru', 'peru', 18, 'VAT'),
       ('Ukraine', 'ukraine', 20, 'VAT'), ('Iceland', 'iceland', 24, 'VAT'), ('Israel', 'israel', 18, 'VAT'), ('India', 'india', 18, 'GST'), ('Australia', 'australia', 10, 'GST'), ('New Zealand', 'new-zealand', 15, 'GST'), ('Singapore', 'singapore', 9, 'GST'), ('Canada', 'canada', 5, 'GST'),
       ('Japan', 'japan', 10, 'Consumption Tax'), ('South Korea', 'south-korea', 10, 'VAT'), ('Indonesia', 'indonesia', 11, 'VAT'), ('Vietnam', 'vietnam', 10, 'VAT')]
for co, sl, r, tx in VAT:
    t2 = tx.lower().replace(' ', '-')
    TOOLS.append(K(f'{sl}-{t2}-calculator', f'{co} {tx} Calculator', 'finance', f'Add or remove {tx} at the {co} standard rate of {r}% — or any rate you type — and see the net price, the tax and the gross price.',
      [I('a', 'Amount', 100), S('m', 'The Amount Is', [['ex', f'Without {tx} (Add Tax)'], ['in', f'With {tx} (Remove Tax)']]), I('r', f'{tx} Rate', r, unit='%')],
      "const f=x=>NT.fmt(x,2);v=>{if(isNaN(v.a)||isNaN(v.r))return[];const k=v.r/100,net=v.m==='ex'?v.a:v.a/(1+k),tax=net*k;return[['Price Including " + tx + "',f(net+tax)],['" + tx + " Amount',f(tax)],['Price Excluding " + tx + "',f(net)]]}",
      f'Add {tx}: gross = net × (1 + rate ÷ 100).  Remove {tx}: net = gross ÷ (1 + rate ÷ 100)', f'{co.lower()} {tx.lower()} calculator {r}% add remove {tx.lower()} {sl} tax calculator inclusive exclusive',
      f'The standard {tx} rate in {co} was {r}% when this page was last reviewed. Reduced rates apply to some goods and services, and rates change, so check the current figure with the tax authority before you invoice. You can type any rate in the box.',
      [(f'What Is The Standard {tx} Rate In {co}?', f'{r}% at the time this page was last reviewed. Reduced or zero rates apply to some items.'), (f'How Do I Remove {tx} From A Price?', f'Divide the gross price by 1 + rate ÷ 100. Do not simply subtract {r}% — that gives the wrong answer.')], 6, rel=['vat-calculator', 'sales-tax-calculator', 'gst-calculator']))

# ---------------- 4. countdowns to yearly events ----------------
EV = [('Christmas', 'christmas', 'f:12:25'), ('Christmas Eve', 'christmas-eve', 'f:12:24'), ('New Year', 'new-year', 'f:1:1'), ('New Year’s Eve', 'new-years-eve', 'f:12:31'), ('Valentine’s Day', 'valentines-day', 'f:2:14'), ('Halloween', 'halloween', 'f:10:31'),
      ('St Patrick’s Day', 'st-patricks-day', 'f:3:17'), ('April Fools’ Day', 'april-fools-day', 'f:4:1'), ('Earth Day', 'earth-day', 'f:4:22'), ('International Women’s Day', 'womens-day', 'f:3:8'), ('US Independence Day', 'independence-day', 'f:7:4'), ('Canada Day', 'canada-day', 'f:7:1'),
      ('Australia Day', 'australia-day', 'f:1:26'), ('Bastille Day', 'bastille-day', 'f:7:14'), ('Bonfire Night', 'bonfire-night', 'f:11:5'), ('Veterans Day', 'veterans-day', 'f:11:11'), ('Juneteenth', 'juneteenth', 'f:6:19'), ('Boxing Day', 'boxing-day', 'f:12:26'),
      ('Pi Day', 'pi-day', 'f:3:14'), ('Star Wars Day', 'star-wars-day', 'f:5:4'), ('World Environment Day', 'world-environment-day', 'f:6:5'), ('World Teachers’ Day', 'world-teachers-day', 'f:10:5'), ('Human Rights Day', 'human-rights-day', 'f:12:10'), ('International Yoga Day', 'yoga-day', 'f:6:21'),
      ('Thanksgiving', 'thanksgiving', 'n:11:4:4'), ('Black Friday', 'black-friday', 'n:11:4:4:1'), ('Cyber Monday', 'cyber-monday', 'n:11:4:4:4'), ('Mother’s Day (US)', 'mothers-day', 'n:5:0:2'), ('Father’s Day (US)', 'fathers-day', 'n:6:0:3'), ('Labor Day (US)', 'labor-day', 'n:9:1:1'),
      ('Martin Luther King Jr. Day', 'mlk-day', 'n:1:1:3'), ('Memorial Day', 'memorial-day', 'l:5:1'), ('Easter', 'easter', 'e'), ('Good Friday', 'good-friday', 'e:-2'), ('Summer', 'summer', 'f:6:21'), ('Winter', 'winter', 'f:12:21'), ('Spring', 'spring', 'f:3:20'), ('Autumn', 'autumn', 'f:9:22')]
EJS = r"""const P=NT,R='__R__'.split(':'),N='__N__';const easter=y=>{const a=y%19,b=Math.floor(y/100),c=y%100,d=Math.floor(b/4),e=b%4,f=Math.floor((b+8)/25),g=Math.floor((b-f+1)/3),h=(19*a+b-d-g+15)%30,i=Math.floor(c/4),k=c%4,l=(32+2*e+2*i-h-k)%7,m=Math.floor((a+11*h+22*l)/451),mo=Math.floor((h+l-7*m+114)/31),da=(h+l-7*m+114)%31+1;return new Date(y,mo-1,da)};const on=y=>{if(R[0]==='f')return new Date(y,R[1]-1,+R[2]);if(R[0]==='n'){const d=new Date(y,R[1]-1,1),s=(+R[2]-d.getDay()+7)%7;return new Date(y,R[1]-1,1+s+(R[3]-1)*7+(+R[4]||0))}if(R[0]==='l'){const d=new Date(y,+R[1],0);d.setDate(d.getDate()-((d.getDay()-R[2]+7)%7));return d}const d=easter(y);d.setDate(d.getDate()+(+R[1]||0));return d};const next=()=>{const n=new Date(),t=new Date(n.getFullYear(),n.getMonth(),n.getDate());let d=on(n.getFullYear());if(d<t)d=on(n.getFullYear()+1);return d};P.$('#box').innerHTML=`<p class="lbl">Countdown To ${N}</p><p class="big num" id="dd" style="font:800 clamp(40px,9vw,84px) system-ui;letter-spacing:-.03em;margin:4px 0"></p><p id="on" style="font-size:18px;font-weight:600"></p><div class="stat-row" style="margin-top:18px" id="st"></div><div class="row" style="margin-top:16px"><button class="btn sm" id="cp">Copy Countdown</button></div>`;const tick=()=>{const d=next(),n=new Date(),ms=d-n,days=Math.ceil(ms/864e5),today=ms<=0&&ms>-864e5;P.$('#dd').textContent=today?'Today!':days+(days===1?' Day':' Days');P.$('#on').textContent=N+' is on '+d.toLocaleDateString('en-GB',{weekday:'long',day:'numeric',month:'long',year:'numeric'});const s=Math.max(0,Math.floor(ms/1000));P.$('#st').innerHTML=[['Weeks',Math.floor(days/7)+' w '+days%7+' d'],['Hours',Math.floor(s/3600).toLocaleString('en-US')],['Minutes',Math.floor(s/60).toLocaleString('en-US')],['Seconds',s.toLocaleString('en-US')],['Sleeps',Math.max(0,days)]].map(([l,v])=>`<div class="stat"><b class="num" style="font-size:18px">${v}</b><span>${l}</span></div>`).join('')};tick();setInterval(tick,1000);P.$('#cp').onclick=()=>P.copy(P.$('#dd').textContent+' until '+N+' — '+P.$('#on').textContent);"""
for n, sl, r in EV:
    plain = n.replace('’', "'")
    TOOLS.append(X(f'days-until-{sl}', f'Days Until {n}', 'date', f'Live countdown to {n}: how many days, weeks, hours and seconds are left, and which weekday it falls on.', ONE,
      EJS.replace('__R__', r).replace('__N__', plain.replace("'", '\\u2019')),
      [f'This page counts down to the next {n} from your own local time, second by second. It shows the days remaining, the same gap in weeks, hours, minutes and seconds, and the exact date and weekday.',
       'Once the day has passed, the countdown automatically moves on to next year, so you can bookmark the page and come back to it.'],
      ['Open the page: the countdown starts at once.', 'Read the days left and the date it falls on.', 'Copy the countdown to share it.'],
      [(f'How Many Days Until {n}?', 'The live number at the top of this page is counted from your current local time.'), (f'What Day Of The Week Is {n} This Year?', 'The full date and weekday are shown directly under the countdown.')],
      10 if sl in ('christmas', 'new-year', 'halloween', 'easter', 'thanksgiving') else 4, f'days until {plain.lower()} how many days until {plain.lower()} countdown {sl} how long until {plain.lower()} sleeps', rel=['countdown-timer', 'date-difference-calculator', 'birthday-countdown']))
