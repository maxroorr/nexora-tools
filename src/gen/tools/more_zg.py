"""Batch 25: everyday organisers — planners, trackers, logs and lists that other sites sell as apps. One fast engine,
everything saved privately in the browser, with totals, sorting, CSV download and printing."""
import json
from tools._h import X

ONE = '<div class="pane" style="grid-column:1/-1" id="box"></div>'
TRK = r"""const P=NT,C=__CFG__,K='trk.'+C.key;let R=P.store.get(K,[])||[],sk='',sd=1,arm=0;const sv=()=>P.store.set(K,R),num=x=>+x||0,box=P.$('#box'),today=()=>{const d=new Date();return d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0')};
const F={count:()=>R.length,sum:a=>R.reduce((s,r)=>s+num(r[a]),0),done:a=>R.filter(r=>r[a]).length+' Of '+R.length,sumoff:(a,b)=>R.filter(r=>!r[b]).reduce((s,r)=>s+num(r[a]),0),sumon:(a,b)=>R.filter(r=>r[b]).reduce((s,r)=>s+num(r[a]),0),diff:(a,b)=>F.sum(a)-F.sum(b),pct:(a,b)=>F.sum(b)?F.sum(a)/F.sum(b)*100:0,mul:(a,b)=>R.reduce((s,r)=>s+num(r[a])*num(r[b]),0),next:a=>{const t=today(),d=R.map(r=>r[a]).filter(x=>x&&x>=t).sort()[0];return d?new Date(d+'T00:00').toLocaleDateString('en-GB',{day:'numeric',month:'short',year:'numeric'})+' ('+Math.round((new Date(d+'T00:00')-new Date(t+'T00:00'))/864e5)+' Days)':'—'},is:(a,v)=>R.filter(r=>r[a]===v).length,sumis:(a,b,v)=>R.filter(r=>r[b]===v).reduce((s,r)=>s+num(r[a]),0),lean:(a,b)=>{const p=F.sumis(a,b,'Pro'),c=F.sumis(a,b,'Con');return p===c?'Balanced':p>c?'Leaning Yes (+'+P.fmt(p-c,1)+')':'Leaning No (−'+P.fmt(c-p,1)+')'},avg:a=>R.length?F.sum(a)/R.length:0,x12:a=>F.sum(a)*12,best:(a,b,n)=>{let m=null;R.forEach(r=>{const u=num(r[a])/(num(r[b])||1);if(num(r[a])>0&&(!m||u<m.u))m={u,n:r[n]}});return m?(m.n||'Item')+' ('+P.fmt(m.u,3)+' Each)':'—'}};
const show=v=>typeof v==='number'?P.fmt(v,2):v;
const inp=(c,v,i)=>{const a='data-k="'+c.k+'"'+(i>=0?' data-i="'+i+'"':'')+' aria-label="'+P.esc(c.l)+'"';if(c.t==='sel')return '<select class="inp" '+a+'>'+c.o.map(o=>'<option'+(o===v?' selected':'')+'>'+P.esc(o)+'</option>').join('')+'</select>';if(c.t==='chk')return '<input type="checkbox" '+a+(v?' checked':'')+'>';return '<input class="inp" '+a+' type="'+(c.t==='num'?'number':c.t==='date'?'date':c.t==='time'?'time':'text')+'"'+(c.t==='num'?' step="any"':'')+' value="'+P.esc(v==null?'':String(v))+'"'+(i>=0?'':' placeholder="'+P.esc(c.p||c.l)+'"')+'>'};
box.innerHTML='<form class="trk-add" id="add">'+C.cols.filter(c=>c.t!=='chk').map(c=>'<label class="fld"><span>'+P.esc(c.l)+'</span>'+inp(c,c.t==='date'&&c.d?today():c.t==='sel'?c.o[0]:'',-1)+'</label>').join('')+'<button class="btn">Add</button></form><div class="trk-sum" id="sum"></div><div class="trk-w"><table class="trk"><thead><tr>'+C.cols.map(c=>'<th data-s="'+c.k+'">'+P.esc(c.l)+'</th>').join('')+'<th></th></tr></thead><tbody id="tb"></tbody></table></div><p class="empty" id="none" hidden>Nothing here yet. Fill in the boxes above and press Add, or load an example to see how it works.</p><div class="row" style="margin-top:14px"><button class="btn ghost sm" type="button" id="ex">Load Example</button><button class="btn ghost sm" type="button" id="csv">Download CSV</button><button class="btn ghost sm" type="button" id="pr">Print</button>'+(C.cols.some(c=>c.t==='chk')?'<button class="btn ghost sm" type="button" id="rt">Remove Ticked</button>':'')+'<button class="btn ghost sm" type="button" id="ca">Clear All</button></div><p class="small mute" style="margin-top:10px">Saved automatically in this browser on this device. Nothing is uploaded.</p>';
const sum=()=>{P.$('#sum',box).innerHTML=C.sum.map(s=>{const v=F[s[1]](s[2],s[3],s[4]);return '<div><span>'+P.esc(s[0])+'</span><b>'+(s[5]||'')+show(v)+(s[1]==='pct'?'%':'')+'</b></div>'}).join('')};
const draw=()=>{P.$('#tb',box).innerHTML=R.map((r,i)=>'<tr'+(C.cols.some(c=>c.t==='chk'&&r[c.k])?' class="ok"':'')+'>'+C.cols.map(c=>'<td data-l="'+P.esc(c.l)+'">'+inp(c,r[c.k],i)+'</td>').join('')+'<td><button type="button" class="trk-x" data-x="'+i+'" aria-label="Remove row">Remove</button></td></tr>').join('');P.$('#none',box).hidden=!!R.length;P.$('#ex',box).hidden=!!R.length;sum()};
P.$('#add',box).onsubmit=e=>{e.preventDefault();const r={};let any=false;C.cols.forEach(c=>{if(c.t==='chk'){r[c.k]=false;return}const el=e.target.querySelector('[data-k="'+c.k+'"]');r[c.k]=c.t==='num'?(el.value===''?'':+el.value):el.value.trim();if(c.t!=='sel'&&c.t!=='date'&&r[c.k]!=='')any=true});if(!any){P.toast('Type Something First');return}R.push(r);sv();draw();C.cols.forEach(c=>{if(c.t==='text'||c.t==='num'||c.t==='time'){const el=e.target.querySelector('[data-k="'+c.k+'"]');if(el)el.value=''}});e.target.querySelector('.inp').focus()};
box.addEventListener('change',e=>{const el=e.target;if(el.dataset.i==null)return;const c=C.cols.find(x=>x.k===el.dataset.k),r=R[+el.dataset.i];if(!r)return;r[c.k]=c.t==='chk'?el.checked:c.t==='num'?(el.value===''?'':+el.value):el.value;sv();if(c.t==='chk')el.closest('tr').classList.toggle('ok',C.cols.some(x=>x.t==='chk'&&r[x.k]));sum()});
box.addEventListener('click',e=>{const b=e.target.closest('button,th');if(!b)return;if(b.dataset.x){R.splice(+b.dataset.x,1);sv();draw()}else if(b.dataset.s){const k=b.dataset.s;sd=sk===k?-sd:1;sk=k;R.sort((x,y)=>{const a=x[k],c=y[k];return(typeof a==='number'&&typeof c==='number'?a-c:String(a==null?'':a).localeCompare(String(c==null?'':c),undefined,{numeric:true}))*sd});sv();draw()}else if(b.id==='ex'){R=C.ex.map(r=>({...r}));sv();draw()}else if(b.id==='csv'){const q=x=>{x=String(x==null?'':x===true?'Yes':x===false?'No':x);return /[",\n]/.test(x)?'"'+x.replace(/"/g,'""')+'"':x};P.download(C.key+'.csv','﻿'+[C.cols.map(c=>q(c.l)).join(',')].concat(R.map(r=>C.cols.map(c=>q(r[c.k])).join(','))).join('\n'),'text/csv')}else if(b.id==='pr')print();else if(b.id==='rt'){R=R.filter(r=>!C.cols.some(c=>c.t==='chk'&&r[c.k]));sv();draw()}else if(b.id==='ca'){if(!arm){arm=1;b.textContent='Press Again To Clear';setTimeout(()=>{arm=0;b.textContent='Clear All'},3500)}else{arm=0;b.textContent='Clear All';R=[];sv();draw()}}});draw();"""

