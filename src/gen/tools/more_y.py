"""Batch 17: currency pairs, time-zone pairs, image format pairs, number-base pairs, colour converters and text / cipher tools."""
from tools._h import I, S, T, X
from tools.more_v import K
from tools.image import IM, STEPS

TOOLS = []
ONE = '<div class="pane" style="grid-column:1/-1" id="box"></div>'

# ---------------- currency pairs (live daily rates) ----------------
CUR = {'USD': 'US Dollar', 'PKR': 'Pakistani Rupee', 'AED': 'UAE Dirham', 'SAR': 'Saudi Riyal', 'GBP': 'British Pound', 'EUR': 'Euro', 'INR': 'Indian Rupee', 'CAD': 'Canadian Dollar',
       'AUD': 'Australian Dollar', 'QAR': 'Qatari Riyal', 'KWD': 'Kuwaiti Dinar', 'OMR': 'Omani Rial', 'BHD': 'Bahraini Dinar', 'MYR': 'Malaysian Ringgit', 'CNY': 'Chinese Yuan',
       'TRY': 'Turkish Lira', 'JPY': 'Japanese Yen', 'BDT': 'Bangladeshi Taka', 'NGN': 'Nigerian Naira', 'PHP': 'Philippine Peso', 'MXN': 'Mexican Peso', 'BRL': 'Brazilian Real',
       'IDR': 'Indonesian Rupiah', 'EGP': 'Egyptian Pound', 'ZAR': 'South African Rand', 'KES': 'Kenyan Shilling', 'NPR': 'Nepalese Rupee', 'LKR': 'Sri Lankan Rupee', 'SGD': 'Singapore Dollar',
       'CHF': 'Swiss Franc', 'KRW': 'South Korean Won', 'THB': 'Thai Baht', 'AFN': 'Afghan Afghani'}
CPAIRS = ('USD>PKR PKR>USD AED>PKR SAR>PKR GBP>PKR EUR>PKR CAD>PKR AUD>PKR QAR>PKR KWD>PKR OMR>PKR BHD>PKR MYR>PKR CNY>PKR TRY>PKR INR>PKR PKR>INR PKR>AED PKR>SAR PKR>GBP PKR>EUR '
          'USD>INR USD>EUR USD>GBP USD>CAD USD>AUD USD>AED USD>SAR USD>JPY USD>CNY USD>BDT USD>NGN USD>PHP USD>MXN USD>BRL USD>TRY USD>IDR USD>EGP USD>ZAR USD>KES USD>NPR USD>LKR USD>SGD USD>CHF USD>KRW USD>THB '
          'EUR>USD GBP>USD INR>USD CAD>USD AUD>USD JPY>USD GBP>EUR EUR>GBP GBP>INR EUR>INR AED>INR SAR>INR AED>USD AED>BDT SAR>BDT AED>PHP SAR>PHP AED>NPR USD>AFN PKR>AFN').split()
_cset = set(CPAIRS)
CJS = r"""const P=NT,F='__F__',T='__T__',A=[1,5,10,25,50,100,250,500,1000,5000,10000];P.$('#box').innerHTML=`<label class="fld"><span>Amount In ${F}</span><input class="inp" id="a" type="number" value="1" min="0" step="any"></label><p class="lbl">Result</p><p class="big num" id="r" style="font:800 clamp(28px,5vw,48px) 'Bricolage Grotesque'">…</p><p class="small mute" id="u"></p><table style="margin-top:18px;width:100%;border-collapse:collapse"><thead><tr><th style="text-align:left;padding:8px 0">${F}</th><th style="text-align:right;padding:8px 0">${T}</th></tr></thead><tbody id="tb"></tbody></table>`;let rate=0;const n=(x,d)=>x.toLocaleString('en-US',{maximumFractionDigits:d});const run=()=>{if(!rate)return;const a=+P.$('#a').value||0,v=a*rate;P.$('#r').textContent=n(a,6)+' '+F+' = '+n(v,v<1?6:2)+' '+T};fetch('https://open.er-api.com/v6/latest/'+F).then(r=>r.json()).then(d=>{rate=d.rates[T];if(!rate)throw 0;P.$('#u').textContent='1 '+F+' = '+n(rate,6)+' '+T+' · 1 '+T+' = '+n(1/rate,6)+' '+F+' · Updated '+new Date(d.time_last_update_unix*1000).toLocaleDateString('en-GB',{dateStyle:'medium'});P.$('#tb').innerHTML=A.map(x=>`<tr style="border-top:1px solid var(--line)"><td class="n" style="padding:8px 0">${n(x,0)} ${F}</td><td class="n" style="text-align:right;padding:8px 0"><b>${n(x*rate,x*rate<1?6:2)}</b> ${T}</td></tr>`).join('');run()}).catch(()=>P.$('#r').textContent='Could not load today’s rate. Check your connection.');P.$('#a').addEventListener('input',run);"""
for i, pr in enumerate(CPAIRS):
    a, b = pr.split('>'); na, nb = CUR[a], CUR[b]; rev = f'{b.lower()}-to-{a.lower()}'
    TOOLS.append(X(f'{a.lower()}-to-{b.lower()}', f'{a} To {b} Converter', 'finance', f'Convert {na}s to {nb}s at today’s live exchange rate, with a ready conversion table.', ONE,
      CJS.replace('__F__', a).replace('__T__', b),
      [f'Check how much {na}s ({a}) are worth in {nb}s ({b}) today. Type any amount to convert it instantly, or read the table for common amounts from 1 to 10,000 {a}.',
       'Rates are international mid-market reference rates updated once a day. Banks, exchange companies, remittance apps and card networks add their own margin, so the rate you are offered will be slightly different.'],
      ['Type the amount.', f'Read the value in {nb}s straight away.', 'Use the table for quick reference amounts.'],
      [(f'How Much Is 1 {a} In {b} Today?', f'The current rate is shown under the result as “1 {a} = … {b}”. It is refreshed every day from international market data.'),
       ('Is This The Bank Or Open Market Rate?', 'No. It is the mid-market rate. Banks and money changers usually give a little less when you sell and charge a little more when you buy.')],
      30 if 'PKR' in pr else 12, f'{a} to {b} {a.lower()} to {b.lower()} {na} to {nb} rate today exchange rate convert', rel=['currency-converter'] + ([rev] if f'{b}>{a}' in _cset else [])))

