# Original evergreen guides for Today's Recalls. Plain HTML bodies; build.py wraps them in the site layout.
# Each entry: slug, title, description, section ("cars" | "food" | "products" | "general"), body, faq [(q, a)].

GUIDES = [
{
"slug": "check-car-recall-by-vin",
"title": "How to Check If Your Car Has a Recall (Using Your VIN)",
"desc": "A simple step-by-step guide to finding open recalls on your car with your 17-character VIN, where to find the VIN, and what to do next.",
"section": "cars",
"body": """
<p>Millions of cars on U.S. roads have a safety recall that was never repaired. Most owners simply never saw the letter, or bought the car used. Checking takes about two minutes and it is free.</p>
<h2>Step 1: Find your VIN</h2>
<p>Your Vehicle Identification Number (VIN) is a 17-character code made of letters and numbers. You can find it in several places:</p>
<ul><li>On the driver's side of the dashboard, visible through the bottom of the windshield.</li>
<li>On a sticker inside the driver's door frame.</li>
<li>On your vehicle registration card or title.</li>
<li>On your auto insurance card or policy documents.</li></ul>
<p>Write it down carefully. VINs never use the letters I, O or Q, so a character that looks like an O is a zero.</p>
<h2>Step 2: Enter the VIN in the official lookup</h2>
<p>Go to the National Highway Traffic Safety Administration (NHTSA) recall page at <a href="https://www.nhtsa.gov/recalls" rel="nofollow noopener" target="_blank">nhtsa.gov/recalls</a> and type in your VIN. The tool shows any safety recall that has not been repaired on that specific vehicle in the last 15 years. Most car brands also offer the same lookup on their own websites.</p>
<h2>Step 3: Read the result</h2>
<p><b>"0 unrepaired recalls"</b> means there is no open safety recall on record for your exact car right now. Check again every few months, because new recalls are announced every week.</p>
<p><b>An open recall</b> means the repair has not been done on your car. The result explains the problem, the risk and the fix.</p>
<h2>Step 4: Book the free repair</h2>
<p>Call any authorized dealer for your brand, give them your VIN and ask to schedule the recall repair. Safety recall repairs are done free of charge. If parts are not available yet, ask the dealer to note your VIN so they can call you, and ask whether there is any interim advice, such as not using a certain feature.</p>
<h2>Why model-year lists are not enough</h2>
<p>Recall lists for a make, model and year (like the pages on this site) are a great way to learn what problems a car may have. But a recall often covers only cars built in certain factories or date ranges. Only the VIN check tells you whether <b>your</b> car is included and whether it was already fixed.</p>
<p>Start by <a href="/cars/">browsing recalls for your make and model</a>, then confirm with your VIN.</p>
""",
"faq": [("Is it free to check a car for recalls?", "Yes. The NHTSA VIN lookup and the manufacturers' lookups are free, and recall repairs are free at authorized dealers."),
        ("Does the VIN lookup show every recall?", "It shows safety recalls that have not been repaired on that vehicle for roughly the last 15 years. It may not show very new recalls that were announced in the last few days, and it does not cover tires or child seats separately."),
        ("Can I check a used car before I buy it?", "Yes. Ask the seller for the VIN and run it through the lookup before you pay. Private sellers are not required to fix recalls before selling.")],
},
{
"slug": "are-car-recall-repairs-free",
"title": "Are Car Recall Repairs Free? What Owners Should Know",
"desc": "Recall repairs are free at authorized dealers. Learn the exceptions, what to do if you already paid for the repair, and how long you have.",
"section": "cars",
"body": """
<p>Short answer: <b>yes</b>. When a vehicle has a safety recall, the manufacturer must offer a remedy at no cost to the owner. You do not need to be the original owner, and the car does not need to be under warranty.</p>
<h2>What "free" covers</h2>
<p>The remedy is usually a repair, but it can also be a replacement part, a software update, or in rare cases a buyback or replacement vehicle. The parts and labor for the recall remedy are covered. Other work the dealer suggests during the visit is not part of the recall, so ask before you approve anything extra.</p>
<h2>Is there an age limit?</h2>
<p>Under U.S. law, the free remedy requirement generally applies to vehicles that are not more than 15 years old when the recall is announced. Older vehicles may still be covered if the manufacturer chooses to fix them. Tires have a shorter window, so act quickly on tire recalls.</p>
<h2>I already paid to fix the problem. Can I get my money back?</h2>
<p>Often, yes. Manufacturers usually have a reimbursement plan for owners who paid for the same repair before the recall was announced. Keep your receipts and contact the manufacturer's customer service with your VIN and proof of payment. The recall notice usually explains the deadline.</p>
<h2>What if the dealer says parts are not available?</h2>
<p>This is common in the first weeks of a large recall. Ask the dealer to put your VIN on the parts waiting list and follow the interim instructions in the owner letter. If the recall says <b>do not drive</b>, ask the dealer or manufacturer about towing and a loaner or rental car. Read more about <a href="/guides/do-not-drive-park-outside-warnings/">do-not-drive and park-outside warnings</a>.</p>
<h2>How do I make sure my car gets fixed?</h2>
<p>Check your VIN at the official NHTSA lookup (<a href="/guides/check-car-recall-by-vin/">here is how</a>), call any authorized dealer for your brand, and keep the repair order showing the recall was completed.</p>
""",
"faq": [("Do I have to go back to the dealer where I bought the car?", "No. Any authorized dealer for your brand can do recall repairs."),
        ("Can a dealer charge me for a recall repair?", "No. The recall remedy is free. Extra repairs that are not part of the recall can cost money, so ask before approving them."),
        ("Does a recall expire?", "Recalls stay open until the repair is done. For tire recalls and some reimbursement plans there are deadlines, so act soon.")],
},
{
"slug": "do-not-drive-park-outside-warnings",
"title": "\"Do Not Drive\" and \"Park Outside\" Recall Warnings Explained",
"desc": "Some recalls tell owners to stop driving or to park outside because of crash or fire risk. Here is what these warnings mean and what to do.",
"section": "cars",
"body": """
<p>Most recalls ask you to schedule a repair soon. A small number are urgent enough that NHTSA and the manufacturer add a special consumer warning. On our recall pages these appear as red labels.</p>
<h2>"Do not drive"</h2>
<p>This warning means the defect is so dangerous that the vehicle should not be driven at all until it is repaired. A well-known example is older air bag inflators that can rupture and spray metal fragments in a crash.</p>
<p><b>What to do:</b> stop driving the car, call an authorized dealer, and ask them to arrange towing to the dealership. Many manufacturers offer free towing and a loaner or rental car for do-not-drive recalls. Ask about it directly.</p>
<h2>"Park outside"</h2>
<p>This warning means there is a fire risk, sometimes even when the car is turned off. Owners are advised to park outside and away from houses, garages and other buildings until the repair is done.</p>
<p><b>What to do:</b> park in the open, away from structures and other vehicles where possible, and book the repair as soon as you can. Do not charge an electric vehicle in a garage if the recall mentions a battery fire risk.</p>
<h2>How to know if your car has one of these warnings</h2>
<p>Enter your VIN in the official NHTSA lookup. Any open recall with a do-not-drive or park-outside advisory is shown at the top. You can also look at the <a href="/cars/">recall list for your make, model and year</a> on this site, where these recalls are marked in red.</p>
""",
"faq": [("Will the manufacturer tow my car for free?", "For do-not-drive recalls many manufacturers offer free towing and alternative transportation. Ask the dealer or the manufacturer's customer service line."),
        ("Is it safe to drive to the dealer?", "Not if the recall says do not drive. Ask for towing instead.")],
},
{
"slug": "how-to-choose-a-reliable-used-car",
"title": "How to Choose a Reliable Used Car: A Checklist",
"desc": "A practical checklist for buying a used car: model years to avoid, open recalls, owner complaints, inspection and paperwork.",
"section": "cars",
"body": """
<p>Two used cars of the same model can be very different. A few checks before you pay can save you thousands of dollars and a lot of stress.</p>
<h2>1. Research the model year, not only the model</h2>
<p>Car makers change engines, transmissions and electronics from year to year. One year can be excellent while the next has a common transmission or steering problem. Look up the <b>best and worst years</b> for the model you want. Our pages compare years using official owner complaints, for example the <a href="/cars/honda/civic/best-worst-years/">Honda Civic best and worst years</a>.</p>
<h2>2. Read the owner complaints</h2>
<p>Complaints filed with NHTSA show what real owners report: the part that failed, the mileage and what happened. Look for patterns, such as many reports of the same problem at similar mileage.</p>
<h2>3. Check the VIN for open recalls</h2>
<p>Private sellers do not have to fix recalls before selling. Run the VIN through the official lookup (<a href="/guides/check-car-recall-by-vin/">how to check</a>). An open recall is not a reason to walk away, since the fix is free, but get it repaired soon after buying.</p>
<h2>4. Get a vehicle history report</h2>
<p>A history report can show accidents, flood or salvage titles, odometer problems and the number of owners. Be careful with any car that has a salvage, rebuilt or flood title.</p>
<h2>5. Pay for an independent inspection</h2>
<p>A pre-purchase inspection by a mechanic you choose usually costs much less than a single major repair. Ask them to check the known problems for that model year.</p>
<h2>6. Test drive with a plan</h2>
<p>Drive at city and highway speeds, test the brakes, listen for noises, check that warning lights go off after starting, and try every electronic feature.</p>
<h2>7. Check the paperwork</h2>
<p>Make sure the VIN on the car matches the title, the seller's name matches the title, and there are no unpaid loans on the vehicle.</p>
""",
"faq": [("Should I avoid a car that has had recalls?", "Not necessarily. Almost every model has recalls, and the fixes are free. What matters more is whether the recalls were repaired and how many serious owner complaints the model year has."),
        ("What mileage is too high for a used car?", "It depends on the model and how it was maintained. Service records and an inspection tell you more than the mileage alone.")],
},
{
"slug": "what-to-do-food-recall",
"title": "What to Do If Food You Bought Is Recalled",
"desc": "Found out a food you bought has been recalled? Here is how to check lot codes, get a refund, clean up safely and when to see a doctor.",
"section": "food",
"body": """
<p>Food recalls are common. Most are about undeclared allergens or possible bacteria. Here is what to do if something in your kitchen might be affected.</p>
<h2>1. Check if your product matches</h2>
<p>Recalls usually cover specific <b>lot codes, "best by" dates or UPC barcodes</b>, not every package of a brand. Compare the details on the recall notice with your package. On our <a href="/food/">food recall pages</a> these details are listed under "Lot codes / dates".</p>
<h2>2. Do not eat it</h2>
<p>If it matches, or if you are not sure, do not eat it, cook with it or give it away. Do not taste it to "check" it.</p>
<h2>3. Return it or throw it away</h2>
<p>Most stores give a full refund for recalled products, often even without a receipt. The recall notice explains whether to return the product or throw it away. If you throw it away, seal it in a bag so pets and other people cannot get to it.</p>
<h2>4. Clean surfaces if the recall is about bacteria</h2>
<p>For recalls involving Listeria, Salmonella or E. coli, wash shelves, drawers, cutting boards and containers that touched the product with hot, soapy water. Wash your hands afterwards. Listeria can grow at refrigerator temperatures, so clean the fridge too.</p>
<h2>5. Watch for symptoms</h2>
<p>If you already ate the product and feel sick (for example fever, vomiting, diarrhea or, for allergens, an allergic reaction), contact a doctor. Pregnant women, young children, older adults and people with weak immune systems should call a doctor even with mild symptoms after eating a product recalled for Listeria.</p>
<h2>Understanding how serious a recall is</h2>
<p>The FDA labels recalls as Class I, II or III. <a href="/guides/fda-recall-classes-explained/">Learn what each class means</a>.</p>
""",
"faq": [("Can I get a refund without a receipt?", "Many stores give refunds for recalled products without a receipt. Check the recall notice or ask the store."),
        ("Is it safe if I cook the food thoroughly?", "Do not rely on cooking. Follow the recall notice and do not eat the product.")],
},
{
"slug": "fda-recall-classes-explained",
"title": "FDA Recall Classes Explained: Class I, II and III",
"desc": "What the FDA's Class I, Class II and Class III recall labels mean, with examples, so you know how serious a food recall is.",
"section": "food",
"body": """
<p>Every FDA recall in the enforcement reports gets a class. The class tells you how dangerous the problem is, not how many products are affected.</p>
<h2>Class I: the most serious</h2>
<p>There is a reasonable probability that using or eating the product will cause serious health problems or death. Examples: foods that may contain Listeria monocytogenes, or products with an undeclared major allergen such as peanuts that can cause a severe reaction.</p>
<h2>Class II</h2>
<p>Using the product may cause temporary or medically reversible health problems, or the chance of serious harm is remote. Many allergen labeling and contamination recalls fall here.</p>
<h2>Class III</h2>
<p>Using the product is not likely to cause health problems, but it breaks FDA rules. Examples include certain labeling errors that do not involve safety.</p>
<h2>Other terms you will see</h2>
<p><b>Voluntary:</b> the company started the recall itself, which is the most common case. <b>Ongoing / Terminated:</b> whether the recall is still active or the FDA considers it completed. <b>Distribution pattern:</b> the states or countries where the product was sold.</p>
<p>See the <a href="/food/">latest food recalls</a>, each with its class, reason and lot codes.</p>
""",
"faq": [("Does Class I mean the product made people sick?", "Not always. It means there is a reasonable probability of serious harm. Some Class I recalls happen before anyone gets sick."),
        ("Who decides the class?", "The FDA assigns the class after reviewing the health risk.")],
},
{
"slug": "common-reasons-for-food-recalls",
"title": "The Most Common Reasons for Food Recalls",
"desc": "Undeclared allergens, Listeria, Salmonella, E. coli and foreign objects: the main reasons foods are recalled in the U.S. and what they mean for you.",
"section": "food",
"body": """
<p>Reading recall notices can be confusing. Most food recalls come down to a handful of reasons.</p>
<h2>Undeclared allergens</h2>
<p>This is one of the most frequent reasons. The product contains an allergen that is not listed on the label, often because of a packaging mix-up. U.S. law recognizes nine major food allergens: milk, eggs, fish, shellfish, tree nuts, peanuts, wheat, soybeans and sesame. For people with allergies this can be dangerous. For everyone else the food is usually safe.</p>
<h2>Listeria monocytogenes</h2>
<p>A bacterium that can grow even in the refrigerator. It is found in ready-to-eat foods such as deli meats, soft cheeses, salads and frozen vegetables. It is especially dangerous for pregnant women, newborns, older adults and people with weak immune systems.</p>
<h2>Salmonella</h2>
<p>Often linked to poultry, eggs, produce, spices and snack foods. It typically causes fever, diarrhea and stomach cramps.</p>
<h2>E. coli (especially O157:H7 and other STEC strains)</h2>
<p>Linked to ground beef, leafy greens, sprouts and flour. Some strains can cause severe illness and kidney problems.</p>
<h2>Foreign material</h2>
<p>Pieces of plastic, metal, glass or rubber found in the product. These can cause cuts or choking.</p>
<h2>Other reasons</h2>
<p>Unapproved ingredients, too much of a substance (such as lead in some spices), problems with processing temperature, or products sold without required inspection.</p>
<p>Browse the <a href="/food/">latest food recalls</a> to see the exact reason for each one.</p>
""",
"faq": [("Is a food with an undeclared allergen safe for me?", "If you do not have that allergy, it is usually safe, but follow the recall notice. If you do have the allergy, do not eat it."),
        ("Why are so many recalls about Listeria?", "Listeria can survive in food plants and grow at cold temperatures, so companies test for it often and recall products when it is found.")],
},
{
"slug": "what-to-do-product-recall",
"title": "A Product You Own Was Recalled: What Now?",
"desc": "How to handle a consumer product recall: stop using it, get a refund, repair or replacement, and how to hear about future recalls.",
"section": "products",
"body": """
<p>Consumer product recalls cover everything from children's toys and furniture to heaters, chargers and helmets. They are announced by the U.S. Consumer Product Safety Commission (CPSC) together with the company.</p>
<h2>1. Stop using the product</h2>
<p>Most recall notices say to stop using the product immediately. Keep it away from children while you sort things out.</p>
<h2>2. Check the model or batch number</h2>
<p>Recalls often cover only certain models, colors, batch numbers or sale dates. Compare the details in the notice with the label on your product.</p>
<h2>3. Contact the company for the remedy</h2>
<p>The notice tells you the remedy: a <b>refund</b>, a free <b>repair kit</b>, or a <b>replacement</b>. It also lists how to contact the company (phone, email or website). Some companies ask you to send a photo of the product after you cut a cord or mark it, to prove it was destroyed.</p>
<h2>4. Do not sell or give it away</h2>
<p>It is illegal to sell recalled products in the U.S. Do not list them on marketplaces or donate them.</p>
<h2>5. Hear about future recalls</h2>
<p>Register new products with the manufacturer when you buy them, especially children's products, so the company can contact you directly. You can also check our <a href="/products/">product recall list</a> from time to time.</p>
""",
"faq": [("Can I get a refund without the receipt?", "Often yes. The recall remedy is usually available to anyone who owns the product, not only the original buyer."),
        ("Is it illegal to sell a recalled product?", "Yes, selling a recalled consumer product is prohibited in the U.S.")],
},
{
"slug": "how-to-report-a-safety-problem",
"title": "How to Report a Car, Food or Product Safety Problem",
"desc": "Where to report a vehicle defect, a food safety problem or a dangerous product in the U.S., and why your report matters.",
"section": "general",
"body": """
<p>Many recalls start with reports from ordinary people. If a car, food or product hurt you or nearly did, reporting it helps the agencies spot patterns.</p>
<h2>Vehicles, tires and car seats: NHTSA</h2>
<p>File a vehicle safety complaint at <a href="https://www.nhtsa.gov/report-a-safety-problem" rel="nofollow noopener" target="_blank">nhtsa.gov</a>. Have your VIN, mileage and a clear description of what happened. These reports are the "owner complaints" you see on our <a href="/cars/">car problem pages</a>. When NHTSA sees many similar complaints, it can open an investigation that may lead to a recall.</p>
<h2>Food, supplements and cosmetics: FDA</h2>
<p>Report problems through the FDA's Safety Reporting Portal or MedWatch, or call the consumer complaint coordinator for your state. For meat, poultry and egg products, contact the USDA's Food Safety and Inspection Service.</p>
<h2>Consumer products: CPSC</h2>
<p>Report unsafe products, injuries or near misses at <a href="https://www.saferproducts.gov" rel="nofollow noopener" target="_blank">SaferProducts.gov</a>.</p>
<h2>Tips for a useful report</h2>
<ul><li>Write what happened in order, with dates.</li><li>Include model numbers, lot codes or the VIN.</li><li>Keep the product and packaging if it is safe to do so.</li><li>Add photos if you can.</li></ul>
""",
"faq": [("Will my name be public?", "Agencies generally remove personal information before publishing complaint data."),
        ("Does one report make a difference?", "Yes. Investigations often start when several similar reports add up.")],
},
{
"slug": "how-we-make-this-site",
"title": "How Today's Recalls Works: Our Data and Methods",
"desc": "Where our recall and complaint data comes from, how often it is updated, and how we rank the best and worst model years.",
"section": "general",
"body": """
<p>We built this site because official recall information is public but hard to search. Here is exactly how it works.</p>
<h2>Where the data comes from</h2>
<ul><li><b>Vehicle recalls and owner complaints:</b> the National Highway Traffic Safety Administration (NHTSA).</li>
<li><b>Food recalls:</b> the FDA's enforcement reports (openFDA).</li>
<li><b>Consumer product recalls:</b> the Consumer Product Safety Commission (CPSC).</li></ul>
<p>All of this is public government information. Every page links to the official source.</p>
<h2>How often it is updated</h2>
<p>The site is rebuilt every day with the newest data from all three agencies.</p>
<h2>How we rank best and worst years</h2>
<p>For each model year we count the owner complaints filed with NHTSA and give extra weight to complaints that mention a crash, a fire or an injury. Because older cars have had more time to collect complaints, we divide by the number of years the car has been on the road. The newest model years are not ranked because there is not enough data yet. The numbers are not adjusted for how many cars were sold, so a very popular year can have more complaints simply because more people own it.</p>
<h2>What complaints are and are not</h2>
<p>Complaints are owners' own reports. NHTSA does not verify each one, and a complaint does not prove a defect. They are still useful for spotting common problems.</p>
<h2>Corrections</h2>
<p>If you find a mistake, please <a href="/contact/">contact us</a>.</p>
""",
"faq": [("Is this an official government website?", "No. We are an independent website that organizes public government data. Always confirm with the official source."),
        ("How current is the information?", "The site is rebuilt daily. Agencies sometimes publish with a delay of a few days.")],
},
]