TOOLS = []
def col(k, l, t='text', o=None, p=None, d=False):
    c = {'k': k, 'l': l, 't': t}
    if o: c['o'] = o
    if p: c['p'] = p
    if d: c['d'] = 1
    return c
def TR(slug, name, cat, desc, cols, sums, ex, about, use, kw, faq=(), pop=4, rel=()):
    cfg = {'key': slug, 'cols': cols, 'sum': sums, 'ex': ex}
    TOOLS.append(X(slug, name, cat, desc, ONE, TRK.replace('__CFG__', json.dumps(cfg)),
        [about, f'Everything you add is saved automatically in your browser, so the list is still there when you come back, and nothing is sent to a server. Click a column heading to sort, edit any cell directly, download the whole thing as a CSV file for Excel or Google Sheets, or print it.'],
        [use, 'Edit any cell in the table or tick a box. The totals update straight away.', 'Download a CSV or print when you need a copy.'],
        list(faq) + [('Where Is My Data Saved?', 'In this browser on this device only. It is never uploaded, and it stays until you clear it or clear your browser data.'), ('Can I Open It In Excel?', 'Yes. Press Download CSV and open the file in Excel, Google Sheets or Numbers.')],
        pop, kw + ' free online no sign up template printable', rel=list(rel)))
D = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
TR('grocery-list-maker', 'Grocery List Maker', 'life', 'Make a grocery list by aisle, tick items off in the shop and see the estimated total. Free, saved on your phone, no app to install.',
   [col('n', 'Item'), col('q', 'Quantity', 'num'), col('p', 'Price Each', 'num'), col('a', 'Aisle', 'sel', ['Produce', 'Dairy', 'Bakery', 'Meat And Fish', 'Pantry', 'Frozen', 'Drinks', 'Household', 'Other']), col('g', 'Got It', 'chk')],
   [['Items', 'count'], ['In The Trolley', 'done', 'g'], ['Estimated Total', 'mul', 'q', 'p']],
   [{'n': 'Milk', 'q': 2, 'p': 1.2, 'a': 'Dairy', 'g': False}, {'n': 'Bananas', 'q': 6, 'p': 0.25, 'a': 'Produce', 'g': True}, {'n': 'Rice 5 kg', 'q': 1, 'p': 9.5, 'a': 'Pantry', 'g': False}],
   'A grocery list you can build at home and tick off in the shop. Group items by aisle so you walk the store once, add a price to see what the trip will cost, and remove ticked items when you are done.', 'Type an item, set the quantity and aisle, and press Add.', 'grocery list maker shopping list online grocery checklist supermarket list', rel=['meal-planner', 'budget-planner', 'unit-price-calculator'])
TR('packing-list-maker', 'Packing List Maker', 'life', 'Build a packing list for any trip, group it by bag or category and tick things off as you pack. Free and printable.',
   [col('n', 'Item'), col('c', 'Category', 'sel', ['Clothes', 'Toiletries', 'Documents', 'Electronics', 'Medicine', 'Shoes', 'Other']), col('q', 'Quantity', 'num'), col('g', 'Packed', 'chk')],
   [['Items', 'count'], ['Packed', 'done', 'g']],
   [{'n': 'Passport', 'c': 'Documents', 'q': 1, 'g': True}, {'n': 'Phone Charger', 'c': 'Electronics', 'q': 1, 'g': False}, {'n': 'T-Shirts', 'c': 'Clothes', 'q': 5, 'g': False}],
   'A packing checklist for holidays, business trips, Hajj and Umrah, camping or moving house. Add what you need, sort it by category and tick each thing as it goes in the bag.', 'Type an item, choose a category and press Add.', 'packing list maker travel checklist holiday packing list trip checklist', rel=['travel-budget-planner', 'grocery-list-maker'])
TR('meal-planner', 'Weekly Meal Planner', 'life', 'Plan breakfast, lunch and dinner for the week, then print the plan for the fridge. Free weekly meal planner with no sign-up.',
   [col('d', 'Day', 'sel', D), col('m', 'Meal', 'sel', ['Breakfast', 'Lunch', 'Dinner', 'Snack']), col('n', 'Dish'), col('x', 'Notes Or Ingredients')],
   [['Meals Planned', 'count'], ['Dinners', 'is', 'm', 'Dinner']],
   [{'d': 'Monday', 'm': 'Dinner', 'n': 'Chicken Biryani', 'x': 'Rice, chicken, yoghurt'}, {'d': 'Tuesday', 'm': 'Lunch', 'n': 'Lentil Soup', 'x': ''}, {'d': 'Wednesday', 'm': 'Breakfast', 'n': 'Omelette And Toast', 'x': 'Eggs, bread'}],
   'Decide once what everyone is eating this week. Planning meals ahead cuts food waste, makes the grocery list obvious and ends the daily question of what to cook.', 'Pick a day and a meal, type the dish and press Add.', 'meal planner weekly meal plan menu planner dinner planner', rel=['grocery-list-maker', 'calorie-calculator'])
