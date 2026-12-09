"""Batch 24: instant-answer pages for the exact things people type into search — a specific value converted, a time from now,
a ready timer, a number fact. Each page shows the answer at once and stays a working calculator for any other value."""
import math
from tools._h import I, S, X
from tools.more_v import K

ONE = '<div class="pane" style="grid-column:1/-1" id="box"></div>'
TOOLS = []
def add(t, pop=3):
    t['nog'] = 1; t['pop'] = pop; TOOLS.append(t)
def n2(x, d=2):
    s = f'{x:,.{d}f}'
    return s.rstrip('0').rstrip('.') if '.' in s else s
def sl(v): return str(v).replace('-', 'minus-').replace('.', '-')

# ---------------- 1. one value, converted ----------------
def conv(vals, a, b, A, B, f, slug, name, cat='units', extra='', rel=(), d=2, kwx=''):
    """f: python function; JS mirrors it through `js`"""
    for v in vals:
        r = f[0](v)
        add(K(slug.format(v=sl(v)), name.format(v=n2(v, 2).replace('-', 'Minus ')), cat,
              f'{n2(v)} {a} is {n2(r, d)} {b}.{extra.format(v=n2(v), r=n2(r, d))} Change the number to convert any other value instantly.',
              [I('v', A, v)],
              f"v=>{{if(isNaN(v.v))return[];const r={f[1]};return[['{B}',NT.fmt(r,{d})],['Answer',NT.fmt(v.v,4)+' {a} = '+NT.fmt(r,{d})+' {b}'],['Half Of That',NT.fmt(r/2,{d})+' {b}'],['Double',NT.fmt(r*2,{d})+' {b}']]}}",
              f[2], f'{n2(v)} {a} to {b} {n2(v)} {a} in {b} how many {b} is {n2(v)} {a} convert {kwx}',
              f'{n2(v)} {a} equals {n2(r, d)} {b}. {f[3]}',
              [(f'How Many {B} Is {n2(v)} {A}?', f'{n2(v)} {a} is {n2(r, d)} {b}.'), ('How Do I Convert Another Value?', 'Type any number in the box above. The answer updates as you type.')], 3, rel=list(rel)))

