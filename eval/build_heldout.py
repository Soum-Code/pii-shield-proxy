"""Build the held-out Indian PII evaluation set (eval/heldout.jsonl). All values synthetic.

Markup used in the rows below:
  «N:..» PERSON  «H:..» PHONE  «E:..» EMAIL  «U:..» UPI  «C:..» PAN
  «A» «As» «Ah»    new valid Aadhaar (plain / spaced / hyphenated)
  «T» «Ts» «Th»    new Aadhaar with one mistyped digit (checksum fails)
  «=» «=s» «=h»    repeat the previous Aadhaar of this row
  «X» / «Y»        12-digit NON-PII number whose Verhoeff check fails / passes
"""

import json
import random
import re
from pathlib import Path

rng = random.Random(20261225)

_D = [
    [0, 1, 2, 3, 4, 5, 6, 7, 8, 9],
    [1, 2, 3, 4, 0, 6, 7, 8, 9, 5],
    [2, 3, 4, 0, 1, 7, 8, 9, 5, 6],
    [3, 4, 0, 1, 2, 8, 9, 5, 6, 7],
    [4, 0, 1, 2, 3, 9, 5, 6, 7, 8],
    [5, 9, 8, 7, 6, 0, 4, 3, 2, 1],
    [6, 5, 9, 8, 7, 1, 0, 4, 3, 2],
    [7, 6, 5, 9, 8, 2, 1, 0, 4, 3],
    [8, 7, 6, 5, 9, 3, 2, 1, 0, 4],
    [9, 8, 7, 6, 5, 4, 3, 2, 1, 0],
]
_P = [
    [0, 1, 2, 3, 4, 5, 6, 7, 8, 9],
    [1, 5, 7, 6, 2, 8, 3, 0, 9, 4],
    [5, 8, 0, 3, 7, 9, 6, 1, 4, 2],
    [8, 9, 1, 6, 0, 4, 3, 5, 2, 7],
    [9, 4, 5, 3, 1, 2, 6, 8, 7, 0],
    [4, 2, 8, 6, 5, 7, 3, 9, 0, 1],
    [2, 7, 9, 3, 8, 0, 6, 4, 1, 5],
    [7, 0, 4, 6, 9, 1, 3, 2, 5, 8],
]
_INV = [0, 4, 3, 2, 1, 5, 6, 7, 8, 9]


def check_digit(body: str) -> str:
    c = 0
    for i, ch in enumerate(reversed(body)):
        c = _D[c][_P[(i + 1) % 8][int(ch)]]
    return str(_INV[c])


def verhoeff_ok(number: str) -> bool:
    c = 0
    for i, ch in enumerate(reversed(number)):
        c = _D[c][_P[i % 8][int(ch)]]
    return c == 0


def valid12() -> str:
    while True:
        body = str(rng.randint(2, 9)) + "".join(str(rng.randint(0, 9)) for _ in range(10))
        if not body.startswith("91"):
            return body + check_digit(body)


def typo12() -> str:
    n = valid12()
    i = rng.randrange(1, 12)
    return n[:i] + str((int(n[i]) + rng.randint(1, 9)) % 10) + n[i + 1 :]


def fmt(n: str, style: str) -> str:
    sep = {"": "", "s": " ", "h": "-"}[style]
    return sep.join((n[:4], n[4:8], n[8:]))


TYPES = {"N": "PERSON", "H": "PHONE", "E": "EMAIL", "U": "UPI", "C": "PAN"}
TOKEN = re.compile(r"«([^»]*)»")