TR('daily-planner', 'Daily Planner', 'life', 'Plan your day hour by hour, set a priority for each task and tick it off when it is done. Free online daily planner.',
   [col('t', 'Time', 'time'), col('n', 'Task'), col('p', 'Priority', 'sel', ['High', 'Medium', 'Low']), col('g', 'Done', 'chk')],
   [['Tasks', 'count'], ['Done', 'done', 'g'], ['High Priority', 'is', 'p', 'High']],
   [{'t': '09:00', 'n': 'Reply To Client Emails', 'p': 'High', 'g': True}, {'t': '11:30', 'n': 'Team Call', 'p': 'Medium', 'g': False}, {'t': '17:00', 'n': 'Gym', 'p': 'Low', 'g': False}],
   'A simple schedule for today. Give each task a time and a priority, work through the list and tick things off. Click the Time heading to put the day in order.', 'Set a time, type the task and press Add.', 'daily planner online day planner schedule maker to do list with time', rel=['weekly-planner', 'pomodoro-timer', 'goal-tracker'])
TR('weekly-planner', 'Weekly Planner', 'life', 'Lay out your whole week by day and time, and tick tasks off as you go. Free printable weekly planner, no sign-up.',
   [col('d', 'Day', 'sel', D), col('t', 'Time', 'time'), col('n', 'Task Or Event'), col('g', 'Done', 'chk')],
   [['Entries', 'count'], ['Done', 'done', 'g']],
   [{'d': 'Monday', 't': '10:00', 'n': 'Project Kick-Off', 'g': False}, {'d': 'Wednesday', 't': '18:30', 'n': 'Football Practice', 'g': False}, {'d': 'Friday', 't': '13:00', 'n': 'Jummah', 'g': False}],
   'See the week in one place: meetings, classes, errands and family plans. Sort by day to print a clean schedule for the wall.', 'Choose a day and time, type the task and press Add.', 'weekly planner online week schedule weekly schedule maker printable', rel=['daily-planner', 'study-timetable-maker', 'meal-planner'])
TR('subscription-tracker', 'Subscription Tracker', 'finance', 'List every subscription you pay for and see the real monthly and yearly cost and the next renewal date. Free and private.',
   [col('n', 'Service'), col('c', 'Cost Per Month', 'num'), col('r', 'Next Renewal', 'date'), col('k', 'Category', 'sel', ['Streaming', 'Music', 'Software', 'Cloud Storage', 'News', 'Fitness', 'Phone And Internet', 'Other'])],
   [['Subscriptions', 'count'], ['Per Month', 'sum', 'c'], ['Per Year', 'x12', 'c'], ['Next Renewal', 'next', 'r']],
   [{'n': 'Netflix', 'c': 15.49, 'r': '', 'k': 'Streaming'}, {'n': 'Spotify', 'c': 11.99, 'r': '', 'k': 'Music'}, {'n': 'iCloud 200 GB', 'c': 2.99, 'r': '', 'k': 'Cloud Storage'}],
   'Small monthly charges add up quietly. Put them all in one list to see the true total per month and per year, and spot the ones you forgot you were paying for.', 'Type the service, its monthly cost and renewal date, then press Add.', 'subscription tracker recurring payments tracker monthly subscriptions cost manage subscriptions', rel=['bill-reminder', 'budget-planner'])
TR('bill-reminder', 'Bill Tracker And Due Date List', 'finance', 'Keep every bill, its amount and its due date in one list, tick what is paid and see what is still owed. Free bill tracker.',
   [col('n', 'Bill'), col('a', 'Amount', 'num'), col('d', 'Due Date', 'date'), col('g', 'Paid', 'chk')],
   [['Bills', 'count'], ['Paid', 'done', 'g'], ['Still To Pay', 'sumoff', 'a', 'g'], ['Next Due', 'next', 'd']],
   [{'n': 'Electricity', 'a': 86, 'd': '', 'g': False}, {'n': 'Internet', 'a': 40, 'd': '', 'g': True}, {'n': 'Rent', 'a': 950, 'd': '', 'g': False}],
   'A monthly bill checklist. Add each bill once, tick it when it is paid and see how much is still to go out and which one is due next.', 'Type the bill, the amount and the due date, then press Add.', 'bill tracker bill reminder monthly bills checklist bill organizer due dates', rel=['subscription-tracker', 'budget-planner'])
TR('budget-planner', 'Monthly Budget Planner', 'finance', 'Plan your monthly budget by category and compare what you planned with what you actually spent. Free budget planner.',
   [col('n', 'Category'), col('t', 'Type', 'sel', ['Expense', 'Income', 'Saving']), col('p', 'Planned', 'num'), col('a', 'Actual', 'num')],
   [['Planned', 'sum', 'p'], ['Actual', 'sum', 'a'], ['Left (Planned − Actual)', 'diff', 'p', 'a']],
   [{'n': 'Rent', 't': 'Expense', 'p': 950, 'a': 950}, {'n': 'Groceries', 't': 'Expense', 'p': 400, 'a': 432}, {'n': 'Transport', 't': 'Expense', 'p': 120, 'a': 95}],
   'Give every part of your spending a planned amount at the start of the month, fill in the real figure as you go and see at a glance where you went over.', 'Type a category and the planned amount, then press Add.', 'budget planner monthly budget template personal budget household budget worksheet', pop=5, rel=['expense-tracker', 'savings-goal-tracker', 'bill-reminder'])
TR('savings-goal-tracker', 'Savings Goal Tracker', 'finance', 'Track several savings goals at once and see how far along each one is. Free savings tracker saved privately on your device.',
   [col('n', 'Goal'), col('t', 'Target', 'num'), col('s', 'Saved So Far', 'num'), col('d', 'Target Date', 'date')],
   [['Goals', 'count'], ['Target', 'sum', 't'], ['Saved', 'sum', 's'], ['Progress', 'pct', 's', 't']],
   [{'n': 'Emergency Fund', 't': 3000, 's': 1250, 'd': ''}, {'n': 'New Laptop', 't': 900, 's': 300, 'd': ''}],
   'Whether it is an emergency fund, a holiday or a new phone, write the target down and update the saved amount whenever you add to it. The progress figure keeps you going.', 'Type the goal and its target, then press Add.', 'savings goal tracker savings tracker money goal saving challenge tracker', rel=['budget-planner', 'savings-goal-calculator', 'compound-interest-calculator'])
