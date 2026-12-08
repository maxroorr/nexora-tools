"""Unit converters: one page per quantity, plus popular pair pages with a conversion table."""
import json, math
L = lambda f: f  # factor to base unit (number) or ('js to', 'js from', py_to, py_from)
Q = {
 'length': ('Length Converter', 'length-converter', 'm', [
   ('mm','Millimeters',.001),('cm','Centimeters',.01),('m','Meters',1),('km','Kilometers',1000),('in','Inches',.0254),('ft','Feet',.3048),('yd','Yards',.9144),('mi','Miles',1609.344),('nmi','Nautical Miles',1852),('um','Micrometers',1e-6)],
   'Convert between metric and imperial lengths — millimeters, centimeters, meters, kilometers, inches, feet, yards and miles.'),
 'weight': ('Weight Converter', 'weight-converter', 'kg', [
   ('mg','Milligrams',1e-6),('g','Grams',.001),('kg','Kilograms',1),('t','Metric Tons',1000),('oz','Ounces',.028349523125),('lb','Pounds',.45359237),('st','Stones',6.35029318),('tola','Tola',.0116638125),('maund','Maund',37.3242),('ct','Carats',.0002)],
   'Convert kilograms, grams, pounds, ounces, stones and the South Asian tola and maund.'),
 'temperature': ('Temperature Converter', 'temperature-converter', 'C', [
   ('C','Celsius',None),('F','Fahrenheit',('v=>(v-32)*5/9','c=>c*9/5+32',lambda v:(v-32)*5/9,lambda c:c*9/5+32)),('K','Kelvin',('v=>v-273.15','c=>c+273.15',lambda v:v-273.15,lambda c:c+273.15))],
   'Convert between Celsius, Fahrenheit and Kelvin instantly, in both directions.'),
 'area': ('Area Converter', 'area-converter', 'm2', [
   ('mm2','Square Millimeters',1e-6),('cm2','Square Centimeters',1e-4),('m2','Square Meters',1),('km2','Square Kilometers',1e6),('in2','Square Inches',.00064516),('ft2','Square Feet',.09290304),('yd2','Square Yards',.83612736),('ac','Acres',4046.8564224),('ha','Hectares',1e4),('mi2','Square Miles',2589988.110336),('marla','Marla (272.25 sq ft)',25.29285264),('kanal','Kanal (20 Marla)',505.8570528)],
   'Convert square feet, square meters, acres, hectares and regional land units such as marla and kanal.'),
 'volume': ('Volume Converter', 'volume-converter', 'L', [
   ('ml','Milliliters',.001),('L','Liters',1),('m3','Cubic Meters',1000),('tsp','Teaspoons (US)',.00492892159375),('tbsp','Tablespoons (US)',.01478676478125),('floz','Fluid Ounces (US)',.0295735295625),('cup','Cups (US)',.2365882365),('pt','Pints (US)',.473176473),('qt','Quarts (US)',.946352946),('gal','Gallons (US)',3.785411784),('galuk','Gallons (UK)',4.54609),('in3','Cubic Inches',.016387064),('ft3','Cubic Feet',28.316846592)],
   'Convert liters, milliliters, gallons, cups, tablespoons, fluid ounces and cubic units.'),
 'speed': ('Speed Converter', 'speed-converter', 'ms', [
   ('ms','Meters Per Second',1),('kmh','Kilometers Per Hour',1/3.6),('mph','Miles Per Hour',.44704),('kn','Knots',1852/3600),('fts','Feet Per Second',.3048),('mach','Mach (Sea Level)',340.29)],
   'Convert km/h, mph, meters per second, knots and feet per second.'),
 'time': ('Time Converter', 'time-converter', 's', [
   ('ms','Milliseconds',.001),('s','Seconds',1),('min','Minutes',60),('h','Hours',3600),('d','Days',86400),('wk','Weeks',604800),('mo','Months (Average)',2629746),('yr','Years (Average)',31556952)],
   'Convert seconds, minutes, hours, days, weeks, months and years.'),
 'data': ('Data Storage Converter', 'data-storage-converter', 'B', [
   ('bit','Bits',.125),('B','Bytes',1),('KB','Kilobytes (1000)',1e3),('MB','Megabytes (1000)',1e6),('GB','Gigabytes (1000)',1e9),('TB','Terabytes (1000)',1e12),('KiB','Kibibytes (1024)',1024),('MiB','Mebibytes (1024)',1048576),('GiB','Gibibytes (1024)',1073741824),('TiB','Tebibytes (1024)',1099511627776)],
   'Convert bytes, KB, MB, GB and TB in both decimal (1000) and binary (1024) units.'),
 'pressure': ('Pressure Converter', 'pressure-converter', 'Pa', [
   ('Pa','Pascals',1),('kPa','Kilopascals',1000),('bar','Bar',1e5),('psi','PSI',6894.757293168),('atm','Atmospheres',101325),('mmHg','mmHg',133.322387415)],
   'Convert PSI, bar, pascals, kilopascals, atmospheres and mmHg — handy for tyres and weather.'),
 'energy': ('Energy Converter', 'energy-converter', 'J', [
   ('J','Joules',1),('kJ','Kilojoules',1000),('cal','Calories',4.184),('kcal','Kilocalories',4184),('Wh','Watt Hours',3600),('kWh','Kilowatt Hours',3.6e6),('BTU','BTU',1055.05585262)],
   'Convert joules, calories, kilocalories, watt-hours, kWh and BTU.'),
 'power': ('Power Converter', 'power-converter', 'W', [
   ('W','Watts',1),('kW','Kilowatts',1000),('MW','Megawatts',1e6),('hp','Horsepower (Mechanical)',745.69987158227),('BTUh','BTU Per Hour',.29307107)],
   'Convert watts, kilowatts, horsepower and BTU per hour.'),
 'fuel': ('Fuel Economy Converter', 'fuel-economy-converter', 'kml', [
   ('kml','Kilometers Per Liter',None),('l100','Liters Per 100 km',('v=>100/v','x=>100/x',lambda v:100/v,lambda x:100/x)),('mpg','Miles Per Gallon (US)',.425143707),('mpguk','Miles Per Gallon (UK)',.354006189)],
   'Convert km per liter, liters per 100 km and miles per gallon (US and UK).'),
 'angle': ('Angle Converter', 'angle-converter', 'deg', [
   ('deg','Degrees',1),('rad','Radians',180/math.pi),('grad','Gradians',.9),('arcmin','Arcminutes',1/60),('arcsec','Arcseconds',1/3600),('turn','Turns',360)],
   'Convert degrees, radians, gradians, arcminutes and turns.'),
 'frequency': ('Frequency Converter', 'frequency-converter', 'Hz', [
   ('Hz','Hertz',1),('kHz','Kilohertz',1e3),('MHz','Megahertz',1e6),('GHz','Gigahertz',1e9),('rpm','Revolutions Per Minute',1/60)],
   'Convert hertz, kHz, MHz, GHz and RPM.'),
}

