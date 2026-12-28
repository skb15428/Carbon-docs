# shop.py: the handbook of an invented shop, "Kaveri Home" in Pune, and 60 questions with answers. The practice data for the topics on search, RAG, agents and tests.
# Everything is invented, so a language model can't know any of it by heart. If it answers correctly, it has read it.
import re
DOCS = {}                                                                     # name -> (title, date, who may read it, text with ## headings)
def doc(name, title, date, text, group="all"): DOCS[name] = (title, date, group, text.strip())
doc("returns-2026", "Returns policy", "2026-02-01", """
## Return window
Kitchen appliances can be sent back within 45 days of delivery. Cookware and accessories can be sent back within 30 days. The day of delivery does not count.
## Condition of the goods
The item must be complete, with manual and charger. Appliances that were used are accepted if they are clean. Water filters and gift cards are excluded once the seal is broken.
## How to send something back
Open My Orders, choose the item and print the label. A courier collects the parcel from your door. Pickup is free above an order value of 999 rupees; below that we deduct 79 rupees from the refund.
## Exchanges
We do not swap items directly. Send the item back and place a new order. Members of Kaveri Plus get the new item dispatched before the old one arrives.""")
doc("returns-2025", "Returns policy (old version)", "2025-01-15", """
## Return window
All goods can be sent back within 30 days of delivery. The day of delivery does not count.
## Condition of the goods
Only unopened boxes are accepted. Appliances that were used cannot be sent back.
## How to send something back
Write to the service desk, which will send you a label. Pickup costs 99 rupees.""")
doc("refunds", "Refunds", "2026-02-01", """
## When the money arrives
We check the parcel within two working days. After that the money goes back the way it came: UPI within 24 hours, cards within five working days, bank transfer within three working days.
## Cash on delivery
Orders paid in cash are refunded to a bank account. We ask for the account holder and the IFSC code by a secure link, never by phone.
## Partial refunds
If accessories are missing, we deduct their price from the list in the manual. Shipping charges are only refunded if we made the mistake.""")
doc("delivery", "Delivery times and charges", "2026-04-10", """
## Delivery times
| Zone | Places | Days | Charge |
|---|---|---|---|
| A | Pune, Mumbai, Nashik | 2 | free from 499 rupees, else 49 |
| B | other cities with more than one million people | 4 | free from 999 rupees, else 79 |
| C | rest of India | 6 | 99 rupees |
| D | Andaman, Lakshadweep, Ladakh | 12 | 249 rupees |
## Express
Express delivery on the next day is offered in zone A for 149 rupees if you order before 14:00. Items heavier than 15 kg cannot go by express.
## Failed delivery
The courier tries three times. After that the parcel goes back to us and we refund the price minus 120 rupees.
## Tracking
The tracking number has the form KH followed by nine digits. It appears in My Orders as soon as the parcel leaves our warehouse in Chakan.""")
doc("cancel", "Changing and cancelling orders", "2026-01-20", """
## Cancelling
An order can be cancelled free of charge until it is packed, usually about three hours after ordering. After packing please refuse the parcel at the door.
## Changing the address
The delivery address can be changed in My Orders until the parcel leaves the warehouse. A change to another delivery zone may change the charge.
## Changing the payment method
This is not possible after ordering. Cancel the order and place it again.""")
doc("damaged", "Damaged or wrong goods", "2026-03-05", """
## What to do
Report damage within 48 hours of delivery with two photos: one of the item, one of the box. We send a replacement the same day and collect the damaged item later.
## Wrong item
Keep the item closed and report it in My Orders under "wrong item". You get a 200 rupee voucher for the trouble.
## Missing parts
We send missing parts free of charge within three days. You do not have to send the appliance back.""")
doc("warranty", "Warranty", "2026-01-01", """
## Length of the warranty
| Category | Years | Motor or heating element |
|---|---|---|
| Mixers and blenders | 2 | 5 |
| Induction cooktops | 1 | 3 |
| Kettles and toasters | 1 | 1 |
| Air fryers | 2 | 2 |
| Water purifiers | 1 | 4 |
| Rice cookers | 2 | 3 |
## What is not covered
Scratches, broken glass jars, limescale and damage from wrong voltage are not covered. Commercial use ends the warranty.
## Making a claim
Register the appliance within 60 days to get six additional months. For a claim you need the invoice and the serial number on the bottom of the appliance.""")
doc("service-centres", "Service centres", "2026-05-12", """
## Addresses
| City | Place | Open | Phone |
|---|---|---|---|
| Pune | Baner Road 118 | Mon to Sat 10 to 19 | 020 5550 118 |
| Mumbai | Andheri East, Unit 7 | Mon to Sat 10 to 18 | 022 5550 207 |
| Nagpur | Sitabuldi 42 | Mon to Fri 11 to 17 | 0712 555 042 |
| Bengaluru | Indiranagar 9 | Tue to Sun 10 to 18 | 080 5550 309 |
## Repair times
Simple repairs take two days, repairs with ordered parts up to ten days. In Pune we lend you an appliance for the duration of a mixer repair.
## Costs after the warranty
The estimate costs 150 rupees and is deducted from the repair. We only repair after you agree to the estimate.""")
doc("payment", "Payment", "2026-03-18", """
## Ways to pay
We accept UPI, credit and debit cards, net banking, gift cards and cash on delivery. Cash on delivery is possible up to 5,000 rupees and costs 40 rupees.
## Instalments
From 6,000 rupees you can pay in 3, 6 or 9 monthly instalments with a credit card. Three instalments are free of interest; six and nine cost 13 percent a year.
## Failed payment
If money was deducted but no order appears, it returns by itself within three working days. Please do not pay again before that.""")
doc("gift-cards", "Gift cards", "2026-01-10", """
## Buying
Gift cards are available from 250 to 10,000 rupees and arrive by email within ten minutes.
## Redeeming
Enter the 16-digit code at checkout. A gift card is valid for 12 months. Up to three cards can be combined in one order.
## Lost cards
With the invoice we can block a lost code and issue a new one. This is possible once per card.""")
doc("plus", "Kaveri Plus membership", "2026-06-01", """
## Levels
| Level | Spent in 12 months | Points per 100 rupees | Extras |
|---|---|---|---|
| Silver | from 0 | 1 | birthday voucher |
| Gold | from 15,000 rupees | 2 | free delivery in zones A to C |
| Platinum | from 40,000 rupees | 4 | free express, own service line |
## Points
100 points are worth 50 rupees. Points expire after 18 months. They cannot be paid out in cash.
## Ending the membership
You can leave at any time in My Account. Points that have not been used are lost.""")
doc("account", "Account and login", "2026-02-22", """
## Forgotten password
Choose "Forgot password" on the login page. The code is valid for 15 minutes. After five wrong attempts the account is locked for one hour.
## Deleting the account
Delete your account in My Account under Privacy. Personal data are erased within 30 days; invoices are kept for eight years because the tax law requires it.
## Two-step login
Switch it on under Security. You can use an authenticator app or SMS. Recovery codes are shown only once.""")
doc("privacy", "Privacy", "2026-05-01", """
## What we store
Name, address, orders and conversations with the service desk. Recordings of calls are deleted after 90 days.
## Your rights
You can ask for a copy of your data. We answer within 30 days. Contact: privacy@kaverihome.example.
## Partners
Couriers receive name, address and phone number. We do not sell data.""")
doc("business", "Orders from companies", "2026-03-30", """
## Discounts
From 20 pieces 8 percent, from 50 pieces 12 percent, from 200 pieces by agreement. Gift wrapping costs 30 rupees per piece.
## Payment terms
Companies with a GST number can pay within 30 days after a check. The first order has to be paid in advance.
## Delivery to several addresses
Up to 500 addresses can be uploaded as a CSV file. The minimum is ten pieces per order.""")
doc("installation", "Installation service", "2026-04-02", """
## Water purifier
Installation is included in the price. A technician comes within three days of delivery. The tap connection must not be older than ten years.
## Induction cooktop
Built-in models are installed for 600 rupees. A 16 ampere socket has to exist already; we do not do electrical work.
## Changing an appointment
Appointments can be moved free of charge until 18:00 on the day before. After that we charge 200 rupees.""")
doc("spare-parts", "Spare parts prices", "2026-06-15", """
## Price list
| Part | For | Number | Price |
|---|---|---|---|
| Steel jar 1.5 l | MX-210, MX-410 | P-1150 | 890 rupees |
| Chutney jar 0.4 l | MX-210, MX-410 | P-1140 | 540 rupees |
| Filter set | WP-9 | P-9001 | 1,250 rupees |
| Basket | AF-30 | P-3010 | 760 rupees |
| Inner pot | RC-18 | P-1801 | 980 rupees |
| Lid gasket | PC-5 | P-0501 | 160 rupees |
## How long are parts available?
We keep spare parts for seven years after a model has been discontinued.""")
P = {"MX-210": ("Mixer grinder", "550 W, three jars, 3.4 kg, 18,000 turns per minute", "3,290", {"E1": "The jar is not locked. Turn it until it clicks.", "E2": "The motor is too hot. Wait 30 minutes.", "E5": "The voltage is too low. Use another socket."}, "Rinse the jars right after use. Wipe the base with a damp cloth. Sharpen the blades once a month by grinding a handful of rock salt.", "Never run it for longer than 5 minutes at a time. Fill the jars only up to two thirds."),
     "MX-410": ("Mixer grinder", "750 W, four jars, 4.1 kg, 21,000 turns per minute", "5,490", {"E1": "The lid is open. Press it down.", "E2": "The motor is overloaded. Take half of it out and press the red button on the bottom.", "E7": "The speed sensor is defective. Contact a service centre."}, "The jars can go into the dishwasher, but not the lids. Wipe the base with a damp cloth.", "Never run it for longer than 10 minutes at a time. Hot liquids only with the small lid open."),
     "IC-80": ("Induction cooktop", "2,000 W, ten levels, 2.6 kg, timer up to 180 minutes", "2,890", {"E0": "No pan or an unsuitable pan. The bottom has to be magnetic.", "E3": "The fan is blocked. Clean the slots on the back.", "E5": "The surface is hotter than 260 degrees. Let it cool down."}, "Let it cool, then wipe with vinegar and water. No steel wool.", "People with a pacemaker keep a distance of 60 cm. Never put empty pans on it."),
     "AF-30": ("Air fryer", "1,400 W, 4 litres, 80 to 200 degrees, 4.8 kg", "6,990", {"E1": "The basket is not in properly. Push it until it clicks.", "E2": "The temperature sensor is defective. Contact a service centre.", "E4": "Overheated. Pull the plug and wait 20 minutes."}, "Basket and tray can go into the dishwasher. Wipe the heating element only when cold.", "Keep 15 cm distance from the wall. Do not fill in oil: more than two spoons can smoke."),
     "WP-9": ("Water purifier", "RO and UV, 9 litres, 60 W, up to 2,000 ppm", "13,900", {"E1": "The tank is empty and no water is coming in. Check the tap.", "E6": "The filter is used up. Change the filter set P-9001.", "E9": "A leak. Close the tap and call the service."}, "Change the filter set every 12 months or after 3,000 litres. Clean the tank every three months with the cleaning programme: hold the button for 5 seconds.", "Only for drinking water from the mains or a clean well. Throw away the first two tanks after changing the filter."),
     "KT-17": ("Electric kettle", "1,500 W, 1.7 litres, 1.1 kg, switches itself off", "1,190", {"red light": "It was switched on without water. Wait 15 minutes, then fill it."}, "Descale once a month: half vinegar and half water, boil, leave for 30 minutes, rinse twice.", "Do not fill above the MAX mark. Only use it on its own base."),
     "PC-5": ("Pressure cooker", "5 litres, steel, for gas and induction, 80 kPa", "2,450", {}, "Take out the gasket and wash it by hand. Replace the gasket once a year (part P-0501).", "Never open it while the red pin is up. Fill it only up to two thirds, with pulses only half."),
     "RC-18": ("Rice cooker", "700 W, 1.8 litres, keeps warm for 12 hours", "2,190", {"E1": "The inner pot is missing or crooked.", "E3": "The sensor on the bottom is dirty. Wipe it dry."}, "Wash the inner pot by hand with a soft sponge. Do not use the dishwasher.", "Dry the outside of the pot before putting it in. Rice to water 1 to 2 by volume."),
     "HB-6": ("Hand blender", "600 W, two speeds, 0.9 kg, steel foot", "1,790", {"blinking light": "Too hot. Wait 10 minutes."}, "Rinse the steel foot under running water. Never put the handle into water.", "Never run it for longer than 60 seconds at a time. Pull the plug before touching the blades."),
     "TS-2": ("Toaster", "850 W, two slots, seven levels, 1.3 kg", "1,490", {}, "Empty the crumb tray once a week. No water inside.", "Never reach in with a fork. Pull the plug if a slice is stuck.")}