TR('goal-tracker', 'Goal Tracker', 'life', 'Write down your goals, give each a deadline and a progress figure, and tick them off when they are done. Free goal tracker.',
   [col('n', 'Goal'), col('d', 'Deadline', 'date'), col('p', 'Progress %', 'num'), col('g', 'Achieved', 'chk')],
   [['Goals', 'count'], ['Achieved', 'done', 'g'], ['Average Progress', 'avg', 'p'], ['Next Deadline', 'next', 'd']],
   [{'n': 'Run 5 Km Without Stopping', 'd': '', 'p': 60, 'g': False}, {'n': 'Read 12 Books This Year', 'd': '', 'p': 25, 'g': False}],
   'Goals that are written down with a date are far more likely to happen. Keep yours in one list and update the progress every week.', 'Type the goal and a deadline, then press Add.', 'goal tracker goal setting tracker personal goals new year resolutions tracker', rel=['habit-tracker', 'daily-planner'])
TR('reading-list-tracker', 'Reading List Tracker', 'edu', 'Keep a list of books to read, books you are reading and books you have finished, with your own rating. Free reading tracker.',
   [col('n', 'Title'), col('a', 'Author'), col('s', 'Status', 'sel', ['To Read', 'Reading', 'Finished']), col('r', 'My Rating (1–5)', 'num')],
   [['Books', 'count'], ['Finished', 'is', 's', 'Finished'], ['Reading Now', 'is', 's', 'Reading']],
   [{'n': 'Atomic Habits', 'a': 'James Clear', 's': 'Finished', 'r': 5}, {'n': 'Sapiens', 'a': 'Yuval Noah Harari', 's': 'Reading', 'r': ''}],
   'A personal book log. Add titles when someone recommends them, move them to Reading and then Finished, and rate them so you remember what you thought.', 'Type the title and author, then press Add.', 'reading list tracker book tracker books to read list reading log', rel=['goal-tracker', 'reading-time-calculator'])
TR('workout-log', 'Workout Log', 'health', 'Log every exercise with sets, reps and weight, and see your total training volume. Free workout tracker, no app needed.',
   [col('d', 'Date', 'date', d=True), col('n', 'Exercise'), col('s', 'Sets', 'num'), col('r', 'Reps', 'num'), col('w', 'Weight', 'num')],
   [['Entries', 'count'], ['Total Sets', 'sum', 's'], ['Volume (Reps × Weight)', 'mul', 'r', 'w']],
   [{'d': '', 'n': 'Bench Press', 's': 3, 'r': 10, 'w': 50}, {'d': '', 'n': 'Squat', 's': 4, 'r': 8, 'w': 70}],
   'A simple training diary for the gym or home. Record what you lifted today so you know what to beat next time.', 'Type the exercise with sets, reps and weight, then press Add.', 'workout log gym log exercise tracker training diary weight lifting log', rel=['one-rep-max-calculator', 'bmi-calculator', 'calorie-calculator'])
TR('water-intake-tracker', 'Water Intake Tracker', 'health', 'Log each glass or bottle of water through the day and see your running total. Free water tracker.',
   [col('d', 'Date', 'date', d=True), col('t', 'Time', 'time'), col('a', 'Amount (Ml)', 'num')],
   [['Drinks Logged', 'count'], ['Total (Ml)', 'sum', 'a'], ['Average Per Drink (Ml)', 'avg', 'a']],
   [{'d': '', 't': '08:00', 'a': 250}, {'d': '', 't': '11:00', 'a': 500}],
   'Add an entry every time you finish a glass or bottle. Seeing the total grow makes it much easier to drink enough during a busy day.', 'Type the amount in millilitres and press Add.', 'water intake tracker water tracker daily water log hydration tracker', rel=['water-intake-calculator', 'workout-log'])
TR('gift-list-planner', 'Gift List Planner', 'life', 'Plan gifts for Eid, Christmas, birthdays or a wedding: who, what, the budget and whether it is bought. Free gift planner.',
   [col('n', 'Person'), col('i', 'Gift Idea'), col('b', 'Budget', 'num'), col('g', 'Bought', 'chk')],
   [['People', 'count'], ['Bought', 'done', 'g'], ['Total Budget', 'sum', 'b'], ['Still To Buy', 'sumoff', 'b', 'g']],
   [{'n': 'Mum', 'i': 'Scarf', 'b': 35, 'g': True}, {'n': 'Ali', 'i': 'Football Boots', 'b': 60, 'g': False}],
   'Keep every gift idea in one place so nobody is forgotten and the total does not creep past what you meant to spend.', 'Type the person, the idea and a budget, then press Add.', 'gift list planner christmas gift list eid gift planner birthday gift tracker', rel=['budget-planner', 'event-guest-list'])
TR('travel-budget-planner', 'Travel Budget Planner', 'finance', 'Add up flights, hotels, food and activities for a trip and see what is paid and what is still to pay. Free trip budget planner.',
   [col('n', 'Item'), col('c', 'Category', 'sel', ['Flights', 'Accommodation', 'Food', 'Transport', 'Activities', 'Visa And Insurance', 'Shopping', 'Other']), col('a', 'Cost', 'num'), col('g', 'Paid', 'chk')],
   [['Items', 'count'], ['Trip Total', 'sum', 'a'], ['Already Paid', 'sumon', 'a', 'g'], ['Still To Pay', 'sumoff', 'a', 'g']],
   [{'n': 'Return Flights', 'c': 'Flights', 'a': 620, 'g': True}, {'n': 'Hotel, 5 Nights', 'c': 'Accommodation', 'a': 450, 'g': False}, {'n': 'Food', 'c': 'Food', 'a': 200, 'g': False}],
   'Work out what a trip really costs before you book. List each expense, tick what is already paid and watch the remaining figure.', 'Type the item, choose a category and enter the cost, then press Add.', 'travel budget planner trip cost calculator vacation budget holiday budget', rel=['packing-list-maker', 'currency-converter', 'budget-planner'])
TR('wedding-budget-planner', 'Wedding Budget Planner', 'finance', 'Plan a wedding budget line by line, compare estimates with real costs and track what has been paid. Free wedding planner.',
   [col('n', 'Item'), col('e', 'Estimated', 'num'), col('a', 'Actual', 'num'), col('g', 'Paid', 'chk')],
   [['Estimated', 'sum', 'e'], ['Actual', 'sum', 'a'], ['Over Or Under', 'diff', 'e', 'a'], ['Paid', 'done', 'g']],
   [{'n': 'Venue', 'e': 4000, 'a': 4200, 'g': True}, {'n': 'Catering', 'e': 3500, 'a': '', 'g': False}, {'n': 'Photography', 'e': 1200, 'a': 1100, 'g': False}],
   'Venue, catering, clothes, photography, decoration: weddings have many costs. Put an estimate on each, fill in the real quote when it arrives and see where the budget stands.', 'Type the item and your estimate, then press Add.', 'wedding budget planner wedding cost calculator shaadi budget wedding expenses list', rel=['event-guest-list', 'budget-planner'])