# ---- batch 3: more units for existing quantities and nine new quantities (appended so existing defaults keep their order) ----
def _add(k, units): Q[k] = Q[k][:3] + (Q[k][3] + units,) + Q[k][4:]
_add('length', [('dm','Decimeters',.1),('nm','Nanometers',1e-9),('ang','Angstroms',1e-10),('mil','Mils (Thou)',2.54e-5),('hand','Hands',.1016),('fathom','Fathoms',1.8288),('furlong','Furlongs',201.168),('league','Leagues',4828.032),('au','Astronomical Units',149597870700.0),('ly','Light Years',9.4607304725808e15)])
_add('weight', [('mcg','Micrograms',1e-9),('gr','Grains',6.479891e-5),('dr','Drams',.0017718451953125),('ozt','Troy Ounces',.0311034768),('quintal','Quintals',100),('ston','Short Tons (US)',907.18474),('lton','Long Tons (UK)',1016.0469088)])
_add('temperature', [('R','Rankine',('v=>(v-491.67)*5/9','c=>(c+273.15)*9/5',lambda v:(v-491.67)*5/9,lambda c:(c+273.15)*9/5))])
_add('volume', [('cc','Cubic Centimeters (cc)',.001),('cl','Centiliters',.01),('dl','Deciliters',.1),('mm3','Cubic Millimeters',1e-6),('yd3','Cubic Yards',764.554857984),('bbl','Oil Barrels',158.987294928),('ptuk','Pints (UK)',.56826125),('flozuk','Fluid Ounces (UK)',.0284130625)])
_add('speed', [('cms','Centimeters Per Second',.01),('kms','Kilometers Per Second',1000),('c','Speed Of Light',299792458.0)])
_add('time', [('us','Microseconds',1e-6),('ns','Nanoseconds',1e-9),('fn','Fortnights',1209600),('dec','Decades',315569520),('cen','Centuries',3155695200)])
_add('data', [('Kbit','Kilobits',125),('Mbit','Megabits',125000),('Gbit','Gigabits',1.25e8),('PB','Petabytes',1e15),('EB','Exabytes',1e18),('PiB','Pebibytes',1125899906842624)])
_add('pressure', [('MPa','Megapascals',1e6),('hPa','Hectopascals',100),('mbar','Millibars',100),('torr','Torr',133.3223684211),('inHg','Inches Of Mercury',3386.389),('kgcm2','Kg Per Square Cm',98066.5)])
_add('energy', [('MJ','Megajoules',1e6),('GJ','Gigajoules',1e9),('MWh','Megawatt Hours',3.6e9),('eV','Electronvolts',1.602176634e-19),('ftlb','Foot-Pounds',1.3558179483314),('therm','Therms (US)',105480400.0)])
_add('power', [('mW','Milliwatts',.001),('GW','Gigawatts',1e9),('PS','Metric Horsepower (PS)',735.49875),('TR','Tons Of Refrigeration',3516.8528420667)])
_add('angle', [('mrad','Milliradians',180/math.pi/1000)])
_add('frequency', [('THz','Terahertz',1e12)])
Q.update({
 'rate': ('Data Transfer Rate Converter', 'data-transfer-rate-converter', 'bps', [('bps','Bits Per Second',1),('kbps','Kilobits Per Second',1e3),('Mbps','Megabits Per Second',1e6),('Gbps','Gigabits Per Second',1e9),('KBs','Kilobytes Per Second',8e3),('MBs','Megabytes Per Second',8e6),('GBs','Gigabytes Per Second',8e9),('MiBs','Mebibytes Per Second',8388608)],
   'Convert internet and transfer speeds: bps, kbps, Mbps, Gbps and kilobytes, megabytes or gigabytes per second.'),
 'torque': ('Torque Converter', 'torque-converter', 'Nm', [('Nm','Newton Meters',1),('lbft','Pound-Feet',1.3558179483314),('lbin','Pound-Inches',.1129848290276),('kgfm','Kilogram-Force Meters',9.80665),('kgfcm','Kilogram-Force Centimeters',.0980665),('ozin','Ounce-Inches',.00706155181)],
   'Convert torque between newton meters, pound-feet, pound-inches and kilogram-force units for engines, bolts and motors.'),
 'force': ('Force Converter', 'force-converter', 'N', [('N','Newtons',1),('kN','Kilonewtons',1e3),('lbf','Pounds-Force',4.4482216152605),('kgf','Kilograms-Force',9.80665),('dyn','Dynes',1e-5),('ozf','Ounces-Force',.27801385095378)],
   'Convert force between newtons, kilonewtons, pounds-force, kilograms-force and dynes.'),
 'density': ('Density Converter', 'density-converter', 'kgm3', [('kgm3','Kilograms Per Cubic Meter',1),('gcm3','Grams Per Cubic Centimeter',1000),('gL','Grams Per Liter',1),('lbft3','Pounds Per Cubic Foot',16.01846337396),('lbgal','Pounds Per Gallon (US)',119.8264273169)],
   'Convert density between kg/m³, g/cm³, grams per liter, pounds per cubic foot and pounds per gallon.'),
 'flow': ('Flow Rate Converter', 'flow-rate-converter', 'lmin', [('lmin','Liters Per Minute',1),('ls','Liters Per Second',60),('m3h','Cubic Meters Per Hour',1000/60),('m3s','Cubic Meters Per Second',60000),('gpm','Gallons Per Minute (US)',3.785411784),('gph','Gallons Per Hour (US)',3.785411784/60),('cfm','Cubic Feet Per Minute',28.316846592)],
   'Convert flow rate between liters per minute, gallons per minute, cubic meters per hour and CFM for pumps, fans and pipes.'),
 'accel': ('Acceleration Converter', 'acceleration-converter', 'ms2', [('ms2','Meters Per Second Squared',1),('g','Standard Gravity (g)',9.80665),('fts2','Feet Per Second Squared',.3048),('gal','Gals (cm/s²)',.01)],
   'Convert acceleration between m/s², g-force, ft/s² and gals.'),
 'illum': ('Illuminance Converter', 'illuminance-converter', 'lx', [('lx','Lux',1),('fc','Foot-Candles',10.7639104167),('ph','Phots',10000)],
   'Convert light levels between lux, foot-candles and phots for photography, offices and grow lights.'),
 'charge': ('Electric Charge Converter', 'electric-charge-converter', 'C', [('C','Coulombs',1),('mAh','Milliamp Hours',3.6),('Ah','Amp Hours',3600)],
   'Convert battery and electric charge between milliamp hours, amp hours and coulombs.'),
 'typo': ('Typography Unit Converter', 'typography-unit-converter', 'px', [('px','Pixels',1),('pt','Points',96/72),('pc','Picas',16),('em','Em (16px Base)',16),('in','Inches (96 DPI)',96),('cm','Centimeters (96 DPI)',96/2.54),('mm','Millimeters (96 DPI)',96/25.4)],
   'Convert CSS and print units: pixels, points, picas, em, inches, centimeters and millimeters at the standard 96 DPI.'),
})
def _sg(l):
    w = l.split(' ')
    f = w[0]
    if f in ('Feet', 'feet'): f = 'Foot' if f[0] == 'F' else 'foot'
    elif f.lower().endswith('ches'): f = f[:-2]
    elif f.lower().endswith('s') and not f.lower().endswith(('ss', 'us')) and len(f) > 3: f = f[:-1]
    return ' '.join([f] + w[1:])
def js_units(units):
    out = []
    for k, label, f in units:
        if f is None: fj = '1'
        elif isinstance(f, tuple): fj = '{to:' + f[0] + ',from:' + f[1] + '}'
        else: fj = repr(float(f))
        out.append(f'[{json.dumps(k)},{json.dumps(label)},{fj}]')
    return '[' + ','.join(out) + ']'