# ---------------- time-zone pairs ----------------
TZ = {'pst': ('America/Los_Angeles', 'Pacific Time (PST/PDT)'), 'mst': ('America/Denver', 'Mountain Time (MST/MDT)'), 'cst': ('America/Chicago', 'Central Time (CST/CDT)'),
      'est': ('America/New_York', 'Eastern Time (EST/EDT)'), 'gmt': ('Etc/GMT', 'Greenwich Mean Time (GMT)'), 'utc': ('Etc/UTC', 'Coordinated Universal Time (UTC)'),
      'bst': ('Europe/London', 'UK Time (GMT/BST)'), 'cet': ('Europe/Berlin', 'Central European Time (CET/CEST)'), 'ist': ('Asia/Kolkata', 'India Standard Time (IST)'),
      'pkt': ('Asia/Karachi', 'Pakistan Standard Time (PKT)'), 'gst': ('Asia/Dubai', 'Gulf Standard Time (Dubai)'), 'ast': ('Asia/Riyadh', 'Arabia Standard Time (Riyadh)'),
      'sgt': ('Asia/Singapore', 'Singapore Time (SGT)'), 'hkt': ('Asia/Hong_Kong', 'Hong Kong Time (HKT)'), 'jst': ('Asia/Tokyo', 'Japan Standard Time (JST)'),
      'kst': ('Asia/Seoul', 'Korea Standard Time (KST)'), 'aest': ('Australia/Sydney', 'Australian Eastern Time (AEST/AEDT)'), 'pht': ('Asia/Manila', 'Philippine Time (PHT)')}
TZP = ('pst>est est>pst est>gmt gmt>est utc>est est>utc est>ist ist>est pst>ist ist>pst gmt>ist ist>gmt utc>ist ist>utc cst>est est>cst pst>cst cst>pst mst>est est>mst pst>mst mst>pst utc>pst pst>utc utc>cst cst>utc '
       'gmt>pst pst>gmt gmt>cst cet>est est>cet bst>est est>bst gmt>pkt pkt>gmt pkt>est est>pkt pkt>ist ist>pkt pkt>gst gst>pkt pkt>ast ast>pkt pkt>bst bst>pkt pkt>pst pst>pkt utc>pkt pkt>utc pkt>cet '
       'ist>cst cst>ist ist>gst gst>ist ist>sgt sgt>ist ist>bst bst>ist ist>cet cet>ist ist>aest aest>ist ist>jst jst>est est>jst aest>est est>aest utc>cet cet>utc utc>jst utc>aest gmt>cet cet>gmt hkt>est sgt>est kst>est pht>est pht>pst utc>gst gst>est').split()
TJS = "v=>{if(!v.t)return[];const A='__A__',B='__B__',LA='__LA__',LB='__LB__';const off=(tz,d)=>{const p=new Intl.DateTimeFormat('en-US',{timeZone:tz,hourCycle:'h23',year:'numeric',month:'2-digit',day:'2-digit',hour:'2-digit',minute:'2-digit',second:'2-digit'}).formatToParts(d).reduce((a,x)=>(a[x.type]=x.value,a),{});return(Date.UTC(+p.year,p.month-1,+p.day,+p.hour,+p.minute,+p.second)-d.getTime())/6e4};const now=new Date(),dd=v.d||new Intl.DateTimeFormat('en-CA',{timeZone:A}).format(now),[y,mo,da]=dd.split('-').map(Number),[h,mi]=v.t.split(':').map(Number);let g=Date.UTC(y,mo-1,da,h,mi);g-=off(A,new Date(g))*6e4;const d=new Date(g),ft=(x,tz)=>x.toLocaleString('en-US',{timeZone:tz,hour:'numeric',minute:'2-digit',hour12:true}),df=(off(B,d)-off(A,d))/60;return[['Time In '+LB,ft(d,B)],['Date In '+LB,d.toLocaleDateString('en-GB',{timeZone:B,weekday:'long',day:'numeric',month:'long'})],['24-Hour Format',d.toLocaleString('en-GB',{timeZone:B,hour:'2-digit',minute:'2-digit'})],['Time Difference',df===0?'Both are on the same time':LB+' is '+Math.abs(df)+(Math.abs(df)===1?' hour ':' hours ')+(df>0?'ahead of ':'behind ')+LA],['Right Now',LA+' '+ft(now,A)+' · '+LB+' '+ft(now,B)]]}"
_tset = set(TZP)
for pr in TZP:
    a, b = pr.split('>'); (za, la), (zb, lb) = TZ[a], TZ[b]; A, B = a.upper(), b.upper()
    TOOLS.append(K(f'{a}-to-{b}', f'{A} To {B} Converter', 'date', f'Convert {la} to {lb}, with daylight saving time handled automatically.',
      [I('t', f'Time In {A}', '09:00', 'time'), I('d', 'Date (Optional — Today If Empty)', '', 'date')],
      TJS.replace('__A__', za).replace('__B__', zb).replace('__LA__', A).replace('__LB__', B),
      f'{B} time = {A} time + the current offset between the two zones', f'{a} to {b} {A} to {B} time converter {la} {lb} time difference',
      f'The difference between {A} and {B} can change during the year when one region moves its clocks for daylight saving. This converter uses your browser’s time zone database, so the answer is right for the date you pick.',
      [(f'What Is The Time Difference Between {A} And {B}?', 'It is shown in the result for the date you choose, because daylight saving time can change it by an hour.')], 16 if 'pkt' in pr or 'ist' in pr else 9,
      rel=['time-zone-converter', 'world-clock'] + ([f'{b}-to-{a}'] if f'{b}>{a}' in _tset else [])))