TR('time-tracker', 'Time Tracker And Timesheet', 'business', 'Log the hours you work on each task, set a rate and see total hours and earnings. Free timesheet for freelancers.',
   [col('d', 'Date', 'date', d=True), col('n', 'Task Or Client'), col('h', 'Hours', 'num'), col('r', 'Hourly Rate', 'num'), col('g', 'Billed', 'chk')],
   [['Entries', 'count'], ['Total Hours', 'sum', 'h'], ['Earnings', 'mul', 'h', 'r'], ['Billed', 'done', 'g']],
   [{'d': '', 'n': 'Website Redesign', 'h': 3.5, 'r': 40, 'g': False}, {'d': '', 'n': 'Logo Revisions', 'h': 1.25, 'r': 40, 'g': True}],
   'A lightweight timesheet for freelancers, contractors and students. Record the hours as you finish each piece of work and export the list when it is time to invoice.', 'Type the task, the hours and your rate, then press Add.', 'time tracker timesheet online work hours tracker freelance time log billable hours', pop=5, rel=['invoice-tracker', 'invoice-generator', 'hourly-to-salary-calculator'])
TR('invoice-tracker', 'Invoice Tracker', 'business', 'Track the invoices you send: client, amount, due date and whether it is paid. See what is outstanding. Free invoice tracker.',
   [col('n', 'Client'), col('i', 'Invoice Number'), col('a', 'Amount', 'num'), col('d', 'Due Date', 'date'), col('g', 'Paid', 'chk')],
   [['Invoices', 'count'], ['Total Invoiced', 'sum', 'a'], ['Received', 'sumon', 'a', 'g'], ['Outstanding', 'sumoff', 'a', 'g']],
   [{'n': 'Acme Ltd', 'i': 'INV-001', 'a': 1200, 'd': '', 'g': True}, {'n': 'Blue Cafe', 'i': 'INV-002', 'a': 450, 'd': '', 'g': False}],
   'Know exactly who owes you money. Add each invoice when you send it and tick it when the payment lands.', 'Type the client, invoice number and amount, then press Add.', 'invoice tracker unpaid invoices tracker accounts receivable list payment tracker', rel=['invoice-generator', 'time-tracker'])
TR('chore-chart-maker', 'Chore Chart Maker', 'life', 'Share out household chores by person and day, then print the chart or tick jobs off. Free chore chart for families and flatmates.',
   [col('n', 'Chore'), col('w', 'Who'), col('d', 'Day', 'sel', D + ['Every Day']), col('g', 'Done', 'chk')],
   [['Chores', 'count'], ['Done', 'done', 'g']],
   [{'n': 'Take Out The Bins', 'w': 'Ahmed', 'd': 'Monday', 'g': False}, {'n': 'Wash The Dishes', 'w': 'Sara', 'd': 'Every Day', 'g': True}],
   'A fair split of housework for children, housemates or the whole family. Sort by person to give everyone their own list.', 'Type the chore and who does it, pick a day and press Add.', 'chore chart maker chore list family chores cleaning rota housework schedule', rel=['weekly-planner', 'daily-planner'])
TR('study-timetable-maker', 'Study Timetable Maker', 'edu', 'Build a study timetable by day, time and subject for school, university or exam revision. Free and printable.',
   [col('d', 'Day', 'sel', D), col('t', 'Start Time', 'time'), col('s', 'Subject'), col('x', 'Topic'), col('g', 'Done', 'chk')],
   [['Sessions', 'count'], ['Done', 'done', 'g']],
   [{'d': 'Monday', 't': '16:00', 's': 'Maths', 'x': 'Quadratic Equations', 'g': False}, {'d': 'Tuesday', 't': '17:00', 's': 'Physics', 'x': 'Forces', 'g': False}],
   'Spread your subjects across the week so nothing is left to the night before. Sort by day and print the timetable for your desk.', 'Pick a day and time, type the subject and press Add.', 'study timetable maker revision timetable study schedule exam planner', rel=['homework-planner', 'pomodoro-timer', 'gpa-calculator'])
TR('homework-planner', 'Homework And Assignment Planner', 'edu', 'List homework and assignments by subject and due date, and tick them off when handed in. Free homework planner.',
   [col('s', 'Subject'), col('n', 'Assignment'), col('d', 'Due Date', 'date'), col('g', 'Handed In', 'chk')],
   [['Assignments', 'count'], ['Handed In', 'done', 'g'], ['Next Due', 'next', 'd']],
   [{'s': 'English', 'n': 'Essay On Macbeth', 'd': '', 'g': False}, {'s': 'Chemistry', 'n': 'Lab Report', 'd': '', 'g': True}],
   'Never miss a deadline again. Add every piece of work the day it is set and sort by due date to see what to do first.', 'Type the subject, the assignment and its due date, then press Add.', 'homework planner assignment tracker student planner due date tracker', rel=['study-timetable-maker', 'daily-planner'])
TR('bookmark-manager', 'Bookmark List Manager', 'life', 'Keep a tidy list of links with a title and tag, then export it. A free private bookmark list in your browser.',
   [col('n', 'Title'), col('u', 'Link'), col('t', 'Tag')],
   [['Links Saved', 'count']],
   [{'n': 'NEXORA Tools', 'u': 'https://tools.nexorallc.co', 't': 'Tools'}],
   'A plain list for links you want to keep: articles to read, references for a project or pages for work. Sort by tag and download the list as a file.', 'Type a title, paste the link and press Add.', 'bookmark manager save links list link organizer reading list links', rel=['reading-list-tracker', 'sticky-notes'])
TR('price-comparison-calculator', 'Price Comparison List', 'finance', 'Compare prices of the same product in different sizes or shops and see which one is cheapest per unit. Free price comparison.',
   [col('n', 'Product Or Shop'), col('p', 'Price', 'num'), col('q', 'Size Or Quantity', 'num')],
   [['Options', 'count'], ['Cheapest Per Unit', 'best', 'p', 'q', 'n']],
   [{'n': 'Brand A, 500 g', 'p': 3.2, 'q': 500}, {'n': 'Brand B, 1 kg', 'p': 5.9, 'q': 1000}],
   'The bigger pack is not always the better deal. Enter each option with its price and size and the tool shows which costs least per gram, litre or piece.', 'Type the product, its price and its size, then press Add.', 'price comparison calculator unit price compare best value calculator cheapest per unit', rel=['unit-price-calculator', 'grocery-list-maker', 'discount-calculator'])