def conv(units, v, a, b):
    U = {u[0]: u for u in units}
    def tb(v, k):
        f = U[k][2]; return v if f is None else f[2](v) if isinstance(f, tuple) else v * f
    def fb(v, k):
        f = U[k][2]; return v if f is None else f[3](v) if isinstance(f, tuple) else v / f
    return fb(tb(v, a), b)
def nice(x):
    if x == 0: return '0'
    a = abs(x)
    if a >= 1e9 or a < 1e-5: return f'{x:.6g}'
    s = f'{x:,.6f}'.rstrip('0').rstrip('.')
    return s

TOOLS = []
POP = {'length': 30, 'weight': 32, 'temperature': 28, 'area': 22, 'volume': 18, 'speed': 14, 'time': 14, 'data': 16}
for key, (name, slug, base, units, desc) in Q.items():
    first, second = units[2][0] if len(units) > 2 else units[0][0], units[4][0] if len(units) > 4 else units[1][0]
    TOOLS.append({'slug': slug, 'name': name, 'cat': 'units', 'kind': 'unit', 'pop': POP.get(key, 8), 'desc': desc,
      'kw': key + ' ' + ' '.join(u[1] for u in units),
      'cfg': '{units:' + js_units(units) + f',from:{json.dumps(first)},to:{json.dumps(second)}}}',
      'intro': [f'This {name.lower()} converts between {len(units)} units of {key}: ' + ', '.join(u[1] for u in units) + '.',
                'Type a value, pick the units, and the answer appears instantly. Open the full list to see your value in every unit at once — useful when you are not sure which unit you need.'],
      'faq': [(f'Which {key} units are supported?', ', '.join(u[1] for u in units) + '.'), ('How accurate are the conversions?', 'We use the official definitions of each unit (for example 1 inch = 2.54 cm exactly) and show up to six decimal places.')]})