# ---------------- image format pairs ----------------
IMG = {'bmp': ('.bmp,image/bmp', 'BMP'), 'gif': ('.gif,image/gif', 'GIF'), 'avif': ('.avif,image/avif', 'AVIF'), 'svg': ('.svg,image/svg+xml', 'SVG'), 'jfif': ('.jfif,.jpg,.jpeg,image/jpeg', 'JFIF'), 'ico': ('.ico,image/x-icon,image/vnd.microsoft.icon', 'ICO')}
OUTF = {'jpg': ('image/jpeg', 'JPG'), 'png': ('image/png', 'PNG'), 'webp': ('image/webp', 'WebP')}
for pr in 'bmp>jpg bmp>png bmp>webp gif>png gif>jpg gif>webp avif>jpg avif>png avif>webp svg>jpg svg>webp jfif>jpg jfif>png ico>png'.split():
    a, b = pr.split('>'); (acc, la), (mime, lb) = IMG[a], OUTF[b]
    ctl = ("{id:'q',label:'Quality',type:'range',min:40,max:100,value:92,unit:'%'}," if b != 'png' else '') + ("{id:'bg',label:'Background For Transparent Areas',type:'color',value:'#ffffff'}" if b == 'jpg' else '')
    TOOLS.append(IM(f'{a}-to-{b}', f'{la} To {lb} Converter', f'Convert {la} images to {lb} in your browser — free, private and with no upload.',
      "NT.img({type:'" + mime + "',accept:'" + acc + "',controls:[" + ctl.rstrip(',') + "],process:(i,o)=>{const c=NT.canvasOf(i.width,i.height),x=c.getContext('2d');" + ("x.fillStyle=o.bg||'#fff';x.fillRect(0,0,c.width,c.height);" if b == 'jpg' else '') + "x.drawImage(i,0,0);return c}})",
      [f'Turn any {la} file into a {lb} image that opens everywhere. The conversion happens on your own device, so your picture is never uploaded to a server.',
       {'jpg': 'JPG is the most widely supported photo format and gives small files. It has no transparency, so transparent areas are filled with the background colour you choose.', 'png': 'PNG is lossless and keeps transparency, which makes it the right choice for logos, icons, screenshots and graphics.', 'webp': 'WebP gives noticeably smaller files than JPG or PNG at the same quality and keeps transparency, which makes it ideal for websites.'}[b]
       + (' For animated GIFs, the first frame is converted.' if a == 'gif' else '')], STEPS,
      [(f'Is This {la} To {lb} Converter Free?', 'Yes, with no limits, watermark or sign-up.'), ('Are My Images Uploaded?', 'No. Everything runs inside your browser and the file stays on your device.')],
      12, f'{a} to {b} converter convert {a} to {b} online free {la} {lb}', rel=['image-converter', 'image-compressor']))

# ---------------- number base pairs ----------------
BASE = {'binary': (2, '0b', '[01]', 'Binary', '1011 11111111'), 'decimal': (10, '', '[0-9]', 'Decimal', '11 255'), 'hex': (16, '0x', '[0-9a-fA-F]', 'Hex', 'B FF'), 'octal': (8, '0o', '[0-7]', 'Octal', '13 377')}
for a in BASE:
    for b in BASE:
        if a == b: continue
        ra, pa, cls, la, sm = BASE[a]; rb, _, _, lb, _ = BASE[b]
        TOOLS.append(T(f'{a}-to-{b}', f'{la} To {lb} Converter', 'dev', f'Convert {la.lower()} numbers to {lb.lower()} instantly — one number or a whole list, with no size limit.',
          "(t,o)=>t.split(/[\\s,]+/).filter(Boolean).map(x=>{const neg=x[0]==='-',y=(neg?x.slice(1):x).replace(/^0[xXbBoO]/,'');if(!/^" + cls + "+$/.test(y))throw Error('“'+x+'” is not a valid " + la.lower() + " number.');let r=BigInt('" + pa + "'+y).toString(" + str(rb) + ")" + (".toUpperCase()" if rb == 16 else "") + ";if(o.g" + (")r=r.replace(/\\B(?=(.{4})+(?!.))/g,' ')" if rb in (2, 16) else "&&0)r=r") + ";return(neg?'-':'')+r}).join('\\n')",
          f'Paste one or many {la.lower()} numbers (separated by spaces, commas or new lines) and get each one in {lb.lower()} (base {rb}). Very large numbers are handled exactly, with no rounding.',
          opts=[{'id': 'g', 'label': 'Group Digits In Fours', 'type': 'check', 'value': False}] if rb in (2, 16) else [],
          faq=[(f'How Do I Convert {la} To {lb} By Hand?', f'Work out the value of the number in base {ra} (each digit times a power of {ra}), then divide repeatedly by {rb} and read the remainders from last to first.')],
          pop=10, kw=f'{a} to {b} converter base {ra} to base {rb} {la} {lb}', mono=True, sample=sm, rel=['binary-converter']))

# ---------------- colour converters ----------------
COL = ("const f=(x,d=0)=>+x.toFixed(d);const hex2rgb=h=>{h=h.trim().replace('#','');if(h.length===3)h=[...h].map(c=>c+c).join('');if(!/^[0-9a-f]{6}$/i.test(h))return null;return[0,2,4].map(i=>parseInt(h.substr(i,2),16))};"
       "const nums=s=>(String(s).match(/-?\\d+(\\.\\d+)?/g)||[]).map(Number);const rgb2hex=r=>'#'+r.map(x=>Math.max(0,Math.min(255,Math.round(x))).toString(16).padStart(2,'0')).join('').toUpperCase();"
       "const rgb2hsl=([r,g,b])=>{r/=255;g/=255;b/=255;const mx=Math.max(r,g,b),mn=Math.min(r,g,b),l=(mx+mn)/2,d=mx-mn;let h=0,s=0;if(d){s=d/(1-Math.abs(2*l-1));h=mx===r?((g-b)/d)%6:mx===g?(b-r)/d+2:(r-g)/d+4;h=(h*60+360)%360}return[h,s*100,l*100]};"
       "const hsl2rgb=([h,s,l])=>{s/=100;l/=100;const c=(1-Math.abs(2*l-1))*s,x=c*(1-Math.abs((h/60)%2-1)),m=l-c/2,[r,g,b]=h<60?[c,x,0]:h<120?[x,c,0]:h<180?[0,c,x]:h<240?[0,x,c]:h<300?[x,0,c]:[c,0,x];return[(r+m)*255,(g+m)*255,(b+m)*255]};"
       "const rgb2hsv=([r,g,b])=>{r/=255;g/=255;b/=255;const mx=Math.max(r,g,b),d=mx-Math.min(r,g,b);let h=0;if(d){h=mx===r?((g-b)/d)%6:mx===g?(b-r)/d+2:(r-g)/d+4;h=(h*60+360)%360}return[h,mx?d/mx*100:0,mx*100]};"
       "const rgb2cmyk=([r,g,b])=>{const k=1-Math.max(r,g,b)/255;return k===1?[0,0,0,100]:[(1-r/255-k)/(1-k)*100,(1-g/255-k)/(1-k)*100,(1-b/255-k)/(1-k)*100,k*100]};const cmyk2rgb=([c,m,y,k])=>[255*(1-c/100)*(1-k/100),255*(1-m/100)*(1-k/100),255*(1-y/100)*(1-k/100)];"
       "const all=r=>{r=r.map(x=>Math.max(0,Math.min(255,x)));const h=rgb2hsl(r),v=rgb2hsv(r),c=rgb2cmyk(r);return{hex:['HEX',rgb2hex(r)],rgb:['RGB','rgb('+r.map(x=>Math.round(x)).join(', ')+')'],hsl:['HSL','hsl('+f(h[0])+', '+f(h[1])+'%, '+f(h[2])+'%)'],hsv:['HSV / HSB',f(v[0])+'°, '+f(v[1])+'%, '+f(v[2])+'%'],cmyk:['CMYK',c.map(x=>f(x)+'%').join(', ')]}};")