TR('job-application-tracker', 'Job Application Tracker', 'career', 'Track every job you apply for: company, role, date and status. See interviews and offers at a glance. Free and private.',
   [col('c', 'Company'), col('r', 'Role'), col('d', 'Date Applied', 'date', d=True), col('s', 'Status', 'sel', ['Applied', 'Interview', 'Offer', 'Rejected', 'No Reply'])],
   [['Applications', 'count'], ['Interviews', 'is', 's', 'Interview'], ['Offers', 'is', 's', 'Offer']],
   [{'c': 'Acme Ltd', 'r': 'Data Analyst', 'd': '', 's': 'Interview'}, {'c': 'Blue Bank', 'r': 'Junior Accountant', 'd': '', 's': 'Applied'}],
   'A job search is easier to run when you can see every application in one table. Update the status as replies come in and you will always know who to follow up with.', 'Type the company and role, then press Add.', 'job application tracker job search tracker applications spreadsheet job hunt organizer', pop=5, rel=['resume-builder', 'cover-letter-generator'])
TR('car-maintenance-log', 'Car Maintenance Log', 'life', 'Record every service, repair and oil change with the date, mileage and cost. Free vehicle maintenance log.',
   [col('d', 'Date', 'date', d=True), col('n', 'Service Or Repair'), col('m', 'Mileage', 'num'), col('c', 'Cost', 'num')],
   [['Entries', 'count'], ['Total Spent', 'sum', 'c']],
   [{'d': '', 'n': 'Oil And Filter Change', 'm': 48200, 'c': 65}, {'d': '', 'n': 'Front Brake Pads', 'm': 51000, 'c': 140}],
   'A full service history helps you keep the car healthy and adds value when you sell it. Log each visit to the garage as it happens.', 'Type the work done, the mileage and the cost, then press Add.', 'car maintenance log vehicle service record car service history bike maintenance log', rel=['fuel-log', 'fuel-cost-calculator'])
TR('fuel-log', 'Fuel Log', 'life', 'Log each fill-up with litres, cost and odometer reading, and see your total fuel spend. Free fuel tracker.',
   [col('d', 'Date', 'date', d=True), col('l', 'Litres Or Gallons', 'num'), col('c', 'Cost', 'num'), col('o', 'Odometer', 'num')],
   [['Fill-Ups', 'count'], ['Total Fuel', 'sum', 'l'], ['Total Spent', 'sum', 'c'], ['Average Per Fill-Up', 'avg', 'c']],
   [{'d': '', 'l': 38, 'c': 62, 'o': 48210}, {'d': '', 'l': 41, 'c': 67, 'o': 48790}],
   'Write down every fill-up and you will know exactly what your car or bike costs to run each month.', 'Type the amount of fuel, the cost and the odometer reading, then press Add.', 'fuel log fuel tracker petrol log mileage log gas tracker', rel=['car-maintenance-log', 'fuel-cost-calculator', 'mileage-calculator'])
TR('home-inventory-list', 'Home Inventory List', 'life', 'List your belongings room by room with their value and serial number, for insurance or moving. Free home inventory.',
   [col('n', 'Item'), col('r', 'Room'), col('v', 'Value', 'num'), col('s', 'Serial Or Note')],
   [['Items', 'count'], ['Total Value', 'sum', 'v']],
   [{'n': 'Television', 'r': 'Living Room', 'v': 600, 's': 'SN 48213A'}, {'n': 'Laptop', 'r': 'Study', 'v': 1100, 's': ''}],
   'If there is ever a fire, flood or burglary, an inventory makes the insurance claim far easier. It is also handy when you move house.', 'Type the item, the room and its value, then press Add.', 'home inventory list household inventory insurance inventory moving inventory', rel=['warranty-tracker', 'packing-list-maker'])
TR('birthday-list', 'Birthday List And Reminder', 'life', 'Keep everyone’s birthday in one list and see whose is coming up next. Free birthday tracker.',
   [col('n', 'Name'), col('d', 'Next Birthday', 'date'), col('x', 'Gift Idea Or Note')],
   [['People', 'count'], ['Coming Up Next', 'next', 'd']],
   [{'n': 'Fatima', 'd': '', 'x': 'Loves books'}, {'n': 'Uncle Tariq', 'd': '', 'x': ''}],
   'Stop relying on social media reminders. Put family and friends in one list, sorted by date, with a note of what they might like.', 'Type the name and the date of the next birthday, then press Add.', 'birthday list birthday tracker birthday reminder list birthday calendar', rel=['gift-list-planner', 'birthday-countdown', 'age-calculator'])
TR('content-calendar', 'Social Media Content Calendar', 'social', 'Plan posts by date and platform, and track each one from idea to published. Free content calendar for creators.',
   [col('d', 'Date', 'date', d=True), col('p', 'Platform', 'sel', ['Instagram', 'TikTok', 'YouTube', 'Facebook', 'LinkedIn', 'X', 'Blog', 'Other']), col('n', 'Post Idea'), col('s', 'Status', 'sel', ['Idea', 'Scripted', 'Recorded', 'Scheduled', 'Published'])],
   [['Posts Planned', 'count'], ['Published', 'is', 's', 'Published'], ['Scheduled', 'is', 's', 'Scheduled']],
   [{'d': '', 'p': 'Instagram', 'n': '5 Budget Tips Reel', 's': 'Scripted'}, {'d': '', 'p': 'YouTube', 'n': 'Studio Tour', 's': 'Idea'}],
   'Posting regularly is much easier with a plan. Capture ideas as they come, give each a date and platform and move it through the stages until it is live.', 'Pick a date and platform, type the idea and press Add.', 'content calendar social media planner post scheduler template content planner', rel=['hashtag-generator', 'caption-generator'])
TR('lead-tracker', 'Sales Lead Tracker', 'business', 'A simple free CRM list: track leads, their stage and deal value, and see the value of your pipeline.',
   [col('n', 'Name'), col('c', 'Company'), col('s', 'Stage', 'sel', ['New', 'Contacted', 'Proposal Sent', 'Negotiating', 'Won', 'Lost']), col('v', 'Deal Value', 'num')],
   [['Leads', 'count'], ['Pipeline Value', 'sum', 'v'], ['Won', 'is', 's', 'Won']],
   [{'n': 'Sana Malik', 'c': 'Blue Cafe', 's': 'Proposal Sent', 'v': 1800}, {'n': 'James Lee', 'c': 'Acme Ltd', 's': 'New', 'v': 5000}],
   'Before you need a full CRM, a clear list of who you are talking to and where each deal stands is enough. Update the stage after every call.', 'Type the lead, the company and the deal value, then press Add.', 'lead tracker simple crm sales pipeline tracker client tracker free crm', rel=['invoice-tracker', 'time-tracker'])