PAIRS = [
 ('weight','kg','lb','kg-to-lbs','Kg To Lbs',40),('weight','lb','kg','lbs-to-kg','Lbs To Kg',40),('length','cm','in','cm-to-inches','Cm To Inches',38),('length','in','cm','inches-to-cm','Inches To Cm',38),
 ('length','ft','m','feet-to-meters','Feet To Meters',30),('length','m','ft','meters-to-feet','Meters To Feet',30),('length','km','mi','km-to-miles','Km To Miles',30),('length','mi','km','miles-to-km','Miles To Km',30),
 ('temperature','C','F','celsius-to-fahrenheit','Celsius To Fahrenheit',38),('temperature','F','C','fahrenheit-to-celsius','Fahrenheit To Celsius',38),('temperature','K','C','kelvin-to-celsius','Kelvin To Celsius',10),('temperature','C','K','celsius-to-kelvin','Celsius To Kelvin',10),
 ('length','mm','in','mm-to-inches','Mm To Inches',22),('length','in','mm','inches-to-mm','Inches To Mm',22),('length','ft','cm','feet-to-cm','Feet To Cm',22),('length','cm','ft','cm-to-feet','Cm To Feet',24),
 ('length','yd','m','yards-to-meters','Yards To Meters',12),('length','m','yd','meters-to-yards','Meters To Yards',10),('length','ft','in','feet-to-inches','Feet To Inches',14),('length','in','ft','inches-to-feet','Inches To Feet',14),
 ('length','mm','cm','mm-to-cm','Mm To Cm',12),('length','cm','mm','cm-to-mm','Cm To Mm',10),('length','m','cm','meters-to-cm','Meters To Cm',10),('length','km','m','km-to-meters','Km To Meters',8),('length','nmi','km','nautical-miles-to-km','Nautical Miles To Km',6),
 ('weight','g','oz','grams-to-ounces','Grams To Ounces',20),('weight','oz','g','ounces-to-grams','Ounces To Grams',20),('weight','tola','g','tola-to-grams','Tola To Grams',18),('weight','g','tola','grams-to-tola','Grams To Tola',16),
 ('weight','maund','kg','maund-to-kg','Maund To Kg',10),('weight','st','kg','stones-to-kg','Stones To Kg',12),('weight','kg','st','kg-to-stones','Kg To Stones',12),('weight','mg','g','mg-to-grams','Mg To Grams',10),('weight','g','kg','grams-to-kg','Grams To Kg',10),
 ('weight','lb','oz','lbs-to-ounces','Lbs To Ounces',10),('weight','oz','lb','ounces-to-lbs','Ounces To Lbs',10),('weight','ct','g','carats-to-grams','Carats To Grams',6),
 ('volume','L','gal','liters-to-gallons','Liters To Gallons',16),('volume','gal','L','gallons-to-liters','Gallons To Liters',16),('volume','ml','floz','ml-to-oz','Ml To Oz',16),('volume','floz','ml','oz-to-ml','Oz To Ml',16),
 ('volume','cup','ml','cups-to-ml','Cups To Ml',14),('volume','ml','cup','ml-to-cups','Ml To Cups',12),('volume','tbsp','ml','tablespoons-to-ml','Tablespoons To Ml',10),('volume','tsp','ml','teaspoons-to-ml','Teaspoons To Ml',10),
 ('volume','pt','L','pints-to-liters','Pints To Liters',6),('volume','qt','L','quarts-to-liters','Quarts To Liters',6),('volume','ft3','m3','cubic-feet-to-cubic-meters','Cubic Feet To Cubic Meters',8),('volume','L','ml','liters-to-ml','Liters To Ml',8),
 ('speed','kmh','mph','kmh-to-mph','Km/h To Mph',18),('speed','mph','kmh','mph-to-kmh','Mph To Km/h',18),('speed','kn','kmh','knots-to-kmh','Knots To Km/h',8),('speed','ms','kmh','ms-to-kmh','M/s To Km/h',8),
 ('area','ft2','m2','sq-ft-to-sq-m','Sq Ft To Sq M',18),('area','m2','ft2','sq-m-to-sq-ft','Sq M To Sq Ft',18),('area','ac','ha','acres-to-hectares','Acres To Hectares',12),('area','ha','ac','hectares-to-acres','Hectares To Acres',12),
 ('area','marla','ft2','marla-to-sq-ft','Marla To Sq Ft',20),('area','kanal','marla','kanal-to-marla','Kanal To Marla',16),('area','ac','kanal','acre-to-kanal','Acre To Kanal',14),('area','ft2','marla','sq-ft-to-marla','Sq Ft To Marla',16),('area','ac','ft2','acres-to-sq-ft','Acres To Sq Ft',10),
 ('data','MB','GB','mb-to-gb','MB To GB',14),('data','GB','MB','gb-to-mb','GB To MB',14),('data','KB','MB','kb-to-mb','KB To MB',12),('data','TB','GB','tb-to-gb','TB To GB',10),('data','GiB','GB','gib-to-gb','GiB To GB',6),
 ('pressure','psi','bar','psi-to-bar','Psi To Bar',12),('pressure','bar','psi','bar-to-psi','Bar To Psi',12),('pressure','kPa','psi','kpa-to-psi','Kpa To Psi',8),
 ('energy','kcal','kJ','kcal-to-kj','Kcal To Kj',10),('energy','kJ','kcal','kj-to-kcal','Kj To Kcal',10),('energy','kWh','J','kwh-to-joules','Kwh To Joules',4),
 ('power','hp','kW','hp-to-kw','Hp To Kw',12),('power','kW','hp','kw-to-hp','Kw To Hp',12),('power','W','BTUh','watts-to-btu','Watts To BTU/h',6),
 ('fuel','mpg','l100','mpg-to-l100km','Mpg To L/100km',8),('fuel','l100','mpg','l100km-to-mpg','L/100km To Mpg',6),('fuel','kml','l100','km-per-liter-to-l100km','Km/L To L/100km',6),
 ('angle','rad','deg','radians-to-degrees','Radians To Degrees',10),('angle','deg','rad','degrees-to-radians','Degrees To Radians',10),
 ('time','h','min','hours-to-minutes','Hours To Minutes',12),('time','min','h','minutes-to-hours','Minutes To Hours',12),('time','d','h','days-to-hours','Days To Hours',8),('time','s','min','seconds-to-minutes','Seconds To Minutes',8),('time','wk','d','weeks-to-days','Weeks To Days',6),('time','yr','d','years-to-days','Years To Days',6),
]
PAIRS += [
 ('length','m','in','meters-to-inches','Meters To Inches',10),('length','in','m','inches-to-meters','Inches To Meters',8),('length','mi','ft','miles-to-feet','Miles To Feet',8),('length','km','ft','km-to-feet','Km To Feet',6),('length','mm','m','mm-to-meters','Mm To Meters',6),('length','yd','ft','yards-to-feet','Yards To Feet',8),('length','ft','yd','feet-to-yards','Feet To Yards',6),('length','um','mm','microns-to-mm','Microns To Mm',4),('weight','kg','g','kg-to-grams','Kg To Grams',10),('weight','kg','oz','kg-to-ounces','Kg To Ounces',6),('weight','t','kg','tons-to-kg','Tons To Kg',8),('weight','kg','tola','kg-to-tola','Kg To Tola',8),('weight','tola','kg','tola-to-kg','Tola To Kg',6),('weight','kg','maund','kg-to-maund','Kg To Maund',8),('weight','g','ct','grams-to-carats','Grams To Carats',4),('weight','g','mg','grams-to-mg','Grams To Mg',6),('volume','ml','L','ml-to-liters','Ml To Liters',8),('volume','m3','L','cubic-meters-to-liters','Cubic Meters To Liters',6),('volume','L','floz','liters-to-oz','Liters To Oz',8),('volume','floz','L','oz-to-liters','Oz To Liters',6),('volume','cup','tbsp','cups-to-tablespoons','Cups To Tablespoons',8),('volume','tbsp','tsp','tablespoons-to-teaspoons','Tablespoons To Teaspoons',8),('volume','ml','tsp','ml-to-teaspoons','Ml To Teaspoons',6),('volume','gal','floz','gallons-to-oz','Gallons To Oz',4),('speed','ms','mph','ms-to-mph','M/s To Mph',4),('speed','kmh','kn','kmh-to-knots','Km/h To Knots',4),('speed','kmh','ms','kmh-to-ms','Km/h To M/s',6),('area','m2','marla','sq-m-to-marla','Sq M To Marla',10),('area','marla','m2','marla-to-sq-m','Marla To Sq M',8),('area','kanal','ft2','kanal-to-sq-ft','Kanal To Sq Ft',12),('area','ac','m2','acres-to-sq-m','Acres To Sq M',6),('area','ha','m2','hectares-to-sq-m','Hectares To Sq M',4),('area','km2','mi2','sq-km-to-sq-miles','Sq Km To Sq Miles',4),('area','yd2','ft2','sq-yards-to-sq-ft','Sq Yards To Sq Ft',8),('data','GB','TB','gb-to-tb','GB To TB',8),('data','MB','KB','mb-to-kb','MB To KB',6),('data','bit','B','bits-to-bytes','Bits To Bytes',4),('data','GB','GiB','gb-to-gib','GB To GiB',4),('pressure','atm','Pa','atm-to-pascal','Atm To Pascal',4),('pressure','mmHg','kPa','mmhg-to-kpa','MmHg To Kpa',4),('pressure','psi','kPa','psi-to-kpa','Psi To Kpa',6),('energy','cal','J','calories-to-joules','Calories To Joules',6),('energy','J','cal','joules-to-calories','Joules To Calories',4),('energy','kWh','BTU','kwh-to-btu','Kwh To BTU',4),('power','W','hp','watts-to-hp','Watts To Hp',6),('power','kW','W','kw-to-watts','Kw To Watts',6),('time','d','wk','days-to-weeks','Days To Weeks',6),('time','min','s','minutes-to-seconds','Minutes To Seconds',6),('time','mo','wk','months-to-weeks','Months To Weeks',4),('angle','deg','grad','degrees-to-gradians','Degrees To Gradians',2),('frequency','MHz','GHz','mhz-to-ghz','MHz To GHz',4),('frequency','rpm','Hz','rpm-to-hz','RPM To Hz',4),
]
PAIRS += [
 ('length','km','mi','kilometers-to-miles','Kilometers To Miles',8),('length','um','mm','micrometers-to-mm','Micrometers To Mm',4),('length','cm','m','cm-to-meters','Cm To Meters',10),('length','m','km','meters-to-km','Meters To Km',8),('length','ft','yd','feet-to-yards','Feet To Yards',6),('length','yd','ft','yards-to-feet','Yards To Feet',6),('length','ft','mi','feet-to-miles','Feet To Miles',6),('length','in','yd','inches-to-yards','Inches To Yards',4),('length','km','nmi','km-to-nautical-miles','Km To Nautical Miles',4),('length','mi','m','miles-to-meters','Miles To Meters',6),('length','m','mi','meters-to-miles','Meters To Miles',6),('length','ft','mm','feet-to-mm','Feet To Mm',6),('length','mm','ft','mm-to-feet','Mm To Feet',6),
 ('weight','kg','g','kg-to-grams','Kg To Grams',10),('weight','t','kg','tons-to-kg','Tons To Kg',8),('weight','kg','t','kg-to-tons','Kg To Tons',6),('weight','kg','oz','kg-to-ounces','Kg To Ounces',6),('weight','oz','kg','ounces-to-kg','Ounces To Kg',6),('weight','kg','maund','kg-to-maund','Kg To Maund',8),('weight','lb','g','lbs-to-grams','Lbs To Grams',8),('weight','g','lb','grams-to-lbs','Grams To Lbs',8),('weight','st','lb','stones-to-lbs','Stones To Lbs',8),('weight','lb','st','lbs-to-stones','Lbs To Stones',6),('weight','g','mg','grams-to-mg','Grams To Mg',6),('weight','g','ct','grams-to-carats','Grams To Carats',4),('weight','t','lb','tons-to-lbs','Tons To Lbs',4),
 ('area','m2','marla','sq-m-to-marla','Sq M To Marla',8),('area','marla','m2','marla-to-sq-m','Marla To Sq M',8),('area','kanal','ft2','kanal-to-sq-ft','Kanal To Sq Ft',10),('area','kanal','ac','kanal-to-acre','Kanal To Acre',8),('area','marla','kanal','marla-to-kanal','Marla To Kanal',8),('area','ac','m2','acres-to-sq-m','Acres To Sq M',6),('area','ha','m2','hectares-to-sq-m','Hectares To Sq M',6),('area','yd2','ft2','sq-yards-to-sq-ft','Sq Yards To Sq Ft',8),('area','ft2','yd2','sq-ft-to-sq-yards','Sq Ft To Sq Yards',8),('area','km2','mi2','sq-km-to-sq-miles','Sq Km To Sq Miles',6),('area','mi2','km2','sq-miles-to-sq-km','Sq Miles To Sq Km',6),('area','cm2','in2','sq-cm-to-sq-inches','Sq Cm To Sq Inches',4),('area','ha','kanal','hectare-to-kanal','Hectare To Kanal',6),('area','marla','yd2','marla-to-sq-yards','Marla To Sq Yards',6),
 ('volume','m3','L','cubic-meters-to-liters','Cubic Meters To Liters',6),('volume','L','m3','liters-to-cubic-meters','Liters To Cubic Meters',4),('volume','galuk','L','uk-gallons-to-liters','UK Gallons To Liters',6),('volume','L','galuk','liters-to-uk-gallons','Liters To UK Gallons',4),('volume','cup','tbsp','cups-to-tablespoons','Cups To Tablespoons',8),('volume','tbsp','tsp','tablespoons-to-teaspoons','Tablespoons To Teaspoons',8),('volume','tsp','tbsp','teaspoons-to-tablespoons','Teaspoons To Tablespoons',6),('volume','cup','floz','cups-to-ounces','Cups To Ounces',8),('volume','floz','cup','ounces-to-cups','Ounces To Cups',8),('volume','L','cup','liters-to-cups','Liters To Cups',6),('volume','cup','L','cups-to-liters','Cups To Liters',6),('volume','ml','tsp','ml-to-teaspoons','Ml To Teaspoons',6),('volume','ml','tbsp','ml-to-tablespoons','Ml To Tablespoons',6),('volume','gal','floz','gallons-to-ounces','Gallons To Ounces',4),('volume','m3','ft3','cubic-meters-to-cubic-feet','Cubic Meters To Cubic Feet',6),
 ('speed','ms','mph','ms-to-mph','M/s To Mph',4),('speed','kmh','ms','kmh-to-ms','Km/h To M/s',6),('speed','kmh','kn','kmh-to-knots','Km/h To Knots',4),('speed','mph','kn','mph-to-knots','Mph To Knots',4),('speed','mach','kmh','mach-to-kmh','Mach To Km/h',4),
 ('data','GB','TB','gb-to-tb','GB To TB',6),('data','MB','KB','mb-to-kb','MB To KB',6),('data','B','KB','bytes-to-kb','Bytes To KB',6),('data','bit','B','bits-to-bytes','Bits To Bytes',6),('data','GB','GiB','gb-to-gib','GB To GiB',4),('data','MiB','MB','mib-to-mb','MiB To MB',4),
 ('pressure','atm','bar','atm-to-bar','Atm To Bar',4),('pressure','bar','atm','bar-to-atm','Bar To Atm',4),('pressure','psi','kPa','psi-to-kpa','Psi To Kpa',6),('pressure','mmHg','kPa','mmhg-to-kpa','MmHg To Kpa',4),('pressure','Pa','psi','pascal-to-psi','Pascal To Psi',4),
 ('energy','J','cal','joules-to-calories','Joules To Calories',6),('energy','kWh','kJ','kwh-to-kj','Kwh To Kj',4),('energy','BTU','kWh','btu-to-kwh','BTU To Kwh',4),('energy','kWh','BTU','kwh-to-btu','Kwh To BTU',4),
 ('power','kW','W','kw-to-watts','Kw To Watts',4),('power','hp','W','hp-to-watts','Hp To Watts',6),('power','BTUh','W','btu-to-watts','BTU/h To Watts',6),
 ('frequency','rpm','Hz','rpm-to-hz','Rpm To Hz',4),('frequency','Hz','rpm','hz-to-rpm','Hz To Rpm',4),('frequency','MHz','GHz','mhz-to-ghz','MHz To GHz',4),('frequency','GHz','MHz','ghz-to-mhz','GHz To MHz',4),
 ('time','yr','d','years-to-days','Years To Days',6),('time','d','wk','days-to-weeks','Days To Weeks',6),('time','mo','d','months-to-days','Months To Days',6),('time','h','s','hours-to-seconds','Hours To Seconds',6),('time','ms','s','milliseconds-to-seconds','Milliseconds To Seconds',6),('time','d','min','days-to-minutes','Days To Minutes',4),('time','wk','h','weeks-to-hours','Weeks To Hours',4),
 ('angle','deg','grad','degrees-to-gradians','Degrees To Gradians',2),('angle','turn','deg','turns-to-degrees','Turns To Degrees',2),('angle','arcmin','deg','arcminutes-to-degrees','Arcminutes To Degrees',2),
]