CIN = {'hex': ('HEX Colour', '#5B3DF5', "hex2rgb(v.c)"), 'rgb': ('RGB Values (R, G, B)', '91, 61, 245', "(n=>n.length>=3?n.slice(0,3):null)(nums(v.c))"),
       'hsl': ('HSL Values (H, S%, L%)', '250, 90, 60', "(n=>n.length>=3?hsl2rgb(n):null)(nums(v.c))"), 'cmyk': ('CMYK Values (C, M, Y, K %)', '63, 75, 0, 4', "(n=>n.length>=4?cmyk2rgb(n):null)(nums(v.c))")}
CNAME = {'hex': 'HEX', 'rgb': 'RGB', 'hsl': 'HSL', 'cmyk': 'CMYK', 'hsv': 'HSV'}
for pr in 'hex>rgb rgb>hex hex>hsl hsl>hex rgb>hsl hsl>rgb rgb>cmyk cmyk>rgb hex>cmyk cmyk>hex rgb>hsv hex>hsv'.split():
    a, b = pr.split('>'); lab, dv, parse = CIN[a]; order = [b] + [k for k in ('hex', 'rgb', 'hsl', 'hsv', 'cmyk') if k not in (a, b)]
    TOOLS.append(K(f'{a}-to-{b}', f'{CNAME[a]} To {CNAME[b]} Converter', 'dev', f'Convert {CNAME[a]} colour codes to {CNAME[b]}, and see the same colour in every other format.',
      [I('c', lab, dv, 'text')], COL + "v=>{const r=" + parse + ";if(!r||r.some(isNaN))return[];const A=all(r);return " + '[' + ','.join(f"A.{k}" for k in order) + "]}",
      {'rgb': 'R, G and B are each 0–255', 'hex': 'HEX = #RRGGBB, each pair is a channel written in base 16', 'hsl': 'L = (max + min) ÷ 2; S = Δ ÷ (1 − |2L − 1|)', 'cmyk': 'K = 1 − max(R, G, B) ÷ 255; C = (1 − R ÷ 255 − K) ÷ (1 − K)', 'hsv': 'V = max(R, G, B); S = Δ ÷ V'}[b],
      f'{a} to {b} {CNAME[a]} to {CNAME[b]} color converter colour code css', {'cmyk': 'CMYK values depend on the printer and paper profile, so treat these as a close starting point and ask your print shop for their profile.'}.get(b, 'Copy the result straight into your CSS or design tool.'),
      pop=11, rel=['color-converter', 'color-picker-from-image']))
TOOLS += [
K('complementary-color-finder', 'Complementary Color Finder', 'dev', 'Find the complementary, triadic, analogous and split-complementary colours for any HEX code.',
  [I('c', 'Base Colour (HEX)', '#5B3DF5', 'text')],
  COL + "v=>{const r=hex2rgb(v.c);if(!r)return[];const h=rgb2hsl(r),at=d=>rgb2hex(hsl2rgb([(h[0]+d+360)%360,h[1],h[2]]));return[['Complementary',at(180)],['Triadic',at(120)+'  ·  '+at(240)],['Analogous',at(-30)+'  ·  '+at(30)],['Split-Complementary',at(150)+'  ·  '+at(210)],['Tetradic (Square)',at(90)+'  ·  '+at(180)+'  ·  '+at(270)],['Base Hue',f(h[0])+'°']]}",
  'Complement = base hue + 180°; triadic = ± 120°; analogous = ± 30°', 'complementary color finder opposite color colour harmony triadic analogous', 'Colour harmonies are found by rotating the hue around the colour wheel while keeping saturation and lightness the same.', pop=11, rel=['color-palette-generator']),
K('color-mixer', 'Color Mixer', 'dev', 'Mix two colours in any ratio and get the blended HEX, RGB and HSL values.',
  [I('a', 'First Colour (HEX)', '#FF5C8A', 'text'), I('b', 'Second Colour (HEX)', '#5B3DF5', 'text'), I('p', 'Share Of Second Colour', 50, unit='%')],
  COL + "v=>{const a=hex2rgb(v.a),b=hex2rgb(v.b);if(!a||!b||isNaN(v.p))return[];const t=Math.max(0,Math.min(100,v.p))/100,m=a.map((x,i)=>x+(b[i]-x)*t),A=all(m),st=k=>rgb2hex(a.map((x,i)=>x+(b[i]-x)*k));return[['Mixed Colour',A.hex[1]],A.rgb,A.hsl,['5-Step Blend',[0,.25,.5,.75,1].map(st).join('  ·  ')]]}",
  'Mixed channel = first + (second − first) × share', 'color mixer blend two colors mix hex colours', 'This is a digital (light) mix of the RGB channels, the same way CSS and design tools blend colours — it is not the same as mixing paint.', pop=10),
]

# ---------------- text, cipher and encoding tools ----------------
def TT(slug, name, desc, run, intro, sample, opts=(), kw='', cat='text', pop=9, faq=(), mono=False):
    return T(slug, name, cat, desc, run, intro, opts=list(opts), faq=list(faq), pop=pop, kw=kw or name.lower(), sample=sample, mono=mono)