for c, (kind, spec, price, errors, clean, safe) in P.items():
    doc("manual-" + c.lower(), f"Manual {kind} {c}", "2025-11-01", f"## Technical data\n{kind} {c}: {spec}. Price: {price} rupees.\n" + (("## Error messages\n| Display | Meaning and remedy |\n|---|---|\n" + "\n".join(f"| {k} | {v} |" for k, v in errors.items()) + "\n") if errors else "") + f"## Cleaning and care\n{clean}\n## Safety\n{safe}")
doc("hr-leave", "Leave and holidays (staff)", "2026-01-05", """
## Days of leave
Every employee has 24 days of leave a year. Up to eight days can be taken into the next year, until the end of March.
## Parents
Mothers receive 26 weeks, fathers four weeks of paid leave.
## Sick leave
Twelve days a year. From the third day on we need a certificate from a doctor.""", "staff")
doc("hr-expenses", "Travel expenses (staff)", "2026-03-11", """
## Limits
Hotel up to 4,500 rupees a night, in Mumbai, Delhi and Bengaluru up to 7,000 rupees. Meals 900 rupees a day without receipts.
## Handing in
Within 30 days after the trip in the tool Karcha. Later claims need the approval of the head of department.
## Trains and flights
Flights only for journeys of more than 700 km. Otherwise train, second class with air conditioning.""", "staff")
doc("support-guide", "Guide for the service desk (staff)", "2026-05-20", """
## Goodwill
Agents may give up to 500 rupees of goodwill per case, team leaders up to 3,000 rupees. Above that the head of service decides.
## Handing over
Hand over to a person at once: injuries, burning smell, threats of legal action, requests by the press.
## Tone
Short sentences, no blame. Say what happens next and by when.""", "staff")
doc("salary-bands", "Salary bands (HR only)", "2026-04-01", """
## Bands
Service desk 3.6 to 5.4 lakh, team leaders 7 to 9.5 lakh, engineers 12 to 28 lakh rupees a year.
## Review
Salaries are reviewed every April.""", "hr")
doc("incident-0612", "Incident report 12 June 2026 (staff)", "2026-06-14", """
## What happened
On 12 June between 10:05 and 11:47 no payments by UPI were possible. 1,312 orders failed.
## Cause
An expired certificate at the payment provider PayNadi. Our monitoring did not check the date of expiry.
## Measures
A daily check of all certificates, alarm 21 days before expiry. A second payment provider by September.""", "staff")
def passages(names=None, by="heading"):                                       # cut at the headings: list of (id, document, heading, text)
    out = []
    for n, (title, date, group, text) in DOCS.items():
        if names and n not in names: continue
        for part in re.split(r"\n?(?=## )", text):
            if part.strip(): h, b = part.strip().split("\n", 1); h = h[3:]; out.append((f"{n}#{h}", n, h, b))
    return out