TR('inventory-tracker', 'Inventory Tracker', 'business', 'Track stock for a small shop or online store: item, SKU, quantity and unit cost, with the total stock value. Free.',
   [col('n', 'Item'), col('k', 'SKU'), col('q', 'Quantity', 'num'), col('c', 'Unit Cost', 'num')],
   [['Products', 'count'], ['Units In Stock', 'sum', 'q'], ['Stock Value', 'mul', 'q', 'c']],
   [{'n': 'Perfume 50 Ml', 'k': 'PF-050', 'q': 24, 'c': 11.5}, {'n': 'Gift Box', 'k': 'GB-001', 'q': 60, 'c': 1.2}],
   'Know what you have on the shelf and what it is worth. Update the quantity when stock arrives or sells.', 'Type the item, its SKU, the quantity and the unit cost, then press Add.', 'inventory tracker stock tracker small business inventory stock list stock value', pop=5, rel=['profit-margin-calculator', 'invoice-tracker'])
TR('warranty-tracker', 'Warranty Tracker', 'life', 'Record what you bought, when, and when its warranty runs out, so you can claim in time. Free warranty tracker.',
   [col('n', 'Product'), col('b', 'Bought On', 'date'), col('w', 'Warranty Ends', 'date'), col('s', 'Shop Or Receipt Note')],
   [['Products', 'count'], ['Next Warranty To End', 'next', 'w']],
   [{'n': 'Washing Machine', 'b': '', 'w': '', 's': 'Receipt in kitchen drawer'}],
   'Receipts fade and get lost. Note the purchase and the end of the warranty here and check the list before you pay for a repair.', 'Type the product and its dates, then press Add.', 'warranty tracker warranty expiry list receipt tracker guarantee tracker', rel=['home-inventory-list', 'bill-reminder'])
TR('renovation-budget-planner', 'Renovation Budget Planner', 'build', 'Plan a home renovation room by room: estimated and actual cost for every job, with the difference. Free.',
   [col('n', 'Job Or Material'), col('r', 'Room'), col('e', 'Estimated', 'num'), col('a', 'Actual', 'num')],
   [['Estimated', 'sum', 'e'], ['Actual', 'sum', 'a'], ['Over Or Under', 'diff', 'e', 'a']],
   [{'n': 'Floor Tiles', 'r': 'Kitchen', 'e': 900, 'a': 1040}, {'n': 'Painting', 'r': 'Bedroom', 'e': 300, 'a': ''}],
   'Renovations almost always cost more than the first guess. Put a figure on each job, record the real spend and you will see the overrun early.', 'Type the job, the room and your estimate, then press Add.', 'renovation budget planner home improvement budget remodel cost tracker construction budget', rel=['paint-calculator', 'tile-calculator', 'budget-planner'])
TR('event-guest-list', 'Guest List Maker', 'life', 'Build a guest list for a wedding or party, track RSVPs and count how many people are coming. Free guest list maker.',
   [col('n', 'Guest Name'), col('s', 'Side Or Group'), col('r', 'RSVP', 'sel', ['Not Replied', 'Coming', 'Not Coming', 'Maybe']), col('p', 'Extra Guests', 'num')],
   [['Invited', 'count'], ['Coming', 'is', 'r', 'Coming'], ['Not Replied', 'is', 'r', 'Not Replied'], ['Extra Guests', 'sum', 'p']],
   [{'n': 'Ayesha Khan', 's': 'Bride', 'r': 'Coming', 'p': 2}, {'n': 'Bilal Ahmed', 's': 'Groom', 'r': 'Not Replied', 'p': 0}],
   'One list for everyone you are inviting. Update the RSVP as replies arrive and give the caterer an accurate head count.', 'Type the guest and their group, then press Add.', 'guest list maker wedding guest list rsvp tracker party guest list', rel=['wedding-budget-planner', 'gift-list-planner'])
TR('exam-schedule-tracker', 'Exam Schedule Tracker', 'edu', 'List your exams with the date, time and room, and see which one is next and how many days are left. Free.',
   [col('s', 'Subject'), col('d', 'Exam Date', 'date'), col('t', 'Time', 'time'), col('r', 'Room Or Note')],
   [['Exams', 'count'], ['Next Exam', 'next', 'd']],
   [{'s': 'Mathematics Paper 1', 'd': '', 't': '09:00', 'r': 'Hall B'}],
   'Put the whole exam season in one list. The countdown to the next paper keeps revision on track.', 'Type the subject and the exam date, then press Add.', 'exam schedule tracker exam timetable exam countdown date sheet', rel=['study-timetable-maker', 'homework-planner'])
TR('cleaning-schedule-maker', 'Cleaning Schedule Maker', 'life', 'Set up a cleaning routine by room and how often each job is done, then tick jobs off. Free printable cleaning schedule.',
   [col('n', 'Job'), col('r', 'Room'), col('f', 'How Often', 'sel', ['Daily', 'Weekly', 'Every Two Weeks', 'Monthly', 'Seasonal']), col('g', 'Done', 'chk')],
   [['Jobs', 'count'], ['Done', 'done', 'g'], ['Daily Jobs', 'is', 'f', 'Daily']],
   [{'n': 'Vacuum Floors', 'r': 'Living Room', 'f': 'Weekly', 'g': False}, {'n': 'Wipe Counters', 'r': 'Kitchen', 'f': 'Daily', 'g': True}],
   'A little cleaning on a schedule beats a whole lost weekend. List the jobs once, sort by how often they are due and tick them off.', 'Type the job and the room, choose how often and press Add.', 'cleaning schedule maker cleaning checklist house cleaning routine cleaning planner', rel=['chore-chart-maker', 'weekly-planner'])

TR('pros-and-cons-list', 'Pros And Cons List Maker', 'life', 'Weigh a decision properly: list the pros and cons, give each a weight from 1 to 5 and see which way it leans. Free decision helper.',
   [col('n', 'Point'), col('s', 'Side', 'sel', ['Pro', 'Con']), col('w', 'Weight (1–5)', 'num')],
   [['Pros Score', 'sumis', 'w', 's', 'Pro'], ['Cons Score', 'sumis', 'w', 's', 'Con'], ['Verdict', 'lean', 'w', 's']],
   [{'n': 'Higher Salary', 's': 'Pro', 'w': 4}, {'n': 'Longer Commute', 's': 'Con', 'w': 3}, {'n': 'Better Team', 's': 'Pro', 'w': 5}, {'n': 'Less Job Security', 's': 'Con', 'w': 4}],
   'A plain pros and cons list treats every point as equal, which is rarely true. Give each point a weight for how much it matters to you and the totals show which side is really heavier.', 'Type a point, choose Pro or Con, give it a weight and press Add.', 'pros and cons list maker decision maker weighted pros cons should i decision helper', pop=5, rel=['eisenhower-matrix', 'yes-or-no-picker', 'goal-tracker'])