# ---- batch 2 of pairs: written as "from>to" per quantity; names come from _NM; pairs that already exist are dropped ----
_NM = {
 'length': {'mm': 'Mm', 'cm': 'Cm', 'm': 'Meters', 'km': 'Km', 'in': 'Inches', 'ft': 'Feet', 'yd': 'Yards', 'mi': 'Miles', 'nmi': 'Nautical Miles', 'um': 'Micrometers'},
 'weight': {'mg': 'Mg', 'g': 'Grams', 'kg': 'Kg', 't': 'Tons', 'oz': 'Ounces', 'lb': 'Lbs', 'st': 'Stones', 'tola': 'Tola', 'maund': 'Maund', 'ct': 'Carats'},
 'temperature': {'C': 'Celsius', 'F': 'Fahrenheit', 'K': 'Kelvin'},
 'area': {'mm2': 'Sq Mm', 'cm2': 'Sq Cm', 'm2': 'Sq M', 'km2': 'Sq Km', 'in2': 'Sq Inches', 'ft2': 'Sq Ft', 'yd2': 'Sq Yards', 'ac': 'Acres', 'ha': 'Hectares', 'mi2': 'Sq Miles', 'marla': 'Marla', 'kanal': 'Kanal'},
 'volume': {'ml': 'Ml', 'L': 'Liters', 'm3': 'Cubic Meters', 'tsp': 'Teaspoons', 'tbsp': 'Tablespoons', 'floz': 'Fl Oz', 'cup': 'Cups', 'pt': 'Pints', 'qt': 'Quarts', 'gal': 'Gallons', 'galuk': 'UK Gallons', 'in3': 'Cubic Inches', 'ft3': 'Cubic Feet'},
 'speed': {'ms': 'Meters Per Second', 'kmh': 'Kmh', 'mph': 'Mph', 'kn': 'Knots', 'fts': 'Feet Per Second', 'mach': 'Mach'},
 'time': {'ms': 'Milliseconds', 's': 'Seconds', 'min': 'Minutes', 'h': 'Hours', 'd': 'Days', 'wk': 'Weeks', 'mo': 'Months', 'yr': 'Years'},
 'data': {'bit': 'Bits', 'B': 'Bytes', 'KB': 'KB', 'MB': 'MB', 'GB': 'GB', 'TB': 'TB', 'KiB': 'KiB', 'MiB': 'MiB', 'GiB': 'GiB', 'TiB': 'TiB'},
 'pressure': {'Pa': 'Pascal', 'kPa': 'KPa', 'bar': 'Bar', 'psi': 'PSI', 'atm': 'Atm', 'mmHg': 'MmHg'},
 'energy': {'J': 'Joules', 'kJ': 'KJ', 'cal': 'Calories', 'kcal': 'Kcal', 'Wh': 'Watt Hours', 'kWh': 'KWh', 'BTU': 'BTU'},
 'power': {'W': 'Watts', 'kW': 'KW', 'MW': 'Megawatts', 'hp': 'HP', 'BTUh': 'BTU Per Hour'},
 'fuel': {'kml': 'Km Per Liter', 'l100': 'L100km', 'mpg': 'MPG', 'mpguk': 'UK MPG'},
 'angle': {'deg': 'Degrees', 'rad': 'Radians', 'grad': 'Gradians', 'arcmin': 'Arcminutes', 'arcsec': 'Arcseconds', 'turn': 'Turns'},
 'frequency': {'Hz': 'Hz', 'kHz': 'KHz', 'MHz': 'MHz', 'GHz': 'GHz', 'rpm': 'RPM'},
}
_MORE = {
 'length': 'ft>km km>yd yd>km yd>in yd>mi mi>yd m>mm m>nmi nmi>m nmi>mi mi>nmi in>um um>in mm>um um>cm cm>um km>cm ft>nmi nmi>ft m>um um>m yd>cm cm>yd yd>mm mm>yd mi>in',
 'weight': 'mg>kg kg>mg mg>oz oz>mg g>t t>g lb>t tola>oz oz>tola maund>lb lb>maund maund>t t>maund ct>mg mg>ct ct>oz oz>ct kg>ct ct>kg lb>tola tola>lb st>oz oz>st st>g g>st t>st st>t',
 'temperature': 'F>K K>F',
 'area': 'm2>yd2 yd2>m2 m2>ac m2>ha ft2>ac ft2>in2 in2>ft2 in2>cm2 cm2>m2 m2>cm2 mm2>cm2 cm2>mm2 km2>ha ha>km2 km2>ac ac>km2 mi2>ac ac>mi2 ha>ft2 ft2>ha yd2>ac ac>yd2 yd2>marla kanal>m2 m2>kanal kanal>yd2 yd2>kanal ha>marla marla>ac ac>marla kanal>ha mm2>in2 in2>mm2 m2>km2 km2>m2',
 'volume': 'L>pt L>qt pt>ml ml>pt qt>ml ml>qt qt>gal gal>qt pt>qt qt>pt pt>cup cup>pt cup>qt qt>cup cup>gal gal>cup gal>pt pt>gal tsp>cup cup>tsp tbsp>cup tbsp>floz floz>tbsp floz>tsp tsp>floz floz>gal floz>pt pt>floz floz>qt qt>floz gal>galuk galuk>gal gal>ml ml>gal gal>m3 m3>gal gal>ft3 ft3>gal ft3>L L>ft3 in3>ml ml>in3 in3>L L>in3 in3>ft3 ft3>in3 in3>gal gal>in3',
 'speed': 'mph>ms kn>mph kn>ms ms>kn fts>ms ms>fts fts>mph mph>fts fts>kmh kmh>fts mach>mph mph>mach kmh>mach mach>ms mach>kn',
 'time': 's>ms s>h h>d min>d d>s d>mo d>yr wk>mo wk>yr wk>min wk>s mo>yr yr>mo yr>wk yr>h yr>min yr>s mo>h h>wk h>yr s>d ms>min min>ms h>ms mo>min mo>s min>wk s>wk s>yr min>yr',
 'data': 'B>bit bit>KB KB>bit bit>MB MB>bit KB>B B>MB MB>B B>GB GB>B KB>GB GB>KB MB>TB TB>MB KB>KiB KiB>KB MB>MiB GiB>MiB MiB>GiB KiB>MiB MiB>KiB TB>TiB TiB>TB TiB>GiB GiB>TiB GB>MiB MiB>GB bit>GB GB>bit TB>KB',
 'pressure': 'psi>Pa psi>atm atm>psi atm>kPa kPa>atm kPa>bar bar>kPa bar>Pa Pa>bar Pa>kPa kPa>Pa Pa>atm mmHg>psi psi>mmHg mmHg>atm atm>mmHg mmHg>bar bar>mmHg kPa>mmHg',
 'energy': 'J>kJ kJ>J J>kcal kcal>J cal>kcal kcal>cal kJ>cal cal>kJ J>Wh Wh>J Wh>kWh kWh>Wh kWh>kcal kcal>kWh BTU>J J>BTU BTU>kJ kJ>BTU BTU>kcal kcal>BTU kJ>kWh J>kWh BTU>Wh Wh>BTU kcal>Wh Wh>kcal Wh>kJ kJ>Wh',
 'power': 'W>kW W>MW MW>W kW>MW MW>kW kW>BTUh BTUh>kW hp>BTUh BTUh>hp MW>hp',
 'fuel': 'kml>mpg mpg>kml l100>kml mpguk>l100 l100>mpguk mpg>mpguk mpguk>mpg kml>mpguk mpguk>kml',
 'angle': 'grad>deg rad>grad grad>rad deg>arcmin deg>arcsec arcsec>deg arcmin>arcsec arcsec>arcmin deg>turn rad>turn turn>rad rad>arcsec rad>arcmin arcmin>rad',
 'frequency': 'Hz>kHz kHz>Hz Hz>MHz MHz>Hz kHz>MHz MHz>kHz Hz>GHz GHz>Hz kHz>GHz GHz>kHz',
}
_have = {(p[0], p[1], p[2]) for p in PAIRS}; _slugs = {p[3] for p in PAIRS}
for _k, _ps in _MORE.items():
    for _p in _ps.split():
        _a, _b = _p.split('>')
        if (_k, _a, _b) in _have: continue
        _n = f'{_NM[_k][_a]} To {_NM[_k][_b]}'; _s = _n.lower().replace(' ', '-')
        assert _s not in _slugs, _s
        PAIRS.append((_k, _a, _b, _s, _n, 5)); _have.add((_k, _a, _b)); _slugs.add(_s)