rng = lambda a, b, s=1: list(range(a, b + 1, s))
conv(rng(1, 10) + rng(15, 35, 5) + rng(40, 120), 'kg', 'lbs', 'Kilograms', 'Pounds', (lambda v: v * 2.2046226218, 'v.v*2.2046226218', 'lbs = kg × 2.20462', 'One kilogram is 2.20462 pounds, so multiply the kilograms by 2.20462.'), '{v}-kg-to-lbs', '{v} Kg To Lbs', rel=['kg-to-lbs', 'lbs-to-kg', 'weight-converter'])
conv([1, 2, 5, 10, 20, 30, 40, 50, 60, 70, 80, 90] + rng(100, 250, 5) + [300, 350, 400], 'lbs', 'kg', 'Pounds', 'Kilograms', (lambda v: v * 0.45359237, 'v.v*0.45359237', 'kg = lbs × 0.45359237', 'One pound is exactly 0.45359237 kilograms, so multiply the pounds by 0.4536.'), '{v}-lbs-to-kg', '{v} Lbs To Kg', rel=['lbs-to-kg', 'kg-to-lbs', 'weight-converter'])
conv(rng(1, 50) + rng(55, 100, 5) + [120, 150, 180, 200], 'cm', 'inches', 'Centimeters', 'Inches', (lambda v: v / 2.54, 'v.v/2.54', 'inches = cm ÷ 2.54', 'One inch is exactly 2.54 centimetres, so divide the centimetres by 2.54.'), '{v}-cm-to-inches', '{v} Cm To Inches', rel=['cm-to-inches', 'inches-to-cm', 'length-converter'])
conv(rng(1, 40) + rng(42, 80, 2) + [90, 100], 'inches', 'cm', 'Inches', 'Centimeters', (lambda v: v * 2.54, 'v.v*2.54', 'cm = inches × 2.54', 'One inch is exactly 2.54 centimetres, so multiply the inches by 2.54.'), '{v}-inches-to-cm', '{v} Inches To Cm', rel=['inches-to-cm', 'cm-to-inches', 'length-converter'])
conv([-40, -30, -20, -18, -15, -10, -5] + rng(0, 45) + [50, 60, 70, 80, 90, 100, 120, 150, 160, 170, 180, 190, 200, 210, 220, 230, 250], '°C', '°F', 'Celsius', 'Fahrenheit', (lambda v: v * 9 / 5 + 32, 'v.v*9/5+32', '°F = °C × 9/5 + 32', 'Multiply the Celsius figure by 1.8 and add 32.'), '{v}-c-to-f', '{v} °C To °F', d=1, rel=['celsius-to-fahrenheit', 'fahrenheit-to-celsius', 'temperature-converter'], kwx='celsius to fahrenheit')
conv([-40, -20, -10, 0, 10, 20, 30, 32, 35, 40, 45, 50, 55, 60, 65, 68, 70, 72, 75, 78, 80, 85, 90, 95] + rng(96, 106) + [110, 120, 150, 175, 200, 212, 225, 250, 275, 300, 325, 350, 375, 400, 425, 450, 475, 500], '°F', '°C', 'Fahrenheit', 'Celsius', (lambda v: (v - 32) * 5 / 9, '(v.v-32)*5/9', '°C = (°F − 32) × 5/9', 'Subtract 32 from the Fahrenheit figure, then multiply by 5/9.'), '{v}-f-to-c', '{v} °F To °C', d=1, rel=['fahrenheit-to-celsius', 'celsius-to-fahrenheit', 'temperature-converter'], kwx='fahrenheit to celsius')
conv(rng(1, 30) + [13.1, 26.2, 40, 50, 60, 70, 80, 90, 100, 150, 200, 300, 500, 1000], 'miles', 'km', 'Miles', 'Kilometers', (lambda v: v * 1.609344, 'v.v*1.609344', 'km = miles × 1.609344', 'One mile is exactly 1.609344 kilometres.'), '{v}-miles-to-km', '{v} Miles To Km', rel=['miles-to-km', 'km-to-miles', 'length-converter'])
conv(rng(1, 30) + [40, 42, 50, 60, 80, 100, 120, 150, 200, 300, 400, 500, 1000], 'km', 'miles', 'Kilometers', 'Miles', (lambda v: v / 1.609344, 'v.v/1.609344', 'miles = km ÷ 1.609344', 'One kilometre is 0.621371 miles.'), '{v}-km-to-miles', '{v} Km To Miles', rel=['km-to-miles', 'miles-to-km', 'length-converter'])
conv(rng(1, 32), 'oz', 'grams', 'Ounces', 'Grams', (lambda v: v * 28.349523125, 'v.v*28.349523125', 'grams = oz × 28.3495', 'One ounce is 28.3495 grams.'), '{v}-oz-to-grams', '{v} Oz To Grams', d=1, rel=['oz-to-grams', 'grams-to-oz', 'weight-converter'])
conv([10, 20, 25, 30, 50, 75, 100, 125, 150, 200, 250, 300, 400, 500, 750, 1000], 'grams', 'oz', 'Grams', 'Ounces', (lambda v: v / 28.349523125, 'v.v/28.349523125', 'oz = grams ÷ 28.3495', 'One ounce is 28.3495 grams, so divide the grams by 28.35.'), '{v}-grams-to-oz', '{v} Grams To Oz', rel=['grams-to-oz', 'oz-to-grams', 'weight-converter'])
conv([30, 50, 60, 100, 120, 150, 180, 200, 240, 250, 300, 330, 350, 355, 400, 473, 500, 600, 700, 750, 1000, 1500, 2000], 'ml', 'fl oz', 'Milliliters', 'Fluid Ounces (US)', (lambda v: v / 29.5735295625, 'v.v/29.5735295625', 'fl oz = ml ÷ 29.5735', 'One US fluid ounce is 29.5735 millilitres.'), '{v}-ml-to-oz', '{v} Ml To Oz', rel=['ml-to-fl-oz', 'fl-oz-to-ml', 'volume-converter'])
conv(rng(1, 16) + [20, 24, 32, 40, 64], 'fl oz', 'ml', 'Fluid Ounces (US)', 'Milliliters', (lambda v: v * 29.5735295625, 'v.v*29.5735295625', 'ml = fl oz × 29.5735', 'One US fluid ounce is 29.5735 millilitres.'), '{v}-oz-to-ml', '{v} Oz To Ml', d=1, rel=['fl-oz-to-ml', 'ml-to-fl-oz', 'volume-converter'])
conv(rng(1, 30) + [40, 50, 100, 200, 400, 800], 'meters', 'feet', 'Meters', 'Feet', (lambda v: v / 0.3048, 'v.v/0.3048', 'feet = meters ÷ 0.3048', 'One foot is exactly 0.3048 metres.'), '{v}-meters-to-feet', '{v} Meters To Feet', rel=['meters-to-feet', 'feet-to-meters', 'length-converter'])
conv(rng(1, 30) + [40, 50, 100, 200, 500, 1000], 'feet', 'meters', 'Feet', 'Meters', (lambda v: v * 0.3048, 'v.v*0.3048', 'meters = feet × 0.3048', 'One foot is exactly 0.3048 metres.'), '{v}-feet-to-meters', '{v} Feet To Meters', rel=['feet-to-meters', 'meters-to-feet', 'length-converter'])
conv(rng(6, 20), 'stone', 'kg', 'Stone', 'Kilograms', (lambda v: v * 6.35029318, 'v.v*6.35029318', 'kg = stone × 6.35029', 'One stone is 14 pounds, or 6.35029 kilograms.'), '{v}-stone-to-kg', '{v} Stone In Kg', rel=['stone-to-kg', 'kg-to-stone', 'weight-converter'])
conv(rng(6, 20), 'stone', 'lbs', 'Stone', 'Pounds', (lambda v: v * 14, 'v.v*14', 'lbs = stone × 14', 'One stone is exactly 14 pounds.'), '{v}-stone-to-lbs', '{v} Stone In Pounds', rel=['stone-to-lbs', 'lbs-to-stone', 'weight-converter'])