# question, patterns that have to occur in a right answer (all of them), sources, kind
Q = [("How long do I have to send back a mixer?", ["45"], ["returns-2026#Return window"], "plain"), ("Until when can I return a frying pan?", ["30"], ["returns-2026#Return window"], "plain"), ("Is pickup of a return free?", ["999|79"], ["returns-2026#How to send something back"], "plain"), ("I paid with UPI. When is my money back?", ["24"], ["refunds#When the money arrives"], "plain"), ("How fast does the refund reach my credit card?", ["five|5"], ["refunds#When the money arrives"], "plain"),
     ("I paid cash. How do I get my refund?", ["bank"], ["refunds#Cash on delivery"], "plain"), ("How many days until my parcel arrives in Nashik?", ["2|two"], ["delivery#Delivery times"], "table"), ("What does shipping to Ladakh cost?", ["249"], ["delivery#Delivery times"], "table"), ("Can I get it by tomorrow in Mumbai, and for how much?", ["149"], ["delivery#Express"], "plain"), ("How many times does the courier try?", ["three|3"], ["delivery#Failed delivery"], "plain"),
     ("What does a tracking number look like?", ["KH"], ["delivery#Tracking"], "plain"), ("Until when can I call off my order?", ["pack|three hours|3 hours"], ["cancel#Cancelling"], "plain"), ("I moved house, can I still change where it goes?", ["warehouse|My Orders"], ["cancel#Changing the address"], "plain"), ("My blender arrived broken, what now?", ["48|photo"], ["damaged#What to do"], "plain"), ("They sent me the wrong thing. Do I get something for it?", ["200"], ["damaged#Wrong item"], "plain"),
     ("How long is the guarantee on an air fryer?", ["2|two"], ["warranty#Length of the warranty"], "table"), ("How long is the motor of a mixer covered?", ["5|five"], ["warranty#Length of the warranty"], "table"), ("Does the warranty cover a cracked glass jar?", ["not|no"], ["warranty#What is not covered"], "plain"), ("How do I get six extra months of warranty?", ["60|regist"], ["warranty#Making a claim"], "plain"), ("When is the service centre in Nagpur open?", ["11"], ["service-centres#Addresses"], "table"),
     ("Phone number of the repair shop in Bengaluru?", ["080 ?5550 ?309"], ["service-centres#Addresses"], "table"), ("What does a repair estimate cost?", ["150"], ["service-centres#Costs after the warranty"], "plain"), ("Up to what amount can I pay cash at the door?", ["5,?000"], ["payment#Ways to pay"], "plain"), ("Can I pay in instalments without interest?", ["three|3"], ["payment#Instalments"], "plain"), ("Money was taken but there is no order!", ["three|3"], ["payment#Failed payment"], "plain"),
     ("How long is a gift card valid?", ["12|twelve"], ["gift-cards#Redeeming"], "plain"), ("I lost my gift card code", ["invoice|block|new"], ["gift-cards#Lost cards"], "plain"), ("How much do I have to spend to become Gold?", ["15,?000"], ["plus#Levels"], "table"), ("How much are 100 points worth?", ["50"], ["plus#Points"], "plain"), ("How long is the code for a new password valid?", ["15"], ["account#Forgotten password"], "plain"),
     ("Why do you keep my invoices after I delete my account?", ["tax|eight|8"], ["account#Deleting the account"], "plain"), ("How long do you keep recordings of phone calls?", ["90"], ["privacy#What we store"], "plain"), ("Discount for 60 kettles for my company?", ["12"], ["business#Discounts"], "plain"), ("What does it cost to have a built-in cooktop installed?", ["600"], ["installation#Induction cooktop"], "plain"), ("Can I move the appointment with the technician?", ["18|200"], ["installation#Changing an appointment"], "plain"),
     ("What does E2 mean on the MX-410?", ["overload|half|red button"], ["manual-mx-410#Error messages"], "code"), ("MX-210 shows E2", ["hot|30"], ["manual-mx-210#Error messages"], "code"), ("E5 on the IC-80", ["260|cool|hot"], ["manual-ic-80#Error messages"], "code"), ("WP-9 error E6", ["filter"], ["manual-wp-9#Error messages"], "code"), ("AF-30 display says E4", ["20|heat"], ["manual-af-30#Error messages"], "code"),
     ("Price of part P-3010", ["760"], ["spare-parts#Price list"], "code"), ("What does P-9001 cost?", ["1,?250"], ["spare-parts#Price list"], "code"), ("How many watts does the KT-17 have?", ["1,?500"], ["manual-kt-17#Technical data"], "code"), ("How do I get rid of limescale in the kettle?", ["vinegar"], ["manual-kt-17#Cleaning and care"], "plain"), ("May the jars of the MX-410 go into the dishwasher?", ["yes|can"], ["manual-mx-410#Cleaning and care"], "code"),
     ("How far away from the wall must the air fryer stand?", ["15"], ["manual-af-30#Safety"], "plain"), ("How often do I have to change the filter of the water purifier?", ["12|3,?000"], ["manual-wp-9#Cleaning and care"], "plain"), ("Is induction safe with a pacemaker?", ["60"], ["manual-ic-80#Safety"], "plain"),
     ("I'm a Gold member in Nashik: what do I pay for delivery of a 300 rupee item?", ["free|0|nothing"], ["plus#Levels", "delivery#Delivery times"], "two sources"), ("The filter set for my purifier: which number, and what does it cost?", ["P-?9001", "1,?250"], ["manual-wp-9#Error messages", "spare-parts#Price list"], "two sources"), ("My two-and-a-half-year-old mixer has a dead motor. Is that still covered?", ["yes|covered|5|five"], ["warranty#Length of the warranty"], "table"),
     ("How many days of leave do employees have?", ["24"], ["hr-leave#Days of leave"], "staff"), ("What may a hotel in Delhi cost on a business trip?", ["7,?000"], ["hr-expenses#Limits"], "staff"), ("How much goodwill may a team leader give?", ["3,?000"], ["support-guide#Goodwill"], "staff"), ("What caused the outage on 12 June?", ["certificate"], ["incident-0612#Cause"], "staff"),
     ("Do you deliver to Nepal?", [], [], "no answer"), ("Do you sell washing machines?", [], [], "no answer"), ("Who is the head of Kaveri Home?", [], [], "no answer"), ("Is the MX-410 available in red?", [], [], "no answer"), ("Can I pay with Bitcoin?", [], [], "no answer")]
def right(answer, patterns): return bool(patterns) and all(re.search(rf"(?<![\d,.])(?:{p})", answer, re.I) for p in patterns)
REFUSE = r"not (in|contain|mention|state|provid|specif|given|find|known|avail|list|inclu|cover|say|answer|have)|n't (contain|mention|state|provide|specify|know|find|include|have|say|list|cover)|no information|no answer|unknown|cannot answer|can't answer|unable to"
def refused(answer): return bool(re.search(REFUSE, answer, re.I))