POSITIVE = r"""
Hi team, I am «N:Priya Raghunathan» and my refund has not arrived. Please call me on «H:+91 98451 22310».
Update my KYC: PAN «C:BKLPR4821M», Aadhaar «As».
Can you draft a mail to «E:hr.payroll@example.co.in» asking why my December salary was short by two days?
Mera naam «N:Rohit Sharma Tiwari» hai aur mera UPI «U:rohit.tiwari92@okaxis» pe paise nahi aaye.
I paid the electrician through «U:9845012767@ybl» yesterday but he says nothing came. What should I tell the bank?
Employee onboarding form: Name - «N:Ananya Chatterjee», Personal email - «E:ananya.ch@example.com», Mobile - «H:9831045672».
My Aadhaar number «Ah» is not linking to my PAN «C:AGWPC7735Q». Steps batao.
Ticket #4471: customer «N:Mohammed Irfan Sheikh» reports double debit; callback number «H:098190-44521».
Summarise this complaint from «N:Harpreet Kaur» about the gas cylinder booking, registered mobile «H:91 9872034561».
{"applicant": "«N:Lakshmi Narayanan»", "pan": "«C:CDFPN2290K»", "aadhaar": "«A»", "phone": "«H:9840123987»"}
Please verify Aadhaar «T» for the new tenant, he typed it from memory.
Write a polite reminder to «N:Mr. D'Souza» that the society maintenance is pending; his email is «E:joseph.dsouza@mail.example.org».
kal «N:suresh» ko 500 bhejne the, uska upi «U:suresh.k@paytm» hai, ek message likh do
name,pan,mobile\n«N:Kavita Deshpande»,«C:AXZPD9012F»,«H:9822098220»\n«N:Imran Qureshi»,«C:BQTPQ3348L»,«H:7738812094»
The landlord «N:R. K. Murthy» wants rent on «U:rkmurthy@oksbi» before the 5th. Draft a note saying I will pay on the 7th.
मेरा नाम «N:सुनीता वर्मा» है और मेरा आधार नंबर «As» है। कृपया पेंशन के लिए पत्र लिखें।
2026-03-14 11:02:09 ERROR payment failed user=«E:dev.tester@staging.example.com» vpa=«U:merchant.test@ibl» code=U30
I lost my wallet with my PAN card «C:DPLPS5521H» inside. How do I apply for a reprint?
«N:Gurpreet» bhai ka number «H:+91-99150-33871» save karke rakhna, aur unko birthday wish draft karo.
Reference check for «N:Sneha Kulkarni»: previous manager reachable at «E:manager.ref@corp.example.in» or «H:+919764433210».
Chat transcript\nAgent: May I have your name?\nUser: «N:Arvind Menon»\nAgent: And the Aadhaar for verification?\nUser: «A»
Kindly block the card. I am «N:S. Balasubramanian», registered mail «E:sbala1961@example.com».
My father's Aadhaar is «As» and mine is «As». The bank mixed them up, help me write the grievance.
Send ₹1,250 to «U:meena.stores@okhdfcbank» for the groceries and note it in my expense sheet.
def test_kyc():\n    payload = {"pan": "«C:AAAPZ1234C»", "email": "«E:qa+kyc@example.com»"}\n    assert submit(payload).ok
I'm writing on behalf of my mother «N:Fatima Begum», whose pension stopped in October. Her Aadhaar: «Ah».
Please add «N:Tenzin Dolkar» (mobile «H:8794012233») to the Gangtok delivery route.
can u check why «N:deepak yadav» is getting OTP on «H:7007123456» but not on mail «E:deepak.yadav@example.in»
GST registration ke liye proprietor «N:Jignesh Patel», PAN «C:AHNPP6610B», phone «H:98250 61234» - application letter banao.
UPI collect request from «U:quickloan.offers@axl» looks fishy. Should I report it?
Dear Sir, my name is «N:Debasish Mohanty» and I want to close my savings account. You can reach me at «H:9437012345» after 6 pm.
The insurer asked for Aadhaar again. It is «A», same as last time; nominee is «N:Ritu Agarwal».
Aadhaar card pe number «T» likha hai but portal bol raha invalid. Kya karu?
Invoice contact: «N:Vikram Singh Rathore», «E:vikram.rathore@billing.example.com», «H:+91 94140 55667».
logger.info("otp sent", extra={"msisdn": "«H:919886543210»", "name": "«N:Farhan Ali»"})
Could you rephrase: 'Myself «N:Nandini», I am not received the certificate, kindly mail to «E:nandini.r@example.org».'
TDS mismatch in Form 26AS for PAN «C:aelpg8834d»; draft an email to my CA «N:CA Manoj Goyal».
Bhai rent split: mera share «U:aman.verma@upi» pe daal dena, «N:Aman» here.
Our vendor is an HUF, PAN «C:AACHS4432R», and the karta is «N:Shyam Sundar Somani».
Company PAN «C:AABCT3518Q» needs to be updated in the vendor master; contact «E:accounts@vendor.example.co.in».
Medical claim for «N:Baby Anika», guardian «N:Pooja Nair», guardian Aadhaar «Ah», guardian mobile «H:9495011223».
I am «N:Kiran», Aadhaar number «A», and I have shifted from Pune to Indore. Which documents do I update first?
Rider did not show up. Booking was under sorry for the typo earlier, my mobile is «H:9611122334».
HR note: «N:Yusuf Pathan Ansari» resigned; full and final settlement to be mailed to «E:yusuf.ansari@personal.example.com».
SELECT * FROM customers WHERE pan = '«C:BNZPM2501F»' OR email = '«E:m.pillai@example.com»';
Please tell «N:Aishwarya Pillai» that the parcel reached; her number is «H:0 9447 123 890».
Scholarship form stuck: student «N:lalrinpuii», Aadhaar «As», father's phone «H:8014455667».
My UPI ID changed from «U:neha.g@okicici» to «U:nehagupta@ptyes», update autopay instructions.
Transfer fail ho gaya, UTR mat poochho, bas «U:9910234567@paytm» pe retry karna hai.
Draft a legal notice from «N:Adv. Ramesh Iyer» to the builder regarding possession delay; client is «N:Shalini Bose».
Bank SMS says A/c linked to Aadhaar «T». That is wrong by one number, I think. How to correct?
«N:Zoya Khan» asked me to share her details for the visa agent: PAN «C:CKRPK1190J», phone «H:+91 70455 90812», email «E:zoya.khan@example.org».
Ravi ko bolo «U:ravi-electricals@okbizaxis» galat hai, sahi wala bheje.
Customer says: "I, «N:Parminder Singh Gill», never authorised the debit on 2 Nov." Draft our acknowledgement.
Resume header:\n«N:Siddharth Rao»\n«E:siddharth.rao.dev@example.com» | «H:+91-80888-12345» | Bengaluru
For e-filing, PAN «C:EGTPS4402N» and Aadhaar «A» need to be linked before March.
Aunty ka paytm «U:sunita.aunty@paytm» hai? Confirm karke 2000 bhejna.
Please escalate. Complainant: «N:Mary Thomas». Alternate contacts: «H:9846098460», the old landline is dead, ignore it.
Visitor log entry: «N:Abdul Rahman», ID shown Aadhaar «Ah», whom to meet: «N:Ms. Iyengar».
How do I word an email to «E:nodal.officer@bank.example.in» about an ATM that debited but gave no cash? Sign it as «N:Girish Hegde».
payout.json -> [{"vpa":"«U:driver.0042@ybl»","amt":820},{"vpa":"«U:8123456709@ibl»","amt":640}]
I am «N:आरव गुप्ता», फोन «H:9560012345», मुझे बिजली बिल की शिकायत लिखनी है।
The offer letter for «N:Ishita Sen» should go to «E:ishita.sen@example.com»; CC the recruiter «E:talent@careers.example.com».
help me fill the form, my pan is «C:fjrps7719k» and dob is 04/07/1998
SIM swap fraud: my number «H:9163012345» stopped working at night, then money left via «U:unknown.payee@kotak».
Tenant police verification - «N:Bikram Thapa», Aadhaar «As», native place Darjeeling, mobile «H:96478 12345».
Meeting notes: «N:Anjali» to follow up with «N:Karthik» about the audit; nobody else assigned.
Forward the Form 16 to «E:r.venkatesh@example.co.in», PAN on it should read «C:ABWPV6623E».
Mujhe loan chahiye, naam «N:Ramesh Kumar Meena», aadhaar «A», pan «C:CHMPM8812R», monthly income 32000.
My gym keeps messaging «H:+91 90000 45612» even after cancellation. Write a firm opt-out.
WhatsApp export:\n[12/11, 9:14] «N:Divya»: send on «U:divya.s98@okaxis»\n[12/11, 9:15] Me: done
I entered Aadhaar «Ts» on the ration card site and it rejected it. Is the site down?
Kisan scheme installment missing for «N:गुरदीप सिंह», Aadhaar «A», गाँव मोगा के पास।
Please anonymise this before I post it: "«N:Neeraj Chopade» (PAN «C:AKQPC3341T») owes me since June."
Set up a standing instruction to «U:lic.premium.demo@sbi» and confirm to «E:policyholder77@example.com».
Locker nominee change: replace «N:Late Shri Hari Prasad» with «N:Kamla Devi», her mobile «H:9335012678».
curl -X POST https://api.example.com/v1/kyc -d 'pan=«C:BDSPA5567G»&mobile=«H:9702213344»'
Good morning, «N:Padma Lakshmi Reddy» this side. Aadhaar update appointment chahiye; my number is «H:+91 91001 23456».
Refund the security deposit to «N:john mathew», upi «U:johnmathew@fbl», he vacated on Sunday.
The email bounced: «E:s.mukherjee@old.example.org». Try «E:subhro.m@example.org» instead for Mr. «N:Subhrajit Mukherjee».
Demat account opening for minor, guardian PAN «C:AOPPD4478M», minor's Aadhaar «Ah».
Hello, I want to know status of complaint. Name «N:Thangjam Bidyalaxmi», contact «H:6009123456».
ek application likho principal ko, meri beti «N:Simran» bimaar hai; contact «H:98765-01234», «N:Balwinder» (papa)
Please reconcile: paid to «U:bescom.bill@okaxis» from «U:hegde.family@okhdfcbank».
Passport renewal help for «N:Cyrus Batliwala»; emails go to «E:cyrus.b@example.com».
KYC rejected twice. PAN «C:AZXPB1209C», name on PAN «N:CYRUS B BATLIWALA», name on Aadhaar differs.
Gig worker payout: «N:Santosh Gaikwad», «H:8888012345», UPI «U:santosh.g@airtel», Aadhaar «A».
Is it safe that the hotel photocopied my Aadhaar «As»? They also took my number «H:9008007006».
Onboard partner firm, PAN «C:AAGFM7765P», partner «N:Manpreet», partner email «E:manpreet@firm.example.in».
My cook «N:Shanti Bai» doesn't have a bank account, only «U:7489012345@upi». Can I pay salary there and keep proof?
I accidentally posted my Aadhaar «A» on a public forum. What now?
Ticket reopened by «E:angry.customer@example.com»: "«N:I. Venkata Subbaiah» is my name, stop calling me Venkat."
Flat mate «N:Nikhil Bhardwaj» ko split ka hisaab bhejo: «E:nikhil.b@example.org», GPay «U:nikhil.bhardwaj@okicici».
The PF portal shows my UAN is fine but Aadhaar «Th» throws demographic mismatch.
Courier to «N:Mrs. Rekha Joshi», Kothrud, Pune 411038, phone mobile «H:94220 11223».
Write an appeal to the Income Tax officer: assessee «N:Ganesh Prasad Jha», PAN «C:ALCPJ5093H», notice dated 02-09-2026.
pls reply to «E:support-escalations@help.example.co.in» that my order came broken, name «N:ayesha siddiqui»
Ambulance booking details: patient «N:Harbhajan», attendant «N:Jaspreet», attendant no. «H:9417012389».
Society WhatsApp group list: «N:A. Fernandes» «H:9820011122»; «N:P. Shetty» «H:9820033344»; «N:M. Kamat» «H:9820055566».
Mandate failed for «U:kavya_reddy@waaxis». Her Aadhaar is «A» if the bank asks.
Convert to formal English: 'main «N:Tariq» bol raha hu, mera PAN «C:BHUPT2210D» galat print hua hai'.
Admission portal dump: applicant=«N:Meghna Das»; aadhaar=«A»; guardian_email=«E:das.family@example.in»
New maid verification: «N:Phoolmati», no surname, Aadhaar «Ah».
Cashback abhi tak nahi aaya on «U:shopper2026@apl», order was last week.
Please draft minutes; attendees were «N:Dr. Sreelakshmi Varma», «N:Er. Naveen Choudhary» and «N:Prof. Iqbal Hussain».
Forgot which mail I used — either «E:vk.2001@example.com» or «E:v.kashyap@students.example.org».
Donation receipt in the name of «N:Sardar Amarjeet Singh Bedi», PAN «C:ADIPB6654K», for 80G.
Earlier I wrote «Ah»; yes, «=h» is correct, please use it for the gas subsidy form.
Loan recovery agents are calling my brother on «H:+91 89760 54321». Draft a complaint to the ombudsman.
Trust registration: PAN «C:AAATS9087F», managing trustee «N:Sister Philomena Kujur».
GPay pe «N:Bunty» ka ID «U:bunty007@okaxis» hai, usko 150 bhejne ka reminder lagao.
Rahul from accounts said: 'PAN of «N:Ms. Tanvi Mehta» is «C:CVBPM3321L», book her flight.' Also call «H:9321012345».
The new SIM KYC used Aadhaar «A» and alternate number «H:7894561230»; customer «N:Sagar Behera».
Refund to source failed, send manually to «U:priyanka.sen@hsbc» and mail proof to «E:priyanka.sen@example.co.in».
Aadhaar mein naam «N:Md. Sajid Alam» hai, school record mein «N:Sajid». Affidavit format do.
Electricity connection transfer from «N:Late K. Ramaswamy» to «N:R. Vasanthi», her Aadhaar «As», phone «H:9444012345».
Interview slot confirmation for «N:ananya iyer» at «E:ananya.iyer@example.com», backup number «H:9176612345».
My flatmate «N:Ritika» never pays on time. Her number is «H:9958012346», draft a firm but friendly text.
Driver «N:Murugan» ka payment «U:murugan.cabs@okicici» pe bhej diya, receipt message bana do.
Please update the emergency contact to «N:Geeta Devi», «H:+91 62012 34567», relation mother. Her Aadhaar is «As».
I, «N:Harsh Vardhan Singh», request a duplicate marksheet. PAN for fee receipt: «C:GHTPS2218C».
Candidate «N:Ashwini Kumbhar» shared «E:ashwini.k@example.com» and «H:097300 45678». Write the interview invite.
zomato refund nahi mila, registered number «H:+919560098765», upi «U:foodie.raj@ybl»
The tuition teacher «N:Mrs. Nasreen» accepts only «U:nasreen.tutor@oksbi»; how do I set a monthly reminder?
Auditor query: why does PAN «C:AAAFK2204J» appear against two vendor codes?
new joiner «N:tanmay ghosh» needs a laptop, mail him at «E:tanmay.ghosh@corp.example.com»; id proof aadhaar «A»
FIR draft: the caller claimed to be «N:Inspector Rajveer Chauhan» and asked me to pay «U:verify.fee@paytm».
Hi, this is «N:Lipika». The clinic sent my report to «E:lipika.r@example.org» but the attachment is blank.
CSV row: 17,«N:Jatin Malhotra»,«E:jatin.m@example.in»,«H:8527012345»,«C:BXMPM6673D»
For the rental agreement, licensor «N:Vasudha Kamath» (PAN «C:AFZPK8890E») and licensee «N:Omar Farooq» (PAN «C:DMKPF1127R»).
Can you transliterate the name «N:Chinnaswamy Gounder» into Tamil and Hindi?
नमस्ते, मैं «N:मीना कुमारी» बोल रही हूँ। मेरे खाते से «U:fraud.acct@ibl» पर पैसे चले गए।
Water board complaint from «N:Joginder», house 14, call «H:9812012340» before visiting. Connection is linked to «Ah» (Aadhaar).
PAN correction request: printed «C:ALWPG4410K», but my employer has «C:ALWPG4401K» on file.
«N:Rupa» didi, salary this month goes to your «U:rupa.das@axl», not cash.
School bus alerts should go to both parents: «H:9886012345» and «H:9886054321». Child's Aadhaar «As» is already on file.
Cheque bounce notice to «N:Mahendra Bhai Shah», email «E:mahendra.shah@traders.example.co.in».
My Demat statement shows PAN «C:bqzpr5566m» but the name reads «N:r. krishnamurthy» in small letters.
Aadhaar enrolment centre wrote my number as «As» on the slip. Can I download the e-copy with it?
Franchise enquiry from «N:Gagandeep Sandhu», «E:gagan.sandhu@example.com», «H:91-98140-67890».
Move my SIP debit to «U:anil.invest-01@okhdfcbank» from next month.
The blood donor list has «N:Stephen Lyngdoh» (O-ve) reachable on «H:7005012345».
Hostel fee paid by guardian «N:Ravindra Pratap»; receipt to «E:ravindra.p@mail.example.com». Guardian Aadhaar: «Ah».
Sir please check, aadhar «Ah» se ration nahi mil raha, naam «N:Sukhiya Devi».
Warranty claim: buyer «N:Nitin Aggarwal», contact «E:nitin.ag@example.org», invoice attached. KYC ref is Aadhaar «A».
Is «E:no-reply@alerts.example.com» a genuine sender for bank OTPs?
Our new CFO is «N:Vaidehi Sharan»; prepare a welcome note.
Payment link shows payee «U:7020012345@okbizaxis» instead of the shop name. Should I pay?
Caretaker attendance: «N:Lakhan», «N:Dukhiram» present; «N:Basanti» on leave.
I need a NOC from my previous landlord «N:Col. (Retd.) Bakshi», he is on «H:9797012345».
EPFO nomination: nominee «N:Aarohi Jain», Aadhaar «A», share 100%.
Corporate card request for «N:Zubin Mistry», PAN «C:AMTPM9021Q», mobile «H:90210 45678».
Please forward the complaint to «E:ward.officer@municipal.example.in» with my number «H:9123012345».
Tata sky type issue, account holder «N:Vinod», recharge done via «U:vinod.k.1987@upi».
Form-60 not needed since I have PAN «C:CPQPD3345H»; also attach Aadhaar «Th» if it matches the card.
beta «N:aryan» ki fees bharni hai, school ka upi «U:stmarys.fees@sbi» sahi hai kya?
Claim intimation by «N:Deepika Raut», policy holder, phone «H:+91-93700-12345», email «E:deepika.raut@example.com».
Dono Aadhaar bhej raha hu: papa «A», mummy «As».
"""