_NM2 = {
 'length': {'dm': 'Decimeters', 'nm': 'Nanometers', 'ang': 'Angstroms', 'mil': 'Mils', 'hand': 'Hands', 'fathom': 'Fathoms', 'furlong': 'Furlongs', 'league': 'Leagues', 'au': 'AU', 'ly': 'Light Years'},
 'weight': {'mcg': 'Mcg', 'gr': 'Grains', 'dr': 'Drams', 'ozt': 'Troy Ounces', 'quintal': 'Quintals', 'ston': 'Short Tons', 'lton': 'Long Tons'},
 'temperature': {'R': 'Rankine'},
 'volume': {'cc': 'Cc', 'cl': 'Cl', 'dl': 'Dl', 'mm3': 'Cubic Mm', 'yd3': 'Cubic Yards', 'bbl': 'Barrels', 'ptuk': 'UK Pints', 'flozuk': 'UK Fl Oz'},
 'speed': {'cms': 'Cm Per Second', 'kms': 'Km Per Second', 'c': 'Speed Of Light'},
 'time': {'us': 'Microseconds', 'ns': 'Nanoseconds', 'fn': 'Fortnights', 'dec': 'Decades', 'cen': 'Centuries'},
 'data': {'Kbit': 'Kilobits', 'Mbit': 'Megabits', 'Gbit': 'Gigabits', 'PB': 'PB', 'EB': 'EB', 'PiB': 'PiB'},
 'pressure': {'MPa': 'MPa', 'hPa': 'HPa', 'mbar': 'Mbar', 'torr': 'Torr', 'inHg': 'InHg', 'kgcm2': 'Kg Cm2'},
 'energy': {'MJ': 'MJ', 'GJ': 'GJ', 'MWh': 'MWh', 'eV': 'EV', 'ftlb': 'Foot Pounds', 'therm': 'Therms'},
 'power': {'mW': 'Milliwatts', 'GW': 'Gigawatts', 'PS': 'PS', 'TR': 'Tons Of Refrigeration'},
 'angle': {'mrad': 'Milliradians'}, 'frequency': {'THz': 'THz'},
 'rate': {'bps': 'Bps', 'kbps': 'Kbps', 'Mbps': 'Mbps', 'Gbps': 'Gbps', 'KBs': 'KB Per Second', 'MBs': 'MB Per Second', 'GBs': 'GB Per Second', 'MiBs': 'MiB Per Second'},
 'torque': {'Nm': 'Nm', 'lbft': 'Lb Ft', 'lbin': 'Lb In', 'kgfm': 'Kgf M', 'kgfcm': 'Kgf Cm', 'ozin': 'Oz In'},
 'force': {'N': 'Newtons', 'kN': 'Kilonewtons', 'lbf': 'Lbf', 'kgf': 'Kgf', 'dyn': 'Dynes', 'ozf': 'Ounces Force'},
 'density': {'kgm3': 'Kg M3', 'gcm3': 'G Cm3', 'gL': 'Grams Per Liter', 'lbft3': 'Lb Ft3', 'lbgal': 'Lb Per Gallon'},
 'flow': {'lmin': 'Liters Per Minute', 'ls': 'Liters Per Second', 'm3h': 'M3 Per Hour', 'm3s': 'M3 Per Second', 'gpm': 'GPM', 'gph': 'GPH', 'cfm': 'CFM'},
 'accel': {'ms2': 'M S2', 'g': 'G Force', 'fts2': 'Ft S2', 'gal': 'Gal Acceleration'},
 'illum': {'lx': 'Lux', 'fc': 'Foot Candles', 'ph': 'Phots'},
 'charge': {'C': 'Coulombs', 'mAh': 'MAh', 'Ah': 'Ah'},
 'typo': {'px': 'Px', 'pt': 'Pt', 'pc': 'Picas', 'em': 'Em', 'in': 'Inches', 'cm': 'Cm', 'mm': 'Mm'},
}
for _k, _v in _NM2.items(): _NM.setdefault(_k, {}).update(_v)
_MORE2 = {
 'length': 'dm>cm cm>dm dm>m m>dm nm>m m>nm nm>um um>nm nm>mm ang>nm nm>ang mil>mm mm>mil mil>in in>mil mil>um um>mil hand>cm cm>hand hand>in hand>ft fathom>ft ft>fathom fathom>m m>fathom furlong>mi mi>furlong furlong>m furlong>km league>mi league>km au>km km>au au>mi ly>km km>ly ly>au ly>mi',
 'weight': 'mcg>mg mg>mcg mcg>g g>mcg gr>g g>gr gr>mg mg>gr gr>oz dr>g g>dr dr>oz oz>dr ozt>g g>ozt ozt>oz oz>ozt ozt>kg kg>ozt quintal>kg kg>quintal quintal>t t>quintal quintal>lb ston>kg kg>ston ston>t t>ston ston>lb lb>ston lton>kg kg>lton lton>t t>lton lton>ston ston>lton lton>lb',
 'temperature': 'R>C C>R R>F F>R R>K K>R',
 'volume': 'cc>ml ml>cc cc>L L>cc cc>floz floz>cc cc>in3 in3>cc cc>tsp cl>ml ml>cl cl>L L>cl cl>floz dl>ml ml>dl dl>L L>dl dl>cup cup>dl mm3>ml mm3>cc yd3>m3 m3>yd3 yd3>ft3 ft3>yd3 yd3>L yd3>gal bbl>L L>bbl bbl>gal gal>bbl bbl>m3 m3>bbl ptuk>ml ml>ptuk ptuk>L L>ptuk ptuk>pt pt>ptuk flozuk>ml ml>flozuk flozuk>floz floz>flozuk',
 'speed': 'cms>ms ms>cms cms>kmh kms>kmh kmh>kms kms>mph kms>ms c>kms c>kmh c>mph c>ms',
 'time': 'us>ms ms>us us>s s>us ns>us us>ns ns>ms ms>ns ns>s s>ns fn>d d>fn fn>wk dec>yr yr>dec cen>yr yr>cen cen>dec dec>d',
 'data': 'Kbit>KB KB>Kbit Mbit>MB MB>Mbit Mbit>Kbit Kbit>Mbit Gbit>GB GB>Gbit Gbit>Mbit Mbit>Gbit Mbit>GB bit>Kbit PB>TB TB>PB PB>GB GB>PB EB>PB PB>EB EB>TB PiB>TiB TiB>PiB PiB>PB PB>PiB',
 'pressure': 'MPa>psi psi>MPa MPa>bar bar>MPa MPa>kPa kPa>MPa MPa>Pa Pa>MPa MPa>atm hPa>Pa Pa>hPa hPa>mbar hPa>inHg inHg>hPa hPa>mmHg mmHg>hPa hPa>psi hPa>atm mbar>psi psi>mbar mbar>bar bar>mbar mbar>kPa mbar>inHg inHg>mbar torr>atm atm>torr torr>Pa torr>psi psi>torr torr>mmHg torr>kPa inHg>psi psi>inHg inHg>mmHg mmHg>inHg inHg>kPa kPa>inHg inHg>atm kgcm2>psi psi>kgcm2 kgcm2>bar bar>kgcm2 kgcm2>kPa kgcm2>MPa',
 'energy': 'MJ>kWh kWh>MJ MJ>J MJ>kJ kJ>MJ MJ>kcal MJ>BTU GJ>kWh kWh>GJ GJ>MJ MJ>GJ GJ>MWh MWh>GJ MWh>kWh kWh>MWh MWh>MJ eV>J J>eV ftlb>J J>ftlb ftlb>kJ ftlb>BTU therm>kWh kWh>therm therm>BTU BTU>therm therm>MJ',
 'power': 'mW>W W>mW GW>MW MW>GW GW>kW PS>hp hp>PS PS>kW kW>PS TR>kW kW>TR TR>BTUh BTUh>TR TR>hp',
 'angle': 'mrad>deg deg>mrad mrad>rad rad>mrad',
 'frequency': 'THz>GHz GHz>THz THz>Hz',
 'rate': 'Mbps>MBs MBs>Mbps kbps>Mbps Mbps>kbps Gbps>Mbps Mbps>Gbps kbps>KBs KBs>kbps Mbps>KBs KBs>Mbps Gbps>MBs MBs>Gbps Gbps>GBs bps>kbps kbps>bps bps>Mbps MBs>KBs KBs>MBs MiBs>Mbps Mbps>MiBs MiBs>MBs',
 'torque': 'Nm>lbft lbft>Nm Nm>lbin lbin>Nm lbft>lbin lbin>lbft Nm>kgfm kgfm>Nm Nm>kgfcm kgfcm>Nm kgfcm>lbin lbin>kgfcm kgfm>lbft lbft>kgfm ozin>Nm Nm>ozin ozin>lbin',
 'force': 'N>lbf lbf>N N>kgf kgf>N kN>lbf lbf>kN kN>N N>kN kN>kgf kgf>kN kgf>lbf lbf>kgf N>dyn dyn>N ozf>N',
 'density': 'kgm3>gcm3 gcm3>kgm3 kgm3>lbft3 lbft3>kgm3 gcm3>lbft3 lbft3>gcm3 lbgal>kgm3 kgm3>lbgal lbgal>gcm3 gL>kgm3 gL>gcm3',
 'flow': 'lmin>gpm gpm>lmin lmin>m3h m3h>lmin lmin>ls ls>lmin lmin>cfm cfm>lmin gpm>m3h m3h>gpm cfm>m3h m3h>cfm gpm>cfm cfm>gpm gph>gpm gpm>gph gph>lmin ls>m3h m3h>ls ls>gpm m3s>m3h m3s>cfm',
 'accel': 'g>ms2 ms2>g fts2>ms2 ms2>fts2 g>fts2 gal>ms2',
 'illum': 'lx>fc fc>lx',
 'charge': 'mAh>Ah Ah>mAh mAh>C C>mAh Ah>C C>Ah',
 'typo': 'px>pt pt>px px>em em>px px>in in>px px>cm cm>px px>mm mm>px pt>mm mm>pt pt>em em>pt pt>in in>pt pc>px px>pc pc>pt pt>pc',
}
_MORE = dict(_MORE2)
_have = {(p[0], p[1], p[2]) for p in PAIRS}; _slugs = {p[3] for p in PAIRS}
for _k, _ps in _MORE.items():
    for _p in _ps.split():
        _a, _b = _p.split('>')
        if (_k, _a, _b) in _have: continue
        _n = f'{_NM[_k][_a]} To {_NM[_k][_b]}'; _s = _n.lower().replace(' ', '-')
        assert _s not in _slugs, _s
        PAIRS.append((_k, _a, _b, _s, _n, 3)); _have.add((_k, _a, _b)); _slugs.add(_s)