# ---- kanban board ----
TOOLS.append(X('kanban-board', 'Kanban Board', 'business', 'A free Kanban board with To Do, Doing and Done columns. Drag cards between columns; everything saves in your browser.', ONE,
r"""const P=NT,K='kanban';let D=P.store.get(K,null)||{cols:[{n:'To Do',c:[]},{n:'Doing',c:[]},{n:'Done',c:[]}]},drag=null;const sv=()=>P.store.set(K,D),box=P.$('#box');
const draw=()=>{box.innerHTML='<div class="kb">'+D.cols.map((c,i)=>'<section class="kb-c" data-c="'+i+'"><h3><input class="kb-n" data-n="'+i+'" value="'+P.esc(c.n)+'" aria-label="Column name"><span>'+c.c.length+'</span></h3><div class="kb-l">'+c.c.map((t,j)=>'<article class="kb-t" draggable="true" data-c="'+i+'" data-j="'+j+'"><p>'+P.esc(t)+'</p><span><button type="button" data-m="-1" aria-label="Move left"'+(i?'':' disabled')+'>←</button><button type="button" data-m="1" aria-label="Move right"'+(i<D.cols.length-1?'':' disabled')+'>→</button><button type="button" data-m="0" aria-label="Delete card">Delete</button></span></article>').join('')+'</div><form class="kb-a" data-a="'+i+'"><input class="inp" placeholder="Add A Card" maxlength="200" aria-label="New card"><button class="btn sm">Add</button></form></section>').join('')+'</div><div class="row" style="margin-top:14px"><button class="btn ghost sm" type="button" id="kc">Add Column</button><button class="btn ghost sm" type="button" id="kd">Clear Done Column</button><span class="small mute">Saved automatically in this browser.</span></div>'};
box.addEventListener('submit',e=>{e.preventDefault();const f=e.target,v=f.querySelector('input').value.trim();if(!v)return;D.cols[+f.dataset.a].c.push(v);sv();draw();box.querySelector('[data-a="'+f.dataset.a+'"] input').focus()});
box.addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;if(b.dataset.m!=null){const t=b.closest('.kb-t'),i=+t.dataset.c,j=+t.dataset.j,m=+b.dataset.m,x=D.cols[i].c.splice(j,1)[0];if(m)D.cols[i+m].c.push(x);sv();draw()}else if(b.id==='kc'){if(D.cols.length<6){D.cols.push({n:'New Column',c:[]});sv();draw()}else P.toast('Six Columns Is The Most')}else if(b.id==='kd'){D.cols[D.cols.length-1].c=[];sv();draw()}});
box.addEventListener('change',e=>{if(e.target.dataset.n!=null){D.cols[+e.target.dataset.n].n=e.target.value.trim()||'Column';sv()}});
box.addEventListener('dragstart',e=>{const t=e.target.closest('.kb-t');if(t){drag=[+t.dataset.c,+t.dataset.j];e.dataTransfer.effectAllowed='move'}});box.addEventListener('dragover',e=>{if(drag&&e.target.closest('.kb-c'))e.preventDefault()});box.addEventListener('drop',e=>{const c=e.target.closest('.kb-c');if(!c||!drag)return;e.preventDefault();const x=D.cols[drag[0]].c.splice(drag[1],1)[0],to=e.target.closest('.kb-t');if(to&&+to.dataset.c===+c.dataset.c)D.cols[+c.dataset.c].c.splice(+to.dataset.j,0,x);else D.cols[+c.dataset.c].c.push(x);drag=null;sv();draw()});draw();""",
 ['A Kanban board shows work as cards moving through columns. Add a card for each task, then drag it from To Do to Doing to Done. It is the simplest way to see what is in progress and what is stuck.', 'The board is saved in your browser, so it is there next time. Rename any column, add up to six, and use the arrow buttons on a phone where dragging is awkward.'],
 ['Type a task under To Do and press Add.', 'Drag the card to the next column, or use the arrows.', 'Clear the Done column when you finish the week.'],
 [('Is This Kanban Board Free?', 'Yes, with no sign-up and no limit on cards.'), ('Where Is My Board Saved?', 'In this browser on this device only.')], 6, 'kanban board online free task board trello alternative to do doing done project board', rel=['daily-planner', 'time-tracker', 'goal-tracker']))
# ---- sticky notes ----
TOOLS.append(X('sticky-notes', 'Online Sticky Notes', 'life', 'Free online sticky notes: jot quick notes on coloured cards that save automatically in your browser. No sign-up.', ONE,
r"""const P=NT,K='sticky';let D=P.store.get(K,null)||[{t:'Welcome! Click here and start typing.',c:0}];const sv=()=>P.store.set(K,D),box=P.$('#box');
const draw=()=>{box.innerHTML='<div class="row" style="margin-bottom:14px"><button class="btn sm" type="button" id="sa">New Note</button><input class="inp" id="sf" placeholder="Search Your Notes" style="max-width:280px;height:36px" aria-label="Search notes"><span class="small mute">'+D.length+' Notes · Saved Automatically</span></div><div class="sn">'+D.map((n,i)=>'<div class="sn-c c'+n.c+'" data-i="'+i+'"><textarea aria-label="Note" maxlength="2000">'+P.esc(n.t)+'</textarea><span><button type="button" data-a="c" aria-label="Change colour">Colour</button><button type="button" data-a="k" aria-label="Copy note">Copy</button><button type="button" data-a="x" aria-label="Delete note">Delete</button></span></div>').join('')+'</div>'};
box.addEventListener('input',e=>{if(e.target.tagName==='TEXTAREA'){D[+e.target.closest('.sn-c').dataset.i].t=e.target.value;sv()}else if(e.target.id==='sf'){const v=e.target.value.toLowerCase();box.querySelectorAll('.sn-c').forEach(c=>{c.hidden=!D[+c.dataset.i].t.toLowerCase().includes(v)})}});
box.addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;if(b.id==='sa'){D.unshift({t:'',c:D.length%3});sv();draw();box.querySelector('textarea').focus();return}const i=+b.closest('.sn-c').dataset.i;if(b.dataset.a==='x'){D.splice(i,1);sv();draw()}else if(b.dataset.a==='c'){D[i].c=(D[i].c+1)%3;sv();draw()}else if(b.dataset.a==='k')P.copy(D[i].t)});draw();""",
 ['Sticky notes for your browser. Press New Note, type, and it is saved as you go. Use them for phone numbers, shopping reminders, ideas or anything you need for the next few hours.', 'Notes stay in this browser on this device and are never uploaded. Change a note’s colour to group things, search across all notes and copy any note with one click.'],
 ['Press New Note.', 'Type your note. It saves by itself.', 'Change the colour, copy it or delete it when you are done.'],
 [('Do My Notes Sync Between Devices?', 'No. They are stored in this browser only, which keeps them private.'), ('Is There A Limit?', 'Each note can hold 2,000 characters and you can make as many notes as you like.')], 6, 'online sticky notes free notes online notepad quick notes post it notes', rel=['kanban-board', 'daily-planner', 'bookmark-manager']))