DEC = {'id': 'd', 'label': 'Decode', 'type': 'check', 'value': False}
TOOLS += [
TT('caesar-cipher', 'Caesar Cipher Encoder And Decoder', 'Encrypt or decrypt text with a Caesar shift cipher using any shift from 1 to 25.',
   "(t,o)=>{const k=(((o.d?-1:1)*(Math.round(o.k)||0))%26+26)%26;return t.replace(/[a-z]/gi,c=>{const b=c<='Z'?65:97;return String.fromCharCode((c.charCodeAt(0)-b+k)%26+b)})}",
   'The Caesar cipher shifts every letter a fixed number of places along the alphabet. Choose a shift, type your message and share the shift with the person who needs to read it. Tick Decode to reverse it.', 'Meet me at noon',
   [{'id': 'k', 'label': 'Shift', 'type': 'number', 'value': 3}, DEC], 'caesar cipher decoder encoder shift cipher', faq=[('Is The Caesar Cipher Secure?', 'No. There are only 25 possible shifts, so it is easy to break. Use it for puzzles and learning, not for real secrets.')]),
TT('vigenere-cipher', 'Vigenère Cipher Encoder And Decoder', 'Encrypt or decrypt a message with the Vigenère cipher and a keyword.',
   "(t,o)=>{const k=(o.k||'').toLowerCase().replace(/[^a-z]/g,'');if(!k)throw Error('Enter a keyword made of letters.');let i=0;return t.replace(/[a-z]/gi,c=>{const b=c<='Z'?65:97,s=k.charCodeAt(i++%k.length)-97;return String.fromCharCode((c.charCodeAt(0)-b+(o.d?26-s:s))%26+b)})}",
   'The Vigenère cipher uses a keyword to shift each letter by a different amount, which made it much harder to crack than a simple Caesar shift. Enter the keyword and your text; tick Decode to turn cipher text back into the message.', 'Attack at dawn',
   [{'id': 'k', 'label': 'Keyword', 'type': 'text', 'value': 'LEMON'}, DEC], 'vigenere cipher decoder encoder keyword cipher'),
TT('atbash-cipher', 'Atbash Cipher Translator', 'Encode or decode text with the Atbash cipher, which swaps A with Z, B with Y and so on.',
   "(t,o)=>t.replace(/[a-z]/gi,c=>{const b=c<='Z'?65:97;return String.fromCharCode(b+25-(c.charCodeAt(0)-b))})",
   'Atbash is one of the oldest known ciphers. Every letter is replaced by its mirror in the alphabet, so the same tool both encodes and decodes.', 'Hello World', kw='atbash cipher decoder translator'),
TT('a1z26-cipher', 'A1Z26 Cipher Translator', 'Convert letters to numbers (A=1, B=2 … Z=26) and numbers back to letters.',
   "(t,o)=>o.d?t.split(/\\n/).map(l=>l.trim().split(/\\s*\\/\\s*|\\s{2,}/).map(w=>w.split(/[\\s,-]+/).filter(Boolean).map(n=>{const x=+n;return x>=1&&x<=26?String.fromCharCode(64+x):'?'}).join('')).join(' ')).join('\\n'):t.split(/\\n/).map(l=>l.split(/\\s+/).filter(Boolean).map(w=>[...w.toUpperCase()].filter(c=>c>='A'&&c<='Z').map(c=>c.charCodeAt(0)-64).join('-')).filter(Boolean).join(' / ')).join('\\n')",
   'The A1Z26 code replaces each letter with its position in the alphabet. Letters are joined with dashes and words are separated with a slash. Tick Decode to turn numbers back into text.', 'Secret code', [DEC], 'a1z26 cipher letters to numbers alphabet number code'),
TT('rot47-cipher', 'ROT47 Encoder And Decoder', 'Encode or decode text with ROT47, which rotates letters, digits and symbols.',
   "(t,o)=>t.replace(/[!-~]/g,c=>String.fromCharCode(33+(c.charCodeAt(0)-33+47)%94))",
   'ROT47 works like ROT13 but covers all 94 printable ASCII characters, so numbers and punctuation are scrambled too. Running it twice gives back the original text.', 'Hello, World! 123', kw='rot47 decoder encoder', mono=True),
TT('rail-fence-cipher', 'Rail Fence Cipher Encoder And Decoder', 'Encrypt or decrypt text with the zig-zag rail fence transposition cipher.',
   "(t,o)=>{const n=Math.max(2,Math.round(o.k)||3),L=t.length,pat=[];for(let i=0,r=0,d=1;i<L;i++){pat.push(r);if(r===0)d=1;else if(r===n-1)d=-1;r+=d}if(!o.d){return Array.from({length:n},(_,r)=>[...t].filter((_,i)=>pat[i]===r).join('')).join('')}const out=Array(L);let k=0;for(let r=0;r<n;r++)for(let i=0;i<L;i++)if(pat[i]===r)out[i]=t[k++];return out.join('')}",
   'The rail fence cipher writes your message in a zig-zag across a number of rails and then reads it off row by row. Both sides only need to agree on the number of rails.', 'WEAREDISCOVEREDFLEEATONCE',
   [{'id': 'k', 'label': 'Rails', 'type': 'number', 'value': 3}, DEC], 'rail fence cipher zigzag cipher decoder'),
TT('bacon-cipher', 'Bacon Cipher Translator', 'Encode text into Bacon’s cipher (groups of A and B) or decode it back.',
   "(t,o)=>o.d?(t.toUpperCase().replace(/[^AB]/g,'').match(/.{5}/g)||[]).map(g=>String.fromCharCode(65+parseInt(g.replace(/A/g,'0').replace(/B/g,'1'),2))).join(''):[...t.toUpperCase()].filter(c=>c>='A'&&c<='Z').map(c=>(c.charCodeAt(0)-65).toString(2).padStart(5,'0').replace(/0/g,'A').replace(/1/g,'B')).join(' ')",
   'Francis Bacon’s cipher hides each letter as a group of five As and Bs. This tool uses the full 26-letter version. Tick Decode to read a Baconian message.', 'Hide this', [DEC], 'bacon cipher baconian cipher decoder'),
TT('tap-code-translator', 'Tap Code Translator', 'Translate text into tap code (the knock code) and back.',
   "(t,o)=>{const G='ABCDEFGHIJLMNOPQRSTUVWXYZ';if(o.d)return t.trim().split(/\\s*\\/\\s*|\\n/).map(w=>(w.match(/\\.+/g)||[]).reduce((a,x,i,arr)=>i%2?a+(G[(arr[i-1].length-1)*5+x.length-1]||'?'):a,'')).join(' ');return t.toUpperCase().split(/\\s+/).filter(Boolean).map(w=>[...w.replace(/K/g,'C')].filter(c=>G.includes(c)).map(c=>{const i=G.indexOf(c);return'.'.repeat(Math.floor(i/5)+1)+' '+'.'.repeat(i%5+1)}).join('  ')).join('  /  ')}",
   'Tap code spells letters with two groups of taps: the row, then the column, of a 5 × 5 letter grid (K is sent as C). Words are separated with a slash. Tick Decode to read dots back into letters.', 'Help', [DEC], 'tap code translator knock code'),
TT('pig-latin-translator', 'Pig Latin Translator', 'Translate English text into Pig Latin instantly.',
   "(t,o)=>t.replace(/[A-Za-z]+/g,w=>{const cap=w[0]!==w[0].toLowerCase(),l=w.toLowerCase(),m=/^[^aeiou]+/.exec(l),r=!m?l+'way':m[0].length===l.length?l+'ay':l.slice(m[0].length)+m[0]+'ay';return cap?r[0].toUpperCase()+r.slice(1):r})",
   'Pig Latin is a playful word game: move the consonants at the start of each word to the end and add “ay”; words that begin with a vowel just get “way”.', 'Hello my friend, this is a secret message', kw='pig latin translator english to pig latin'),
TT('leetspeak-translator', 'Leetspeak Translator', 'Convert normal text to 1337 speak (leet) and back.',
   "(t,o)=>{const M={a:'4',b:'8',e:'3',g:'6',i:'1',l:'|',o:'0',s:'5',t:'7',z:'2'},R=Object.fromEntries(Object.entries(M).map(([k,v])=>[v,k]));return o.d?[...t].map(c=>R[c]||c).join(''):[...t].map(c=>M[c.toLowerCase()]||c).join('')}",
   'Leetspeak swaps letters for look-alike numbers and symbols — a classic of gaming and early internet culture. Tick Decode to turn leet back into plain text.', 'Elite hackers love leet speak', [DEC], 'leetspeak translator 1337 speak leet converter'),
TT('braille-translator', 'Braille Translator', 'Translate English text into Grade 1 Braille Unicode characters and back.',
   "(t,o)=>{const L='abcdefghijklmnopqrstuvwxyz',B='⠁⠃⠉⠙⠑⠋⠛⠓⠊⠚⠅⠇⠍⠝⠕⠏⠟⠗⠎⠞⠥⠧⠺⠭⠽⠵',P={',':'⠂',';':'⠆',':':'⠒','.':'⠲','!':'⠖','?':'⠦','-':'⠤',\"'\":'⠄',' ':' '};if(o.d){const R=Object.fromEntries(Object.entries(P).map(([k,v])=>[v,k]));let num=false,cap=false;return[...t].map(c=>{if(c==='⠼'){num=true;return''}if(c==='⠠'){cap=true;return''}if(c===' ')num=false;const i=B.indexOf(c);if(i<0)return R[c]||c;if(num&&i<10)return String((i+1)%10);const r=cap?L[i].toUpperCase():L[i];cap=false;return r}).join('')}let num=false;return[...t].map(c=>{if(/[0-9]/.test(c)){const r=(num?'':'⠼')+B[(+c+9)%10];num=true;return r}num=false;const i=L.indexOf(c.toLowerCase());if(i<0)return P[c]||c;return(c!==c.toLowerCase()?'⠠':'')+B[i]}).join('')}",
   'Convert text into uncontracted (Grade 1) English Braille using Unicode Braille patterns. Capital letters and numbers get their standard indicator cells. This is a learning and labelling aid — official Braille documents should be checked by a qualified transcriber.', 'Hello World 2026', [DEC], 'braille translator text to braille converter'),
TT('wide-text-generator', 'Wide Text Generator', 'Turn text into ｗｉｄｅ full-width (vaporwave) letters you can copy and paste.',
   "(t,o)=>[...t].map(c=>{const n=c.charCodeAt(0);return n===32?'　':n>32&&n<127?String.fromCharCode(n+65248):c}).join('')",
   'Full-width characters give the spaced-out “aesthetic” look used in vaporwave art, bios and usernames. They are real Unicode characters, so they work anywhere you can paste text.', 'Aesthetic vibes', kw='wide text generator vaporwave text fullwidth aesthetic font'),
TT('superscript-generator', 'Superscript And Subscript Generator', 'Convert text and numbers into ˢᵘᵖᵉʳˢᶜʳⁱᵖᵗ or ₛᵤᵦₛ꜀ᵣᵢₚₜ characters to copy and paste.',
   "(t,o)=>{const S={'0':'⁰','1':'¹','2':'²','3':'³','4':'⁴','5':'⁵','6':'⁶','7':'⁷','8':'⁸','9':'⁹','+':'⁺','-':'⁻','=':'⁼','(':'⁽',')':'⁾',a:'ᵃ',b:'ᵇ',c:'ᶜ',d:'ᵈ',e:'ᵉ',f:'ᶠ',g:'ᵍ',h:'ʰ',i:'ⁱ',j:'ʲ',k:'ᵏ',l:'ˡ',m:'ᵐ',n:'ⁿ',o:'ᵒ',p:'ᵖ',r:'ʳ',s:'ˢ',t:'ᵗ',u:'ᵘ',v:'ᵛ',w:'ʷ',x:'ˣ',y:'ʸ',z:'ᶻ'},U={'0':'₀','1':'₁','2':'₂','3':'₃','4':'₄','5':'₅','6':'₆','7':'₇','8':'₈','9':'₉','+':'₊','-':'₋','=':'₌','(':'₍',')':'₎',a:'ₐ',e:'ₑ',h:'ₕ',i:'ᵢ',j:'ⱼ',k:'ₖ',l:'ₗ',m:'ₘ',n:'ₙ',o:'ₒ',p:'ₚ',r:'ᵣ',s:'ₛ',t:'ₜ',u:'ᵤ',v:'ᵥ',x:'ₓ'},M=o.m==='sub'?U:S;return[...t].map(c=>M[c]||M[c.toLowerCase()]||c).join('')}",
   'Write exponents like x², chemical formulas like H₂O and footnote marks anywhere — social media, chats and documents — using Unicode superscript and subscript characters. A few letters have no subscript form in Unicode and are left as they are.', 'x2 + y2 = z2',
   [{'id': 'm', 'label': 'Style', 'type': 'select', 'value': 'sup', 'options': [['sup', 'Superscript'], ['sub', 'Subscript']]}], 'superscript generator subscript generator small numbers copy paste'),
TT('text-to-hex', 'Text To Hex Converter', 'Convert text to hexadecimal bytes and hex back to readable text.',
   "(t,o)=>{if(o.d){const h=t.replace(/0x/gi,'').replace(/[^0-9a-f]/gi,'');if(h.length%2)throw Error('Hex needs an even number of digits.');return new TextDecoder().decode(new Uint8Array((h.match(/../g)||[]).map(x=>parseInt(x,16))))}return[...new TextEncoder().encode(t)].map(x=>x.toString(16).padStart(2,'0').toUpperCase()).join(' ')}",
   'Turn any text into its UTF-8 bytes written in hexadecimal, or paste hex to decode it back into text. Spaces, commas and 0x prefixes in the hex are ignored.', 'Hello', [DEC], 'text to hex converter hex to text string to hex ascii', cat='dev', mono=True),
TT('base32-encode-decode', 'Base32 Encode And Decode', 'Encode text to Base32 (RFC 4648) or decode Base32 back to text.',
   "(t,o)=>{const A='ABCDEFGHIJKLMNOPQRSTUVWXYZ234567';if(o.d){const s=t.toUpperCase().replace(/[^A-Z2-7]/g,'');let bits='';for(const c of s)bits+=A.indexOf(c).toString(2).padStart(5,'0');return new TextDecoder().decode(new Uint8Array((bits.match(/.{8}/g)||[]).map(b=>parseInt(b,2))))}let bits='';for(const b of new TextEncoder().encode(t))bits+=b.toString(2).padStart(8,'0');const out=(bits.match(/.{1,5}/g)||[]).map(x=>A[parseInt(x.padEnd(5,'0'),2)]).join('');return out+'='.repeat((8-out.length%8)%8)}",
   'Base32 writes binary data using only capital letters and the digits 2–7, which makes it safe for file names, URLs and two-factor (TOTP) secret keys.', 'Hello World', [DEC], 'base32 encode decode online rfc 4648', cat='dev', mono=True),
TT('remove-accents', 'Remove Accents From Text', 'Strip accents and diacritics from letters — é becomes e, ñ becomes n, ü becomes u.',
   "(t,o)=>t.normalize('NFD').replace(/[\\u0300-\\u036f]/g,'').replace(/ß/g,'ss').replace(/[æÆ]/g,'ae').replace(/[øØ]/g,'o').replace(/[đĐ]/g,'d').replace(/[łŁ]/g,'l')",
   'Clean accented text for URLs, file names, usernames, databases and systems that only accept plain A–Z letters. The base letters stay exactly as they were.', 'Crème brûlée à la São Paulo, señor Müller', kw='remove accents diacritics normalize text plain ascii'),
TT('remove-duplicate-words', 'Remove Duplicate Words', 'Delete repeated words from text and keep only the first time each word appears.',
   "(t,o)=>{const seen=new Set;let n=0;const out=t.split(/(\\s+)/).filter(w=>{if(/^\\s*$/.test(w))return true;const k=(o.c?w:w.toLowerCase()).replace(/^[^\\p{L}\\p{N}]+|[^\\p{L}\\p{N}]+$/gu,'');if(seen.has(k)){n++;return false}seen.add(k);return true}).join('').replace(/[ \\t]{2,}/g,' ');return{out,stats:[['Duplicates Removed',n],['Unique Words',seen.size]]}}",
   'Clean up keyword lists, tags and repeated text. Each word is kept the first time it appears and removed after that. Punctuation around a word is ignored when comparing.', 'red blue red green blue yellow red',
   [{'id': 'c', 'label': 'Case Sensitive', 'type': 'check', 'value': False}], 'remove duplicate words repeated words text cleaner'),
TT('sort-numbers', 'Sort Numbers', 'Sort a list of numbers from smallest to largest or largest to smallest.',
   "(t,o)=>{let a=(t.match(/-?\\d+(\\.\\d+)?(e[-+]?\\d+)?/gi)||[]).map(Number);if(o.u)a=[...new Set(a)];a.sort((x,y)=>o.m==='desc'?y-x:x-y);const s=a.reduce((p,c)=>p+c,0);return{out:a.join(o.s==='line'?'\\n':', '),stats:[['Count',a.length],['Smallest',a.length?Math.min(...a):'—'],['Largest',a.length?Math.max(...a):'—'],['Sum',+s.toFixed(6)]]}}",
   'Paste numbers separated by spaces, commas or new lines and get them in order. Negative numbers and decimals are sorted by value, not as text.', '42, 7, 19, 3.5, -2, 100, 7',
   [{'id': 'm', 'label': 'Order', 'type': 'select', 'value': 'asc', 'options': [['asc', 'Smallest First'], ['desc', 'Largest First']]}, {'id': 's', 'label': 'Output', 'type': 'select', 'value': 'comma', 'options': [['comma', 'Comma Separated'], ['line', 'One Per Line']]}, {'id': 'u', 'label': 'Remove Duplicates', 'type': 'check', 'value': False}],
   'sort numbers ascending descending order number sorter'),
TT('extract-phone-numbers', 'Extract Phone Numbers From Text', 'Pull every phone number out of a block of text into a clean list.',
   "(t,o)=>{let a=(t.match(/(?:\\+|00|\\()?\\d[\\d\\s().-]{6,}\\d/g)||[]).map(x=>x.trim()).filter(x=>{const n=x.replace(/\\D/g,'').length;return n>=7&&n<=15});if(o.c)a=a.map(x=>(x.trim()[0]==='+'?'+':'')+x.replace(/\\D/g,''));a=[...new Set(a)];return{out:a.join('\\n'),stats:[['Numbers Found',a.length]]}}",
   'Paste an email thread, web page, chat export or document and get every phone number on its own line, with duplicates removed. It recognises international, local and formatted numbers.', 'Call Ali on +92 300 1234567 or the office at (021) 3456-7890. US line: +1 (415) 555-0132.',
   [{'id': 'c', 'label': 'Remove Spaces And Symbols', 'type': 'check', 'value': False}], 'extract phone numbers from text mobile number extractor'),
TT('extract-hashtags', 'Extract Hashtags From Text', 'Pull all #hashtags or @mentions out of a caption or post into a list.',
   "(t,o)=>{const re=o.m==='at'?/@[\\p{L}\\p{N}_.]+/gu:/#[\\p{L}\\p{N}_]+/gu;const a=[...new Set(t.match(re)||[])];return{out:a.join(o.s==='line'?'\\n':' '),stats:[['Found',a.length]]}}",
   'Copy the hashtags from any caption to reuse them, or collect every @mention from a post or comment thread. Duplicates are removed automatically.', 'Loving this view! #travel #sunset #Pakistan with @ali and @sara #travel',
   [{'id': 'm', 'label': 'Extract', 'type': 'select', 'value': 'hash', 'options': [['hash', '#Hashtags'], ['at', '@Mentions']]}, {'id': 's', 'label': 'Output', 'type': 'select', 'value': 'space', 'options': [['space', 'On One Line'], ['line', 'One Per Line']]}], 'extract hashtags from text mentions hashtag extractor', cat='social'),
TT('text-truncator', 'Text Truncator', 'Cut text to an exact number of characters or words, with an optional ending such as “…”.',
   "(t,o)=>{const n=Math.max(0,Math.round(o.n)||0);let r;if(o.m==='words'){const w=t.split(/\\s+/).filter(Boolean);r=w.length>n?w.slice(0,n).join(' ')+(o.e||''):t}else{const c=[...t];if(c.length<=n)r=t;else{let s=c.slice(0,n).join('');if(o.w)s=s.replace(/\\s+\\S*$/,'');r=s+(o.e||'')}}return{out:r,stats:[['Characters',[...r].length],['Words',r.split(/\\s+/).filter(Boolean).length]]}}",
   'Trim text to fit meta descriptions, tweets, SMS, titles and database fields. Choose a character or word limit, and keep whole words so nothing is cut in half.', 'NEXORA Tools gives you more than a thousand free online tools that run in your browser with no sign-up.',
   [{'id': 'm', 'label': 'Limit By', 'type': 'select', 'value': 'chars', 'options': [['chars', 'Characters'], ['words', 'Words']]}, {'id': 'n', 'label': 'Limit', 'type': 'number', 'value': 60}, {'id': 'e', 'label': 'Ending', 'type': 'text', 'value': '…'}, {'id': 'w', 'label': 'Keep Whole Words', 'type': 'check', 'value': True}], 'text truncator cut text to length character limit shorten text'),
TT('longest-word-finder', 'Longest Word Finder', 'Find the longest and shortest words in any text, with the average word length.',
   "(t,o)=>{const w=[...new Set((t.match(/[\\p{L}\\p{N}'’-]+/gu)||[]))];if(!w.length)return{out:'',stats:[]};const s=[...w].sort((a,b)=>b.length-a.length||a.localeCompare(b)),all=t.match(/[\\p{L}\\p{N}'’-]+/gu);return{out:s.slice(0,Math.max(1,Math.round(o.n)||10)).map(x=>x+' ('+x.length+')').join('\\n'),stats:[['Longest',s[0].length+' letters'],['Shortest',s[s.length-1].length+' letters'],['Average Length',(all.reduce((p,c)=>p+c.length,0)/all.length).toFixed(1)],['Unique Words',w.length]]}}",
   'Paste an essay, article or word list to see its longest words ranked by length. Useful for word games, vocabulary checks and readability.', 'The quick brown fox jumps over the extraordinarily lazy dog near the internationalisation office.',
   [{'id': 'n', 'label': 'Show Top', 'type': 'number', 'value': 10}], 'longest word finder find longest word in text'),
TT('csv-to-tsv', 'CSV To TSV Converter', 'Convert comma-separated data to tab-separated (and back), handling quoted fields correctly.',
   "(t,o)=>{const from=o.d?'\\t':',',to=o.d?',':'\\t';const rows=[];let row=[],cur='',q=false;for(let i=0;i<t.length;i++){const c=t[i];if(q){if(c==='\"'){if(t[i+1]==='\"'){cur+='\"';i++}else q=false}else cur+=c}else if(c==='\"')q=true;else if(c===from){row.push(cur);cur=''}else if(c==='\\n'){row.push(cur);rows.push(row);row=[];cur=''}else if(c!=='\\r')cur+=c}if(cur!==''||row.length){row.push(cur);rows.push(row)}const esc=x=>to===','?(/[\",\\n]/.test(x)?'\"'+x.replace(/\"/g,'\"\"')+'\"':x):x.replace(/\\t/g,' ');return{out:rows.map(r=>r.map(esc).join(to)).join('\\n'),stats:[['Rows',rows.length],['Columns',rows[0]?rows[0].length:0]]}}",
   'Switch a file between CSV and TSV so it pastes cleanly into Excel, Google Sheets or a database import. Commas inside quoted fields are kept in the right column.', 'name,city,note\nAli,"Karachi, PK",Hello\nSara,Lahore,"Said ""hi"""',
   [{'id': 'd', 'label': 'Reverse (TSV To CSV)', 'type': 'check', 'value': False}], 'csv to tsv converter tsv to csv tab separated', cat='dev', mono=True),
TT('sentence-counter', 'Sentence Counter', 'Count the sentences in your text, with average sentence length and the longest sentence.',
   "(t,o)=>{const s=(t.replace(/\\s+/g,' ').match(/[^.!?…]+[.!?…]+[\"'”’)]*|[^.!?…]+$/g)||[]).map(x=>x.trim()).filter(x=>/[\\p{L}\\p{N}]/u.test(x)),wc=x=>x.split(/\\s+/).filter(Boolean).length,ws=s.map(wc),tot=ws.reduce((a,b)=>a+b,0),mx=ws.indexOf(Math.max(...ws));return{out:s.map((x,i)=>(i+1)+'. '+x).join('\\n'),stats:[['Sentences',s.length],['Words',tot],['Average Words Per Sentence',s.length?(tot/s.length).toFixed(1):0],['Longest Sentence',s.length?ws[mx]+' words':'—'],['Paragraphs',t.split(/\\n\\s*\\n/).filter(x=>x.trim()).length]]}}",
   'See how many sentences your writing has and how long they are. Shorter sentences — around 15 to 20 words on average — are easier to read.', 'This is the first sentence. Is this the second one? Yes! And here is a slightly longer final sentence to finish the paragraph.',
   kw='sentence counter count sentences average sentence length paragraph counter'),
TT('add-commas-to-numbers', 'Add Commas To Numbers', 'Add thousands separators to every number in your text — 1234567 becomes 1,234,567.',
   "(t,o)=>t.replace(/\\d+(\\.\\d+)?/g,n=>{const[a,b]=n.split('.');if(a.length<4)return n;const g=o.m==='in'?a.replace(/(\\d)(?=(\\d\\d)+\\d$)/g,'$1,'):a.replace(/\\B(?=(\\d{3})+(?!\\d))/g,o.m==='sp'?' ':o.m==='dot'?'.':',');return g+(b?(o.m==='dot'?',':'.')+b:'')})",
   'Make long numbers readable in reports, captions and spreadsheets. Choose the international style (1,234,567), the South Asian lakh–crore style (12,34,567), spaces or the European dot style.', 'Revenue was 1234567 and costs were 987654.25 across 15000 orders.',
   [{'id': 'm', 'label': 'Style', 'type': 'select', 'value': 'int', 'options': [['int', '1,234,567 (International)'], ['in', '12,34,567 (Lakh / Crore)'], ['sp', '1 234 567 (Spaces)'], ['dot', '1.234.567 (European)']]}], 'add commas to numbers thousands separator number formatter lakh crore'),
]