# height: cm -> feet and inches, and back
for v in [100, 110, 120, 130] + rng(140, 200) + [205, 210]:
    tin = v / 2.54; ft = int(tin // 12); inch = tin - ft * 12
    add(K(f'{v}-cm-in-feet', f'{v} Cm In Feet And Inches', 'units', f'{v} cm is {ft} feet {n2(inch, 1)} inches ({ft}′ {n2(inch, 1)}″), or {n2(tin)} inches in total. Change the number to convert any other height.',
          [I('v', 'Height In Centimeters', v)],
          "v=>{if(isNaN(v.v))return[];const t=v.v/2.54,f=Math.floor(t/12),i=t-f*12;return[['Feet And Inches',f+'′ '+NT.fmt(i,1)+'″'],['In Words',f+' feet '+NT.fmt(i,1)+' inches'],['Total Inches',NT.fmt(t,2)],['Feet (Decimal)',NT.fmt(t/12,3)],['Meters',NT.fmt(v.v/100,2)]]}",
          'inches = cm ÷ 2.54, then feet = whole inches ÷ 12 and the remainder is the inches', f'{v} cm in feet {v} cm to feet and inches {v} cm height in feet how tall is {v} cm',
          f'{v} centimetres is {ft} feet {n2(inch, 1)} inches. Divide the centimetres by 2.54 to get inches, then split the inches into feet (12 inches each) and the remainder.',
          [(f'How Tall Is {v} Cm In Feet?', f'{v} cm is {ft} feet {n2(inch, 1)} inches.'), ('How Do I Convert Another Height?', 'Type any height in centimetres in the box above.')], 3, rel=['cm-to-feet', 'height-converter', 'cm-to-inches']), 5 if 150 <= v <= 190 else 3)
for ft in range(4, 7):
    for inch in range(0, 12):
        if (ft, inch) < (4, 8) or (ft, inch) > (6, 8): continue
        cm = (ft * 12 + inch) * 2.54
        add(K(f'{ft}-feet-{inch}-in-cm', f'{ft} Feet {inch} Inches In Cm', 'units', f'{ft} feet {inch} inches ({ft}′ {inch}″) is {n2(cm)} cm, or {n2(cm / 100)} metres. Change the numbers to convert any other height.',
              [I('f', 'Feet', ft), I('i', 'Inches', inch)],
              "v=>{if(isNaN(v.f)||isNaN(v.i))return[];const c=(v.f*12+v.i)*2.54;return[['Centimeters',NT.fmt(c,2)],['Meters',NT.fmt(c/100,3)],['Total Inches',NT.fmt(v.f*12+v.i,1)]]}",
              'cm = (feet × 12 + inches) × 2.54', f'{ft} feet {inch} inches in cm {ft}ft {inch}in to cm {ft} {inch} in cm height {ft} foot {inch} in centimeters',
              f'{ft} feet {inch} inches is {ft * 12 + inch} inches in total. Multiply by 2.54 to get {n2(cm)} centimetres.',
              [(f'How Tall Is {ft} Feet {inch} Inches In Cm?', f'{ft}′ {inch}″ is {n2(cm)} cm.')], 3, rel=['feet-to-cm', 'height-converter', 'cm-to-feet']), 5)

# ---------------- 2. time from now / ago ----------------
TJ = "const D=(ms)=>{const d=new Date(Date.now()+ms);return[['Date',d.toLocaleDateString('en-GB',{weekday:'long',day:'numeric',month:'long',year:'numeric'})],['Time',d.toLocaleTimeString('en-US',{hour:'numeric',minute:'2-digit'})],['ISO Date',d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0')],['Day Of The Year',Math.ceil((d-new Date(d.getFullYear(),0,0))/864e5)],['Now',new Date().toLocaleString('en-GB',{dateStyle:'medium',timeStyle:'short'})]]};const M=(n)=>{const d=new Date();d.setMonth(d.getMonth()+n);return d-Date.now()};"
def tnow(vals, unit, U, ms, name, slug, ago=False, pop=3):
    for v in vals:
        nm = name.format(v=v, s='' if v == 1 else 's'); sgn = '-' if ago else ''
        expr = f'M({sgn}v.v)' if ms == 'M' else f'{sgn}v.v*{ms}'
        add(K(slug.format(v=v, s='' if v == 1 else 's'), nm, 'date', f'See the exact date and time {v} {unit}{"" if v == 1 else "s"} {"ago" if ago else "from now"}, counted from this moment on your own clock. Change the number for any other span.',
              [I('v', U, v)], TJ + f"v=>{{if(isNaN(v.v))return[];return D({expr})}}",
              f'result = the current date and time {"−" if ago else "+"} the number of {unit}s', f'{v} {unit}s {"ago" if ago else "from now"} {v} {unit}s {"ago" if ago else "from today"} what is {v} {unit}s {"ago" if ago else "from now"} date time calculator',
              f'The answer is worked out from the clock on your device, so it is correct for your own time zone and updates every time you open the page.',
              [(f'What Is {nm}?', 'The date and time at the top of this page are calculated from this moment in your local time.'), ('Does This Account For Different Month Lengths?', 'Yes. Days, weeks and months are added on the real calendar, including leap years.')], 3, rel=['date-difference-calculator', 'time-calculator', 'countdown-timer']), pop)
tnow([5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 55, 60, 75, 90, 100, 120, 150, 180], 'minute', 'Minutes', '6e4', '{v} Minutes From Now', '{v}-minutes-from-now')
tnow(rng(1, 48) + [72], 'hour', 'Hours', '36e5', '{v} Hour{s} From Now', '{v}-hour{s}-from-now')
tnow(rng(1, 100) + [120, 150, 180, 200, 365], 'day', 'Days', '864e5', '{v} Day{s} From Today', '{v}-day{s}-from-today')
tnow(rng(1, 52), 'week', 'Weeks', '6048e5', '{v} Week{s} From Today', '{v}-week{s}-from-today')
tnow(rng(1, 24), 'month', 'Months', 'M', '{v} Month{s} From Today', '{v}-month{s}-from-today')
tnow(rng(1, 60) + [90, 100, 180, 365], 'day', 'Days', '864e5', '{v} Day{s} Ago', '{v}-day{s}-ago', True)
tnow(rng(1, 24), 'hour', 'Hours', '36e5', '{v} Hour{s} Ago', '{v}-hour{s}-ago', True)

# ---------------- 3. ready-set timers ----------------
TMJ = r"""const P=NT,T0=__S__;let left=T0,run=false,end=0,iv=null;P.$('#box').innerHTML=`<p class="big num" id="t" style="font:800 clamp(56px,14vw,132px) system-ui;letter-spacing:-.04em;text-align:center;margin:6px 0">0:00</p><div style="height:10px;border-radius:99px;background:var(--soft);overflow:hidden"><div id="bar" style="height:100%;width:100%;background:var(--blue)"></div></div><div class="row" style="justify-content:center;margin-top:16px"><button class="btn" id="go">Start</button><button class="btn ghost" id="rs">Reset</button><button class="btn ghost" id="fs">Full Screen</button></div><p class="small mute" id="st" style="text-align:center;margin-top:12px">Press Start. A sound plays when the time is up, and the tab title shows the time left.</p>`;const f=s=>{s=Math.max(0,Math.ceil(s));const h=Math.floor(s/3600),m=Math.floor(s%3600/60),x=s%60;return(h?h+':'+String(m).padStart(2,'0'):m)+':'+String(x).padStart(2,'0')},ttl=document.title;const draw=()=>{P.$('#t').textContent=f(left);P.$('#bar').style.width=(left/T0*100)+'%';document.title=run?f(left)+' – Timer':ttl};const beep=()=>{try{const a=new (window.AudioContext||window.webkitAudioContext)();[0,.35,.7,1.05,1.4].forEach(d=>{const o=a.createOscillator(),g=a.createGain();o.frequency.value=880;o.connect(g);g.connect(a.destination);g.gain.setValueAtTime(.25,a.currentTime+d);g.gain.exponentialRampToValueAtTime(.001,a.currentTime+d+.28);o.start(a.currentTime+d);o.stop(a.currentTime+d+.3)})}catch(e){}};const tick=()=>{left=(end-Date.now())/1000;if(left<=0){left=0;run=false;clearInterval(iv);P.$('#go').textContent='Start';P.$('#st').textContent='Time Is Up!';beep();left=0;draw();left=T0;return}draw()};P.$('#go').onclick=()=>{if(run){run=false;clearInterval(iv);P.$('#go').textContent='Resume'}else{run=true;end=Date.now()+left*1000;iv=setInterval(tick,200);P.$('#go').textContent='Pause';P.$('#st').textContent='Running…'}draw()};P.$('#rs').onclick=()=>{run=false;clearInterval(iv);left=T0;P.$('#go').textContent='Start';P.$('#st').textContent='Press Start. A sound plays when the time is up, and the tab title shows the time left.';draw()};P.$('#fs').onclick=()=>{const e=P.$('#box');(e.requestFullscreen||e.webkitRequestFullscreen||(()=>{})).call(e)};draw();"""
def timer(vals, unit, mult):
    for v in vals:
        nm = f'{v} {unit} Timer'
        add(X(f'{v}-{unit.lower()}-timer', nm, 'date', f'A {v} {unit.lower()} timer that is ready to go: press Start, and a sound plays when the time is up. Free, full screen, no sign-up.', ONE, TMJ.replace('__S__', str(v * mult)),
              [f'This page is a countdown timer already set to {v} {unit.lower()}{"" if v == 1 else "s"}. Press Start and it counts down with a large display and a progress bar, then plays a clear sound at zero.',
               'The time left is also shown in the browser tab, so you can keep working in another tab. Pause, resume or reset at any point, and use full screen for classrooms, workouts, cooking and presentations.'],
              ['Press Start.', 'Pause or reset whenever you need.', 'Listen for the sound when the time is up.'],
              [('Will The Timer Keep Running In Another Tab?', 'Yes. It keeps time from your device clock, so it stays accurate even when the tab is in the background.'), ('Can I Set A Different Time?', 'Use the Countdown Timer for any custom time.')],
              8 if v in (1, 2, 3, 5, 10, 15, 20, 25, 30, 45, 60) and unit == 'Minute' else 3, f'{v} {unit.lower()} timer set timer for {v} {unit.lower()}s {v} min timer countdown online timer with alarm', rel=['countdown-timer', 'stopwatch', 'pomodoro-timer']), 8 if unit == 'Minute' and v in (1, 2, 3, 5, 10, 15, 20, 25, 30, 45, 60) else 3)
timer(rng(1, 60) + rng(65, 120, 5), 'Minute', 60)
timer([5, 10, 15, 20, 30, 45, 60, 90], 'Second', 1)
timer(rng(1, 12), 'Hour', 3600)

# ---------------- 4. number facts ----------------
def roman(n):
    out = ''
    for v, s in ((1000, 'M'), (900, 'CM'), (500, 'D'), (400, 'CD'), (100, 'C'), (90, 'XC'), (50, 'L'), (40, 'XL'), (10, 'X'), (9, 'IX'), (5, 'V'), (4, 'IV'), (1, 'I')):
        while n >= v: out += s; n -= v
    return out
RJ = "const R=n=>{let o='';[[1000,'M'],[900,'CM'],[500,'D'],[400,'CD'],[100,'C'],[90,'XC'],[50,'L'],[40,'XL'],[10,'X'],[9,'IX'],[5,'V'],[4,'IV'],[1,'I']].forEach(([v,s])=>{while(n>=v){o+=s;n-=v}});return o};"
for v in rng(1, 100) + [150, 200, 250, 300, 400, 500, 600, 700, 800, 900, 1000, 1500] + rng(1950, 2030):
    r = roman(v)
    add(K(f'{v}-in-roman-numerals', f'{v} In Roman Numerals', 'calc', f'{v} in Roman numerals is {r}. See how it is built, and convert any other number from 1 to 3,999.',
          [I('v', 'Number (1 To 3,999)', v)], RJ + "v=>{const n=Math.round(v.v);if(!(n>=1&&n<=3999))return[['Roman Numeral','Enter 1 To 3,999']];return[['Roman Numeral',R(n)],['Previous',n>1?R(n-1):'—'],['Next',n<3999?R(n+1):'—']]}",
          'Write the largest symbol that fits, subtract it, and repeat: M 1000, CM 900, D 500, CD 400, C 100, XC 90, L 50, XL 40, X 10, IX 9, V 5, IV 4, I 1', f'{v} in roman numerals {v} roman numeral how to write {v} in roman numbers {r}',
          f'{v} is written {r}. Roman numerals are built from the largest value down, and a smaller symbol placed before a larger one is subtracted, as in IV for 4 and IX for 9.',
          [(f'How Do You Write {v} In Roman Numerals?', f'{v} is {r}.')], 3, rel=['roman-numeral-converter', 'number-to-words-converter']))
for v in rng(1, 50):
    add(K(f'{v}-times-table', f'{v} Times Table', 'calc', f'The {v} times table up to {v} × 20, ready to read, copy or print: {v} × 1 = {v}, {v} × 2 = {v * 2}, {v} × 3 = {v * 3} and so on.',
          [I('v', 'Table Of', v), I('n', 'Up To', 20)], "v=>{if(isNaN(v.v))return[];const o=[];for(let i=1;i<=Math.min(100,Math.max(1,v.n||12));i++)o.push([v.v+' × '+i,NT.fmt(v.v*i,4)]);return o}",
          f'{v} × n for n = 1, 2, 3 …', f'{v} times table {v} multiplication table table of {v} {v} times tables up to 20 multiplication chart',
          f'Each line adds {v} to the one before, so the table is also a way of counting in steps of {v}. Change the two boxes to see any other table or go further than 20.',
          [(f'What Is {v} × 12?', f'{v} × 12 = {v * 12}.'), (f'What Is {v} × {v}?', f'{v} × {v} = {v * v}.')], 3, rel=['multiplication-table-generator', 'scientific-calculator']))
def simp(n):
    a = 1; b = n; k = 2
    while k * k <= b:
        while b % (k * k) == 0: a *= k; b //= k * k
        k += 1
    return a, b
for v in rng(1, 150):
    a, b = simp(v); r = math.sqrt(v); ex = (str(a) if b == 1 else (f'√{b}' if a == 1 else f'{a}√{b}'))
    add(K(f'square-root-of-{v}', f'Square Root Of {v}', 'calc', f'The square root of {v} is {n2(r, 6)}' + (f', a whole number, because {v} is a perfect square.' if b == 1 else f'. In simplest radical form it is {ex}.') + ' Find the square root of any other number.',
          [I('v', 'Number', v)], "v=>{if(isNaN(v.v)||v.v<0)return[['Square Root','Enter A Number From 0 Up']];let a=1,b=Math.round(v.v),k=2;if(b===v.v&&b>0){while(k*k<=b){while(b%(k*k)===0){a*=k;b/=k*k}k++}}const r=Math.sqrt(v.v);return[['Square Root',NT.fmt(r,8)],['Simplest Radical Form',Number.isInteger(v.v)&&v.v>0?(b===1?String(a):(a===1?'√'+b:a+'√'+b)):'—'],['Perfect Square?',Number.isInteger(r)?'Yes':'No'],['Squared Back',NT.fmt(r*r,6)]]}",
          '√n is the number that gives n when multiplied by itself', f'square root of {v} sqrt {v} what is the square root of {v} root {v} simplified radical {v}',
          f'√{v} = {n2(r, 6)}. ' + (f'{v} is a perfect square: {a} × {a} = {v}.' if b == 1 else f'To simplify, take out the largest square factor: √{v} = {ex}.' if a > 1 else f'{v} has no square factor, so √{v} is already in its simplest form.'),
          [(f'What Is The Square Root Of {v}?', f'It is {n2(r, 6)}.'), (f'Is {v} A Perfect Square?', 'Yes.' if b == 1 else 'No.')], 3, rel=['square-root-calculator', 'scientific-calculator', 'exponent-calculator']))
def facs(n): return [d for d in range(1, n + 1) if n % d == 0]
def pf(n):
    out = []; k = 2
    while k * k <= n:
        while n % k == 0: out.append(k); n //= k
        k += 1
    if n > 1: out.append(n)
    return out
for v in rng(2, 200):
    F = facs(v); P = pf(v); prime = len(F) == 2
    add(K(f'factors-of-{v}', f'Factors Of {v}', 'calc', (f'{v} is a prime number, so its only factors are 1 and {v}.' if prime else f'The factors of {v} are {", ".join(map(str, F))}. Its prime factorisation is {" × ".join(map(str, P))}.') + (' Find the factors of any other number.' if len(F) < 14 else ''),
          [I('v', 'Whole Number', v)], "v=>{const n=Math.round(v.v);if(!(n>=1&&n<=1e9))return[['Factors','Enter A Whole Number From 1']];const a=[],b=[];for(let d=1;d*d<=n;d++)if(n%d===0){a.push(d);if(d*d!==n)b.unshift(n/d)}const F=a.concat(b);let m=n,k=2;const p=[];while(k*k<=m){while(m%k===0){p.push(k);m/=k}k++}if(m>1)p.push(m);return[['Factors',F.join(', ')],['Number Of Factors',F.length],['Factor Pairs',a.map(d=>d+' × '+n/d).join(', ')],['Prime Factorisation',p.join(' × ')||'—'],['Prime Number?',F.length===2?'Yes':'No'],['Sum Of Factors',NT.fmt(F.reduce((x,y)=>x+y,0),0)]]}",
          'A factor of n is a whole number that divides n with no remainder', f'factors of {v} what are the factors of {v} prime factorization of {v} is {v} a prime number factor pairs of {v}',
          f'{v} has {len(F)} factors. ' + (f'Because it can only be divided by 1 and itself, {v} is prime.' if prime else f'Factor pairs multiply to give {v}: ' + ', '.join(f'{d} × {v // d}' for d in F if d * d <= v) + '.'),
          [(f'Is {v} A Prime Number?', 'Yes.' if prime else f'No. {v} = {" × ".join(map(str, P))}.'), (f'How Many Factors Does {v} Have?', f'{len(F)}.')], 3, rel=['prime-factorization-calculator', 'gcd-lcm-calculator', 'prime-number-checker']))

# ---------------- 5. age, pay and percentages ----------------
for y in rng(1940, 2022):
    add(K(f'born-in-{y}-how-old', f'Born In {y}: How Old Am I?', 'date', f'If you were born in {y}, see your exact age today, your age on your next birthday and the year you turn 18, 21, 50 and 65.',
          [I('y', 'Year Of Birth', y), S('b', 'Birthday This Year', [['y', 'Already Passed'], ['n', 'Not Yet']])],
          "v=>{const Y=new Date().getFullYear(),a=Y-v.y-(v.b==='n'?1:0);if(isNaN(v.y)||v.y>Y)return[];return[['Age Now',a+' years'],['Age At The End Of '+Y,(Y-v.y)+' years'],['Turns 18 In',v.y+18],['Turns 21 In',v.y+21],['Turns 50 In',v.y+50],['Turns 65 In',v.y+65],['Roughly In Days',NT.fmt(a*365.25,0)]]}",
          'age = current year − birth year, minus 1 if the birthday has not happened yet this year', f'born in {y} how old am i age if born in {y} {y} to now how many years how old is someone born in {y}',
          f'Someone born in {y} is one of two ages in any given year, depending on whether their birthday has passed. Choose the option above for the exact figure.',
          [(f'How Old Is Someone Born In {y}?', f'Subtract {y} from the current year, and take off one more if the birthday has not come round yet. The live answer is at the top of the page.')], 3, rel=['age-calculator', 'date-difference-calculator', 'birthday-countdown']))
for v in [7.25] + rng(8, 60) + rng(65, 100, 5):
    add(K(f'{sl(v)}-dollars-an-hour-is-how-much-a-year', f'${n2(v)} An Hour Is How Much A Year?', 'finance', f'${n2(v)} an hour is ${n2(v * 2080, 0)} a year before tax at 40 hours a week, about ${n2(v * 2080 / 12, 0)} a month and ${n2(v * 40, 0)} a week. Change the hours to match your job.',
          [I('v', 'Hourly Pay', v, unit='$'), I('h', 'Hours Per Week', 40), I('w', 'Weeks Worked Per Year', 52)],
          "v=>{if(isNaN(v.v))return[];const y=v.v*v.h*v.w,f=x=>'$'+NT.fmt(x,2);return[['Per Year',f(y)],['Per Month',f(y/12)],['Every Two Weeks',f(y/26)],['Per Week',f(v.v*v.h)],['Per Day (8 Hours)',f(v.v*8)]]}",
          'yearly pay = hourly rate × hours per week × weeks per year', f'{n2(v)} an hour is how much a year ${n2(v)} per hour annual salary {n2(v)} dollars an hour yearly monthly biweekly',
          f'At 40 hours a week for 52 weeks there are 2,080 paid hours in a year, so ${n2(v)} × 2,080 = ${n2(v * 2080, 0)}. These figures are before tax and deductions.',
          [(f'How Much Is ${n2(v)} An Hour Per Month?', f'About ${n2(v * 2080 / 12, 0)} before tax at 40 hours a week.')], 3, rel=['hourly-to-salary-calculator', 'salary-to-hourly-calculator', 'take-home-salary-calculator']))
for v in rng(20000, 150000, 5000) + [175000, 200000, 250000]:
    add(K(f'{v}-a-year-is-how-much-an-hour', f'${v:,} A Year Is How Much An Hour?', 'finance', f'${v:,} a year is ${n2(v / 2080)} an hour before tax at 40 hours a week, about ${n2(v / 12, 0)} a month and ${n2(v / 52, 0)} a week. Change the hours to match your job.',
          [I('v', 'Yearly Salary', v, unit='$'), I('h', 'Hours Per Week', 40), I('w', 'Weeks Worked Per Year', 52)],
          "v=>{if(isNaN(v.v)||!v.h||!v.w)return[];const f=x=>'$'+NT.fmt(x,2);return[['Per Hour',f(v.v/(v.h*v.w))],['Per Month',f(v.v/12)],['Every Two Weeks',f(v.v/26)],['Per Week',f(v.v/v.w)],['Per Day (8 Hours)',f(v.v/(v.h*v.w)*8)]]}",
          'hourly pay = yearly salary ÷ (hours per week × weeks per year)', f'{v} a year is how much an hour ${v:,} salary hourly rate {v // 1000}k a year per hour monthly biweekly',
          f'A full-time year is 2,080 paid hours (40 × 52), so ${v:,} ÷ 2,080 = ${n2(v / 2080)} an hour. These figures are before tax and deductions.',
          [(f'How Much Is ${v:,} A Year Per Month?', f'About ${n2(v / 12, 0)} before tax.')], 3, rel=['salary-to-hourly-calculator', 'hourly-to-salary-calculator', 'take-home-salary-calculator']))
for p in [5, 10, 15, 20, 25, 30, 40, 50, 60, 70, 75, 80, 90]:
    for n in [20, 25, 30, 40, 50, 60, 75, 80, 100, 120, 150, 200, 250, 300, 400, 500, 1000]:
        r = p * n / 100
        add(K(f'{p}-percent-of-{n}', f'What Is {p}% Of {n}?', 'calc', f'{p}% of {n} is {n2(r)}. See the working, what is left after taking {p}% off, and work out any other percentage instantly.',
              [I('p', 'Percent', p, unit='%'), I('n', 'Of', n)],
              "v=>{if(isNaN(v.p)||isNaN(v.n))return[];const r=v.p*v.n/100;return[['Answer',NT.fmt(r,4)],['Working',NT.fmt(v.p,4)+' ÷ 100 × '+NT.fmt(v.n,4)+' = '+NT.fmt(r,4)],[NT.fmt(v.n,4)+' Minus '+NT.fmt(v.p,4)+'%',NT.fmt(v.n-r,4)],[NT.fmt(v.n,4)+' Plus '+NT.fmt(v.p,4)+'%',NT.fmt(v.n+r,4)]]}",
              'part = percent ÷ 100 × whole', f'{p} percent of {n} what is {p}% of {n} {p}% off {n} {p} of {n} percentage',
              f'To find {p}% of {n}, turn the percentage into a decimal ({p / 100:g}) and multiply: {p / 100:g} × {n} = {n2(r)}. Taking {p}% off {n} leaves {n2(n - r)}.',
              [(f'What Is {p}% Off {n}?', f'{n} − {n2(r)} = {n2(n - r)}.')], 3, rel=['percentage-calculator', 'discount-calculator', 'percentage-increase-calculator']))