# ---- batch 4: fill in every remaining pair between the everyday units of each quantity ----
_COMMON = {'length': 'mm cm m km in ft yd mi', 'weight': 'mg g kg t oz lb st', 'volume': 'ml L tsp tbsp floz cup pt qt gal', 'area': 'cm2 m2 km2 in2 ft2 yd2 ac ha', 'time': 's min h d wk mo yr', 'data': 'B KB MB GB TB', 'speed': 'ms kmh mph kn', 'pressure': 'kPa bar psi atm', 'energy': 'J kJ cal kcal kWh'}
for _k, _us in _COMMON.items():
    _us = _us.split()
    for _a in _us:
        for _b in _us:
            if _a == _b or (_k, _a, _b) in _have: continue
            _n = f'{_NM[_k][_a]} To {_NM[_k][_b]}'; _s = _n.lower().replace(' ', '-')
            if _s in _slugs: continue
            PAIRS.append((_k, _a, _b, _s, _n, 2)); _have.add((_k, _a, _b)); _slugs.add(_s)
_seen = set(); PAIRS = [p for p in PAIRS if not (p[3] in _seen or _seen.add(p[3]))]
VALS = [0.1, 0.25, 0.5, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 15, 20, 25, 30, 40, 50, 75, 100, 250, 500, 1000]
for key, a, b, slug, name, pop in PAIRS:
    qname, qslug, base, units, _ = Q[key]
    U = {u[0]: u for u in units}
    la, lb_ = U[a][1], U[b][1]
    one = conv(units, 1, a, b)
    vals = VALS if key != 'temperature' else [-40, -20, -10, 0, 10, 20, 25, 30, 35, 37, 40, 50, 60, 70, 80, 90, 100, 150, 200]
    rows = ''.join(f'<tr><td class="n">{nice(v)} {la}</td><td class="n"><b>{nice(conv(units, v, a, b))}</b> {lb_}</td></tr>' for v in vals)
    linear = not isinstance(U[a][2], tuple) and not isinstance(U[b][2], tuple)
    if linear:
        formula = f'{lb_} = {la} × {nice(one)}' if one >= 1 else f'{lb_} = {la} ÷ {nice(1/one)}'
    else:
        formula = {('C','F'): '°F = °C × 9/5 + 32', ('F','C'): '°C = (°F − 32) × 5/9', ('K','C'): '°C = K − 273.15', ('C','K'): 'K = °C + 273.15', ('mpg','l100'): 'L/100km = 235.215 ÷ mpg (US)', ('l100','mpg'): 'mpg (US) = 235.215 ÷ L/100km', ('kml','l100'): 'L/100km = 100 ÷ km/L', ('R','C'): '°C = (°R − 491.67) × 5/9', ('C','R'): '°R = (°C + 273.15) × 9/5', ('R','F'): '°F = °R − 459.67', ('F','R'): '°R = °F + 459.67', ('R','K'): 'K = °R × 5/9', ('K','R'): '°R = K × 9/5', ('F','K'): 'K = (°F − 32) × 5/9 + 273.15', ('K','F'): '°F = (K − 273.15) × 9/5 + 32'}.get((a, b), '')
    ex = 10 if key != 'temperature' else 30
    TOOLS.append({'slug': slug, 'name': name.replace(' To ', ' To ') + ' Converter', 'cat': 'units', 'kind': 'unit', 'pop': pop, 'rel': [qslug],
      'desc': f'Convert {la.lower()} to {lb_.lower()} instantly. 1 {_sg(la)} = {nice(one)} {lb_.lower()}.' if linear else f'Convert {la} to {lb_} instantly, with the formula and a ready table.',
      'kw': f'{a} {b} {la} {lb_} {name}',
      'cfg': '{units:' + js_units(units) + f',from:{json.dumps(a)},to:{json.dumps(b)}}}',
      'formula': formula,
      'intro': [f'Use this converter to change {la.lower()} into {lb_.lower()}. Enter any number and the result appears as you type — you can also swap the direction or switch to any other {key} unit.',
                f'For example, {nice(ex)} {la.lower()} is {nice(conv(units, ex, a, b))} {lb_.lower()}. The table below lists the values people look up most often.'],
      'extra': f'<h2>{la} To {lb_} Table</h2><div class="tbl"><table><thead><tr><th class="n">{la}</th><th class="n">{lb_}</th></tr></thead><tbody>{rows}</tbody></table></div>',
      'faq': ([(f'How many {lb_.lower()} are in one {_sg(la.lower())}?', f'One {_sg(la.lower())} equals {nice(one)} {lb_.lower()}.'), (f'How do I convert {la.lower()} to {lb_.lower()}?', f'Use the formula {formula}. Or just type the value above and the tool does it for you.')] if linear else [(f'How do I convert {la} to {lb_}?', f'Use the formula {formula}.')]) +
             ([('How big is a marla?', 'This converter uses the standard marla of 272.25 square feet (30.25 square yards). Some areas use 225 square feet — check what your local land record uses.')] if 'marla' in (a, b) or 'kanal' in (a, b) else []) +
             ([('How much is one tola?', 'One tola is 11.6638 grams, the standard used for gold across South Asia.')] if 'tola' in (a, b) else [])})

_DESC = {
 'gallons-to-oz': 'Gallons to oz converter: turn US gallons into fluid ounces for recipes, water intake and bottle sizes. 1 gallon = 128 fl oz.',
 'kilometers-to-miles': 'Change kilometers into miles for road trips, running and maps, with a ready km to miles chart. 1 kilometer = 0.621371 miles.',
 'microns-to-mm': 'Microns to mm converter for filters, coatings and machining tolerances. 1 micron (µm) = 0.001 millimeters.',
}
for _t in TOOLS:
    if _t['slug'] in _DESC: _t['desc'] = _DESC[_t['slug']]