NEGATIVE = r"""
Where is my order OD-55821-AXQ? It was supposed to arrive on 18/12/2026.
Payment gateway returned transaction number «X» with status PENDING. What does pending mean here?
Order number «X» is showing delivered but nothing is at the door.
Please trace txn «X» from the settlement file and tell me the usual reversal timeline.
The warehouse batch ID «X» failed quality check; write an incident summary.
Our reconciliation has 12-digit reference «X» twice. How should I dedupe it in pandas?
UTR «X» for ₹4,500 is not reflecting in the beneficiary statement.
Electricity consumer number «X» - explain the fixed charges on the bill.
The log shows request_id=«X» latency_ms=2381 status=504.
Order «Y» is stuck in packing since Tuesday.
My purchase order number is «Y»; draft a follow-up to the supplier.
Transaction «Y» was charged twice, please write a dispute note without any personal details.
Shipment consignment «Y» shows RTO initiated. What is RTO?
Meter reading report id «Y» generated for block C.
ticket="«Y»" priority=P2 queue=billing
Explain why the job with order ref «Y» was retried three times.
The e-way style document number «Y» expires tomorrow, how to extend the delivery window?
Convert the epoch 1798156800 to IST.
createdAt: 1798156800123, updatedAt: 1798156923456 - what is the gap in seconds?
Cron ran at 1767225600 and again at 1767312000; is that exactly 24 hours?
IFSC HDFC0000123 is rejected by the form. Is the fifth character always zero?
Deliver only to PIN 560034 or 560095 this week.
Total outstanding is ₹12,45,678.50 after a 9.5% discount; verify the math.
Upgrade fastapi from 0.115.6 to 0.116.1 and list breaking changes.
The server at 10.24.0.118 cannot reach 172.16.254.1 on port 6379.
Correlation id 3f9a1c2e-7b4d-4e8a-9c11-5d2f8a6b0e47 appears in three services.
Tracking number EE123456789IN has not moved since Friday.
Booking reference PNR 4521876390 is waitlisted, chances of confirmation?
Order ID 7012345678 was cancelled by the seller, write a review.
Your ride invoice INV/2026-27/000845 is attached; summarise the tax lines.
Customer order 9000012345 contains two mixers and one kettle.
Follow @isro_updates style: write a tweet thread about our launch and tag @acmecloud.
npm install @types/node @nestjs/core fails with ERESOLVE. Help.
@app.get("/health")\ndef health():\n    return {"ok": True}
@pytest.fixture(scope="session")\ndef redis_client():\n    ...
Compare Flipkart, Meesho and Reliance Digital return policies for appliances.
Is Jaipur to Udaipur better by Vande Bharat or by road?
Review the pricing page copy for the Godavari Analytics Suite v2.3.
The model number is WM-7200-INV and the serial is SN4481-KQ-0092.
HSN 8517 attracts what GST rate currently?
Meeting moved to 2026-12-28T15:30:00+05:30; update the invite text.
Coupon FEST500 expired on 31 October; can support honour it?
kal ka order abhi tak nahi aaya, order id FK-2026-991827, kya status hai?
मेरा बिल ₹2,340 आया है जबकि पिछले महीने ₹980 था, कारण बताइए।
Docker image sha256:9b1c4e7f2a88d0c5 is 1.8 GB; how do I shrink it?
Regex for a PAN-like code: [A-Z]{5}[0-9]{4}[A-Z] - explain it, no real values needed.
Aadhaar numbers have how many digits, and what is the Verhoeff algorithm?
Is it legal under the DPDP Act to log UPI IDs in plain text?
Template needed: 'Dear <name>, your OTP is <otp>. Do not share it.'
The HDFC Bank branch on MG Road closes at what time on the second Saturday?
Stack trace: File "/srv/app/main.py", line 4412, in handler: KeyError: 'amount'
SKU 100045-BLK-XL stock is 0 across all 14 warehouses.
The GPS point 12.971599, 77.594566 is off by about 200 metres.
git revert 4f2a9c1d8e then tag v10.4.0-rc.2 please.
Card statement shows a charge of Rs 1,499 labelled AMZN MKTP IN, what is it?
Helpline 1800-000-0000 keeps disconnecting; is there a chat option?
Policy number POL/77/2026/004512 lapsed, what is the revival window?
Our SLA is 99.95% uptime, how many minutes of downtime per 30 days?
IMAP error 535 while connecting to smtp.example.com on 587.
Vehicle service job card JC-000231 estimate is 8,750 including labour.
import x from "@vercel/analytics"; // why is the bundle 40 KB bigger?
Set max_tokens=4096 and temperature=0.2 for the summariser.
"""


def build_row(template: str):
    ents, last, tags = [], None, []

    def sub(m):
        nonlocal last
        t = m.group(1)
        if t[:2] in ("N:", "H:", "E:", "U:", "C:"):
            kind, value = TYPES[t[0]], t[2:]
        elif t == "X":
            tags.append("neg_12digit_invalid")
            while True:
                n = typo12()
                if not n.startswith("91"):
                    return n
        elif t == "Y":
            tags.append("neg_12digit_checksum_valid")
            return valid12()
        else:
            code, style = t[0], t[1:]
            if code == "A":
                last = valid12()
            elif code == "T":
                last = typo12()
                tags.append("aadhaar_typo")
            elif code != "=":
                raise ValueError(t)
            kind, value = "AADHAAR", fmt(last, style)
        ents.append({"type": kind, "value": value})
        return value

    text = TOKEN.sub(sub, template.replace("\\n", "\n"))
    return text, ents, tags


def main():
    rows = [(line, False) for line in POSITIVE.strip().split("\n")]
    rows += [(line, True) for line in NEGATIVE.strip().split("\n")]
    rng.shuffle(rows)
    out = []
    for i, (template, negative) in enumerate(rows, 1):
        text, ents, tags = build_row(template)
        if negative:
            tags.append("negative")
        if any(e["type"] == "PERSON" and e["value"].islower() for e in ents):
            tags.append("lowercase_name")
        if re.search("[\u0900-\u097f]", text):
            tags.append("devanagari")
        assert negative == (not ents), template
        out.append({"id": f"h{i:03d}", "text": text, "entities": ents, "tags": sorted(set(tags))})

    assert len(out) == 220, len(out)
    assert len({r["id"] for r in out}) == len(out)
    assert len({r["text"] for r in out}) == len(out)
    for r in out:
        assert "«" not in r["text"] and "»" not in r["text"]
        assert not ("negative" in r["tags"] and r["entities"])
        for e in r["entities"]:
            assert e["value"] and e["value"] in r["text"]
            if e["type"] == "AADHAAR":
                n = re.sub(r"[ -]", "", e["value"])
                assert len(n) == 12 and n[0] in "23456789"
                assert verhoeff_ok(n) != ("aadhaar_typo" in r["tags"])
        # repeated values must be listed once per occurrence
        for v in {e["value"] for e in r["entities"]}:
            rest = r[
                "text"
            ]  # ignore hits inside a longer labelled value, e.g. a name inside a UPI ID
            for longer in {e["value"] for e in r["entities"]}:
                if longer != v and v in longer:
                    rest = rest.replace(longer, " ")
            assert sum(e["value"] == v for e in r["entities"]) == rest.count(v), (
                r["id"],
                "occurrences",
            )

    path = Path(__file__).with_name("heldout.jsonl")
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        for r in out:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

    from collections import Counter

    print("rows", len(out))
    print("types", dict(Counter(e["type"] for r in out for e in r["entities"])))
    print("tags", dict(Counter(t for r in out for t in r["tags"])))


if __name__ == "__main__":
    main()
