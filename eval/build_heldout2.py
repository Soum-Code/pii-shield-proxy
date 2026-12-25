"""Build eval/heldout2.jsonl, a blind held-out set for Indian PII detection (standard library only).

Markup inside rows: ⟨name⟩ is a PERSON, ⟨TYPE:value⟩ is another entity, ⟨AADHAAR:4⟩ / ⟨AADHAAR:-⟩
/ ⟨AADHAAR:0⟩ is a generated Aadhaar (space grouped / hyphen grouped / plain). All data is synthetic.
Flags: "h" = hinglish, "s" = structured text. Other tags are derived from the labels and text.
"""

import json
import os
import random
import re
from collections import Counter

SEED = 20261226
TOTAL = 220

D = (
    (0, 1, 2, 3, 4, 5, 6, 7, 8, 9),
    (1, 2, 3, 4, 0, 6, 7, 8, 9, 5),
    (2, 3, 4, 0, 1, 7, 8, 9, 5, 6),
    (3, 4, 0, 1, 2, 8, 9, 5, 6, 7),
    (4, 0, 1, 2, 3, 9, 5, 6, 7, 8),
    (5, 9, 8, 7, 6, 0, 4, 3, 2, 1),
    (6, 5, 9, 8, 7, 1, 0, 4, 3, 2),
    (7, 6, 5, 9, 8, 2, 1, 0, 4, 3),
    (8, 7, 6, 5, 9, 3, 2, 1, 0, 4),
    (9, 8, 7, 6, 5, 4, 3, 2, 1, 0),
)
P = (
    (0, 1, 2, 3, 4, 5, 6, 7, 8, 9),
    (1, 5, 7, 6, 2, 8, 3, 0, 9, 4),
    (5, 8, 0, 3, 7, 9, 6, 1, 4, 2),
    (8, 9, 1, 6, 0, 4, 3, 5, 2, 7),
    (9, 4, 5, 3, 1, 2, 6, 8, 7, 0),
    (4, 2, 8, 6, 5, 7, 3, 9, 0, 1),
    (2, 7, 9, 3, 8, 0, 6, 4, 1, 5),
    (7, 0, 4, 6, 9, 1, 3, 2, 5, 8),
)
INV = (0, 4, 3, 2, 1, 5, 6, 7, 8, 9)


def verhoeff_digit(body):
    c = 0
    for i, ch in enumerate(reversed(body)):
        c = D[c][P[(i + 1) % 8][int(ch)]]
    return str(INV[c])


def verhoeff_ok(number):
    c = 0
    for i, ch in enumerate(reversed(number)):
        c = D[c][P[i % 8][int(ch)]]
    return c == 0


def aadhaar(rng, style):
    body = str(rng.randint(2, 9)) + "".join(str(rng.randint(0, 9)) for _ in range(10))
    number = body + verhoeff_digit(body)
    if style == "0":
        return number
    sep = " " if style == "4" else "-"
    return sep.join((number[:4], number[4:8], number[8:]))


ROWS = []


def r(text, flags=""):
    ROWS.append((text, flags))


# Support tickets and bank complaints
r(
    "Ticket #48213: customer ⟨Ananya Bhattacharjee⟩ says the refund for order 7731 never "
    "reached her account. Alternate mail ⟨EMAIL:ananya.b@example.com⟩."
)
r(
    "Hello team, I am ⟨Gurpreet Singh Bajwa⟩ and my debit card was swallowed by the ATM near "
    "the bus stand yesterday."
)
r(
    "The caller, one ⟨Thangkhanlal Haokip⟩, wants his broadband shifted to the new flat before "
    "Monday. Reach him at ⟨PHONE:8414 073 926⟩."
)
r(
    "Escalation: ⟨Farida Contractor⟩ has written thrice about the duplicate EMI debit, please "
    "respond today. Her handle is ⟨UPI:farida.c@okicici⟩."
)
r("Complaint registered by ⟨Velmurugan⟩ regarding non-delivery of gas cylinder since two weeks.")
r(
    "Dear Branch Manager, ₹12,500 was debited twice from my savings account on 3 March. "
    "Regards, ⟨Sushmita Pradhan⟩"
)
r(
    "i have been waiting 9 days for my replacement sim. name is ⟨rakesh yadav⟩, number "
    "⟨PHONE:9823014567⟩."
)
r(
    "Kindly block my credit card immediately. Cardholder: ⟨NEHA R. KULKARNI⟩, registered "
    "mobile ⟨PHONE:+91 98190 44321⟩."
)
r("Agent note: spoke to Mrs ⟨Lalrinpuii⟩, she confirmed the pickup slot for the damaged mixer.")
r(
    "The complainant Shri ⟨Om Prakash Dwivedi⟩, aged 67, states that his pension has not been "
    "credited. His Aadhaar is ⟨AADHAAR:4⟩."
)
r(
    "Please reverse the charge on ⟨Abdul Rahman Siddiqui⟩'s account; the SMS alert fee was "
    "waived last year."
)
r(
    "UPI payment of 850 failed but money got cut. Send it back to ⟨UPI:manoj.tiwari84@okaxis⟩ "
    "please."
)
r("My courier was handed to some stranger. I, ⟨Debolina Sen⟩, never signed for it.")
r("Raised on behalf of my father ⟨Balwant Rai Sethi⟩ whose locker key is not working.")
r(
    "Warranty claim for washing machine. Buyer name ⟨Pallavi Deshmukh⟩, invoice mailed to "
    "⟨EMAIL:pallavi.d@example.co.in⟩."
)
r("sir mera naam ⟨imran qureshi⟩ hai aur mera recharge abhi tak activate nahi hua", "h")
r(
    "Nominee update request. Account holder ⟨Savitri Devi Munda⟩, proposed nominee ⟨Somra "
    "Munda Hembrom⟩."
)

# KYC
r("KYC update: Name ⟨Priyanka Chettiar⟩, PAN ⟨PAN:BQWPC4821K⟩, address proof attached.")
r("For verification my Aadhaar is ⟨AADHAAR:4⟩ and the name printed on it is ⟨Mohammed Faizal K⟩.")
r("Applicant: ⟨SANDEEP KUMAR MAHTO⟩ | PAN: ⟨PAN:CMKPM7719R⟩ | status: pending video KYC", "s")
r("I, ⟨Roshni Irani⟩, hereby submit my PAN ⟨PAN:AHZPI3308M⟩ for updating bank records.")
r("The photo on the form does not match. Please re-verify ⟨Yumnam Bidyalaxmi Devi⟩ in person.")
r("Aadhaar ⟨AADHAAR:0⟩ belongs to my mother ⟨Kamlesh Rani⟩; link it to her ration card.")
r("Joint account to be opened by ⟨Aftab Shaikh⟩ and ⟨Zoya Shaikh⟩ with either-or-survivor mode.")
r("My PAN is ⟨PAN:FTRPS9024D⟩, please generate Form 16A for this financial year.")
r("Passport size photo of ⟨Nongrum Kyrmen⟩ is blurred, ask for a fresh upload.")
r("Re-KYC due: ⟨AADHAAR:-⟩, contact ⟨PHONE:070123 45986⟩, no email on file.")

# HR
r("Offer letter to be released to ⟨Arjun Mehrotra⟩ with a joining date of 14 July.")
r(
    "Exit interview notes: ⟨Christopher D'Souza⟩ cited long commute as the main reason. Final "
    "settlement goes to ⟨UPI:chris.dsouza@ybl⟩."
)
r("Please add ⟨bhavesh⟩, ⟨komal⟩ and ⟨irfan⟩ to the night shift roster from next week.")
r(
    "Appraisal summary for ⟨M. Anbarasi⟩: exceeds expectations on delivery, average on "
    "documentation."
)
r(
    "Payroll query from ⟨Sukhmani Kaur Grewal⟩: HRA seems short by two thousand this month. "
    "PAN on file: ⟨PAN:BNZPG6642H⟩."
)
r("Warning letter draft: Mr ⟨Dilip Sahu⟩ has been absent without intimation for six days.")
r("Interview panel on Friday: ⟨Suresh Iyengar⟩, ⟨Meenal Joshi⟩ and ⟨Peter Lyngdoh⟩.")
r("Candidate email ⟨EMAIL:kavya.reddy@example.com⟩, expected CTC 14 LPA, notice 60 days.")
r(
    "Transfer order: ⟨Rajendra Prasad Uniyal⟩ moves from Dehradun depot to Haldwani. New "
    "official ID: ⟨EMAIL:rp.uniyal@example.org⟩."
)
r(
    "Salary advance approved for ⟨Munni Kumari⟩, recovery over five instalments. Credit to "
    "⟨UPI:munni.k@paytm⟩."
)
r("Attendance mismatch for emp 2291 (⟨Jignesh Vaghela⟩): biometric shows out at 2 pm.")
r("POSH committee members this year are Dr ⟨Latha Menon⟩, ⟨Nusrat Ali⟩ and an external advocate.")

# Hospital
r("Discharge summary: patient ⟨Gopalakrishnan Nambiar⟩, 72 M, admitted with chest pain.")
r("Dr ⟨Shabnam Mirza⟩ has advised an HbA1c test before the next visit.")
r(
    "Appointment for baby of ⟨Rupali Gaikwad⟩ is due for the 14 week vaccine. Mother's "
    "Aadhaar: ⟨AADHAAR:-⟩."
)
r(
    "Insurance pre-auth rejected for ⟨Harish Chandra Pant⟩; resubmit with the angiography "
    "report. Policy holder PAN ⟨PAN:AFQPP2981C⟩."
)
r(
    "Lab report of ⟨IQBAL AHMED ANSARI⟩ is ready for collection at counter three. SMS sent to "
    "⟨PHONE:098391 22764⟩."
)
r("my grandmother ⟨kuttiyamma⟩ keeps forgetting her evening tablets, suggest a reminder routine")
r("Referred by Dr ⟨A. K. Mahapatra⟩ to the nephrology unit for further evaluation.")
r("Post-op follow up for ⟨Simran⟩ went fine, stitches removed, no fever.")
r("Emergency contact for the patient: ⟨Joseph Kurian⟩ (brother), ⟨PHONE:+91-9447012836⟩.")
r("Blood donor needed, O negative, for ⟨Ngangom Surjit⟩ at the district hospital.")
r("Please correct the spelling on the birth certificate to ⟨Aaradhya Thakur⟩.")
r("Physio session notes: ⟨Devassy⟩ can now climb four steps without support.")

# School and college
r("Respected Principal, my son ⟨Aarav Malhotra⟩ of class 6B will miss school for three days.")
r(
    "Fee defaulters list to be rechecked; ⟨Ayesha Fathima⟩ paid on the 4th by cheque. Receipt "
    "went to ⟨EMAIL:fathima.family@example.in⟩."
)
r("Sports day results: first ⟨Lalthanmawia⟩, second ⟨Rohit Negi⟩, third ⟨Sana Parveen⟩.")
r("Transfer certificate request for ⟨Elizabeth Varghese⟩, roll number 27, batch 2023.")
r(
    "Scholarship form of ⟨Sunita Oraon⟩ is missing the caste certificate. Her Aadhaar "
    "⟨AADHAAR:0⟩ is already linked."
)
r("Can you write a recommendation letter for my student ⟨Nikhil Suvarna⟩ applying abroad?")
r("Hostel room swap requested by ⟨Pranjal Baruah⟩ with ⟨Manash Jyoti Kalita⟩.")
r("Guide allotted for the thesis: Prof. ⟨R. Subbulakshmi⟩, Department of Botany.")
r("Mark correction for ⟨TARUN BHATI⟩: physics practical is 28, not 18.")

# Legal
r(
    "This rent agreement is made between ⟨Mahendra Singh Rathore⟩ (lessor) and ⟨Anjali Pillai⟩ "
    "(lessee)."
)
r("Affidavit: I, ⟨Noorjahan Begum⟩, wife of late ⟨Salim Khan⟩, solemnly affirm as under.")
r(
    "Legal notice to be served on ⟨Prakash Lalwani⟩ for dishonour of cheque. Drawer PAN: "
    "⟨PAN:AAKPL5093N⟩."
)
r("Adv ⟨Meher Sidhwa⟩ will appear for the respondent at the next hearing.")
r(
    "Will drafting: the flat goes to ⟨Cyrus⟩, the jewellery to ⟨Perizaad⟩. Executor PAN "
    "⟨PAN:CPTPD8815E⟩."
)
r("FIR copy mentions accused ⟨Pappu⟩ alias ⟨Rajkumar Paswan⟩, resident of ward 9.")
r(
    "Power of attorney executed in favour of ⟨G. Padmavathi⟩ for the Guntur property. Her "
    "Aadhaar: ⟨AADHAAR:4⟩."
)
r(
    "Mediation failed as ⟨Stanley Pereira⟩ refused to vacate the shop. He wants the deposit "
    "sent to ⟨UPI:stanleyp@oksbi⟩."
)
r("Summarise the dispute: ⟨Chaudhary⟩ claims the boundary wall, ⟨Tyagi⟩ says it is common land.")

# Email drafts and signatures
r(
    "Hi ⟨Ramesh⟩,\nThe revised quotation is attached. Let me know by Thursday.\n\nThanks,\n"
    "⟨Aditi Ranganathan⟩"
)
r("Draft a polite reminder to Mr ⟨Wangchuk⟩ about the invoice.")
r("Warm regards,\n⟨Hormazd Batliwala⟩\nSenior Accounts Officer\n⟨EMAIL:h.batliwala@example.org⟩")
r("Subject: Leave on Friday\n\nDear Sir, I need one day off. - ⟨Ganesh Shinde⟩")
r("Forwarding ⟨Deepika⟩'s mail below, please action the travel booking.")
r("Cheers,\n⟨Josh Marak⟩ | Field Coordinator | ⟨PHONE:8731 902 456⟩")
r("Write an apology email from ⟨Vaishnavi⟩ to the client for the delayed shipment.")
r("Congratulations ⟨Reena⟩ and ⟨Vivek⟩ on the new house! Draft a short card message.")
r("Yours faithfully,\n⟨S. MOHANTY⟩\nSecretary, Residents' Welfare Association")
r("Send the minutes to ⟨EMAIL:secretary.rwa@example.in⟩ and copy ⟨Anil Kapse⟩.")

# Chat transcripts and meeting notes
r(
    "[10:02] ⟨nisha⟩: did the vendor call back?\n[10:03] ⟨Farhan⟩: not yet, will try after lunch",
    "s",
)
r(
    "Meeting notes 12/11: ⟨Raghav⟩ owns the dashboard, ⟨Mitali⟩ owns the data cleanup. Share "
    "files at ⟨EMAIL:raghav.team@example.com⟩."
)
r("Action item: ⟨sebastian⟩ to renew the domain before it lapses on the 30th.")
r("Minutes: the chair, Smt ⟨Urmila Sisodia⟩, opened the session and welcomed new members.")
r("Attendees: ⟨Balaji⟩, ⟨Shreya Dasgupta⟩, ⟨T. John Zeliang⟩, ⟨Rukhsana⟩. Apologies: none.")
r("chat export >> user: hi i am ⟨pooja salunkhe⟩ and i cant log in")
r("We agreed that ⟨Debashish⟩ presents the budget and I handle questions.")
r(
    "Voice note transcript: tell ⟨Guddu⟩ the tractor part has arrived at the shop. Balance "
    "payable to ⟨UPI:kisanagro@axl⟩."
)
r("who is covering for ⟨lobsang⟩ this weekend? the server room key is with him")

# Hinglish
r("bhai ⟨Sonu⟩ ko bol dena ki kal match 7 baje hai", "h")
r(
    "Mere dost ⟨Aman Sachdeva⟩ ki shaadi hai, ek achha sa toast likh do. Card par mera PAN "
    "nahi, sirf naam chahiye.",
    "h",
)
r("⟨Priya⟩ didi ne bola tha ki form aaj hi jama karna hai.", "h")
r(
    "landlord ⟨Gupta⟩ ji deposit wapas nahi kar rahe, kya karu? Maine ⟨UPI:gupta.house@okaxis⟩ "
    "pe 20000 bheje the.",
    "h",
)
r("Kal office mein ⟨Neeraj⟩ aur ⟨Tabassum⟩ ke beech phir behes ho gayi.", "h")
r("meri beti ⟨anvi⟩ ko maths se darr lagta hai, koi tarika batao", "h")
r("Paise ⟨UPI:sunil.kirana@ybl⟩ pe bhej diye hain, ⟨Sunil⟩ bhaiya check kar lo.", "h")
r("Humare yahan kaam karne wali ⟨Phoolwati⟩ ka Aadhaar ⟨AADHAAR:4⟩ update karwana hai.", "h")
r("⟨Yadav⟩ sir ne assignment ki date badha di kya?", "h")
r("Mujhe ⟨Kiran Bedekar⟩ naam se ticket book karna hai, Pune se Nagpur.", "h")
r("chachu ⟨mahavir⟩ ka phone band aa raha hai, doosra number ⟨PHONE:9001278453⟩ try karo", "h")
r("Agar ⟨Rizwan⟩ aa gaya toh hum chaar log ho jayenge.", "h")
r("Tumhari report ⟨Bansal⟩ madam ke table pe rakhi hai.", "h")
r("Society ke naye secretary ⟨Vinod Agnihotri⟩ bane hain, unko mail karna hai.", "h")
r("⟨KAMLA⟩ AUNTY KA PARCEL GATE PE PADA HAI, KOI LE LO", "h")
r("Doctor ⟨Sengupta⟩ ne dawai badal di hai, ab raat ko ek hi goli.", "h")
r("Hamare gaon ke sarpanch ⟨Ramdhari⟩ se NOC chahiye, application likh do.", "h")

# Other romanised Indian languages
r("Naan ⟨Karthikeyan⟩ pesuren, en order innum varala.")
r("Ente peru ⟨Anoop Sasidharan⟩, enikku oru pudiya account thurakkanam.")
r("Nanna hesaru ⟨Chaitra⟩, nanage bus pass renew maadbeku.")
r("Naa peru ⟨Srinivasulu⟩, pension inka raaledu andi. Aadhaar ⟨AADHAAR:4⟩ ichanu.")
r(
    "Amar naam ⟨Arpita Ghosh⟩, amar ticket ta cancel korte chai. Taka ⟨UPI:arpita.g@ibl⟩ te "
    "pathaben."
)
r("Maza mitra ⟨Omkar⟩ udya Mumbai la yenar aahe.")
r(
    "Maru naam ⟨Hetal Panchal⟩ che, mane light bill ni copy joiye chhe. "
    "⟨EMAIL:hetal.p@example.co.in⟩ par moklo."
)
r("Sada munda ⟨Jaskaran⟩ Canada ja reha hai, visa letter banao. Ohda PAN ⟨PAN:EKLPS4470A⟩ hai.")
r("⟨Selvi⟩ akka kitta saavi kuduthutten.")

# Devanagari
r("मेरा नाम ⟨सुरेश कुमार⟩ है और मेरा राशन कार्ड खो गया है।")
r("श्रीमती ⟨कविता जोशी⟩ का आवेदन स्वीकार कर लिया गया है। पैन: ⟨PAN:BHRPJ3364F⟩।")
r("कृपया ⟨राहुल⟩ को बता दें कि बैठक कल होगी।")
r("प्रार्थी ⟨मोहम्मद यूसुफ़⟩ पुत्र ⟨अब्दुल करीम⟩, निवासी ग्राम रामपुर।")
r("माझे नाव ⟨स्नेहल पाटील⟩ आहे, मला दाखला हवा आहे.")
r("⟨अंजू⟩ दीदी आज आँगनवाड़ी नहीं आएँगी।")
r("भवदीय,\n⟨हरप्रीत कौर⟩\nमोबाइल: ⟨PHONE:9876012345⟩")
r("डॉक्टर ⟨वर्मा⟩ ने ⟨गीता⟩ को आराम करने को कहा है।")
r("खाताधारक: ⟨दिनेश चंद्र⟩, आधार: ⟨AADHAAR:4⟩")

# CSV, JSON, logs
r('{"user_id": 901, "name": "⟨Ibrahim Lakdawala⟩", "plan": "gold", "active": true}', "s")
r('{"nominee":"⟨Sarojini Sahoo⟩","relation":"spouse","share":100}', "s")
r("id,name,city\n14,⟨Rajni Bala⟩,Jalandhar\n15,⟨Mathew Chacko⟩,Kottayam", "s")
r("emp_code,emp_name,pan\nE88,⟨VIKAS CHAUHAN⟩,⟨PAN:DLOPC5567J⟩", "s")
r("roll|student|marks\n03|⟨meghna das⟩|81\n04|⟨sajid mir⟩|77", "s")
r('2026-03-04 11:20:07 INFO login ok user="⟨Trupti Sawant⟩" ip=10.0.4.18', "s")
r("WARN otp retry limit reached for customer=⟨Naveen Poojary⟩ mobile=⟨PHONE:9739058812⟩", "s")
r('[{"patient":"⟨Bhola Nath⟩","ward":"B"},{"patient":"⟨Rita Tudu⟩","ward":"C"}]', "s")
r("Name: ⟨Zarina Hashmi⟩\nEmail: ⟨EMAIL:zarina.h@example.com⟩\nIssue: invoice not received", "s")
r('{"payer":"⟨kunal arora⟩","vpa":"⟨UPI:kunalarora@oksbi⟩","amount":2400}', "s")
r("order_id;recipient;pincode\n5521;⟨Lipika Mondal⟩;700091\n5522;⟨Ashraf⟩;673001", "s")
r('ERROR profile sync failed: first_name="⟨Gagandeep⟩" last_name="⟨Sandhu⟩" code=422', "s")
r(
    "contact card -> ⟨Theresa Fernandes⟩ ; ⟨PHONE:(+91) 99234 10087⟩ ; ⟨EMAIL:theresa@example.org⟩",
    "s",
)
r('{"driver":"⟨shankar⟩","vehicle":"KA05 MX 2210","rating":4.6}', "s")
r("SL,MEMBER,AADHAAR\n1,⟨HIRALAL MEENA⟩,⟨AADHAAR:0⟩", "s")
r("audit: record 77 edited by admin ⟨Natarajan⟩ at 09:14", "s")

# Mixed requests with other identifiers
r("Send ₹500 to ⟨UPI:9812345670@paytm⟩ for the cake, it's ⟨Juhi⟩'s birthday.")
r("Donation receipt needed: donor ⟨Ratanbai Mistry⟩, PAN ⟨PAN:AKEPM1180Q⟩.")
r("My registered email is ⟨EMAIL:sourav_m@example.in⟩ but OTPs go to an old phone.")
r("Please update my number to ⟨PHONE:+91 6300 558 214⟩ in the society records.")
r("The vendor's UPI ID is ⟨UPI:greenleaf.traders@icici⟩, pay only after delivery.")
r("Two PANs were issued to me by mistake: ⟨PAN:GHTPK2045L⟩ and ⟨PAN:GHTPK2046M⟩.")
r("Lost my wallet with Aadhaar ⟨AADHAAR:-⟩ inside, how do I lock it?")
r("Call me on ⟨PHONE:88267-41095⟩ after six, I am in class till then.")
r(
    "Mail the e-ticket to ⟨EMAIL:travel.desk@example.co.in⟩ and WhatsApp it to "
    "⟨PHONE:+919845098450⟩."
)
r("Tenant verification: ⟨Lokesh Jangid⟩, Aadhaar ⟨AADHAAR:4⟩, phone ⟨PHONE:7597 118 204⟩.")
r("Refund to ⟨UPI:aparna.rao@okhdfcbank⟩ or mail ⟨EMAIL:aparna.rao@example.com⟩ if it bounces.")
r("Split the trip cost: ⟨Varun⟩ 1200, ⟨Ankita⟩ 950, ⟨joel⟩ 1100, rest is mine.")
r("Gift list for the wedding: Bua gets a saree, Mausaji a watch.")
r("⟨Urvashi⟩'s passport renewal appointment clashes with ⟨Devansh⟩'s exam.")
r("⟨Moirangthem⟩ has not submitted the utilisation certificate yet.")
r("⟨Kharkongor⟩, please collect your parcel from the security desk.")
r("Seat allotment: A1 ⟨Rongmei Gaiphun⟩, A2 ⟨Ao Imnatemsu⟩, A3 ⟨Bendangla Jamir⟩.")
r("The plumber ⟨mangesh⟩ will come at noon; pay him only after the leak stops.")
r("Booking under the name ⟨Fernandes⟩ for a table of six at eight.")
r("⟨V. R. Krishnaswamy⟩ and ⟨Hansa Ben Solanki⟩ are the two trustees signing the cheque.")

# Negatives
r("Tata Motors shares closed two percent higher after the quarterly numbers.")
r("Order a kilo of Haldiram's bhujia and a box of kaju katli for the office.")
r("The Godavari is in spate, so the Rajahmundry ferry is suspended.")
r("Our Diwali sale starts Friday with flat thirty percent off on lamps.")
r("Visit the Meenakshi temple early to avoid the queue.")
r("I have applied to Jamia Millia and Banaras Hindu University.")
r("Take MG Road till the flyover, then turn left towards the railway colony.")
r("My Bajaj mixer makes a grinding noise on speed three.")
r("Aaj bahut garmi hai, AC chala do please.", "h")
r("Kal subah jaldi uthna hai, alarm laga dena.", "h")
r("The deepak of the aarti must stay lit till the prasad is distributed.")
r("Asha hai ki aap sab kushal mangal honge.", "h")
r("Prem aur shanti se rehna hi asli dharm hai.", "h")
r("Vikas ki raftaar is saal dheemi rahi, report mein likha hai.", "h")
r("The sunny weather will continue till Wednesday, says the forecast.")
r("A thin kiran of light came through the broken shutter.")
r("Set user_name = None and retry the getCustomerById call.")
r("TypeError: cannot read property 'firstName' of undefined at ProfileService.js:42", "s")
r("Rename the variable row_count to region_count in the loop.")
r("The meeting moved from Monday to the second week of April.")
r("Chaitra Navratri fasting menu: sabudana khichdi, kuttu puri and lassi.")
r("Mujhe Amul butter aur Britannia bread le aana.", "h")
r("Is Kingfisher Ultra available at the Goa duty free?")
r("The Shatabdi from Bhopal is running forty minutes late.")
r("Infosys and Wipro are both hiring freshers from Mysuru this season.")
r("Mahindra's new tractor model is popular among sugarcane growers.")
r("Please water the tulsi plant and switch off the porch light.")
r("Paneer tikka was good but the dal makhani needed more salt.")
r("Lakme ka naya kajal try kiya, bilkul nahi failta.", "h")
r("The Narmada canal work in Kutch will resume after the monsoon.")
r("Pongal holidays are from 14 to 17 January for all branches.")
r("गंगा का जलस्तर खतरे के निशान से ऊपर पहुँच गया है।")
r("आज का मौसम सुहावना है, शाम को हल्की बारिश हो सकती है।")
r("ज्योति जलाकर कार्यक्रम का शुभारंभ किया जाएगा।")
r("I want a refund from Flipkart; the kurta colour is not what was shown.")
r("Neem, haldi and chandan face pack suits oily skin.")
r("The Saraswati Vidya Mandir annual function is on Saturday.")
r("Apollo pharmacy delivers till 11 pm in our area.")
r("Kripya line mein khade rahein aur apni baari ka intezaar karein.", "h")
r('{"status":"ok","service":"ganga-payments","latency_ms":212,"region":"ap-south-1"}', "s")
r("date,item,qty\n04-May,basmati rice,25\n05-May,toor dal,10", "s")
r("2026-08-15 00:00:01 CRON nightly_backup finished, 0 errors", "s")
r("The Himalaya face wash and Dabur honey are both out of stock.")
r("Ekadashi falls on Sunday this time, so the canteen will serve fruit.")
r("Sapna tha ki pahadon mein ek chhota sa ghar ho.", "h")
r("Charminar area gets very crowded during Ramzan evenings.")
r("Can you explain the difference between Sagar Mala and Bharat Mala projects?")
r("Hope you have a great June; the Manali road should be open by then.")
r("Maruti service reminder: your car is due for an oil change.")
r("Onam sadya is served on a banana leaf with over twenty dishes.")
r("Mera internet bahut slow chal raha hai, speed test bhi fail ho raha hai.", "h")
r("Kaveri water release is again being debated in Mandya.")
r("The arjuna bark decoction is mentioned in Ayurveda for the heart.")
r("Use the Krishna district pincode list for this mail merge.")
r("Surya namaskar karne se peeth ka dard kam hota hai kya?", "h")
r("Monsoon Wedding package includes mehendi, haldi and reception decor.")
r("The class diagram has Account, Ledger and Voucher entities.")
r("Ola cancelled twice, so I took the Rapido from Indiranagar metro.")
r("Sharbat, jalebi and samosa for forty guests, budget five thousand.")
r("The Brahmaputra express halts at Guwahati for twenty minutes.")
r("Aakash mein baadal hain, chhata saath le jaana.", "h")


MARK = re.compile(r"⟨([^⟨⟩]*)⟩")


def build_row(markup, flags, rng):
    parts, entities, pos = [], [], 0
    for match in MARK.finditer(markup):
        kind, sep, value = match.group(1).partition(":")
        if not sep:
            kind, value = "PERSON", match.group(1)
        elif kind == "AADHAAR":
            value = aadhaar(rng, value)
        parts += [markup[pos : match.start()], value]
        entities.append({"type": kind, "value": value})
        pos = match.end()
    text = "".join(parts) + markup[pos:]
    people = [e["value"] for e in entities if e["type"] == "PERSON"]
    checks = {
        "lowercase_name": any(v.islower() for v in people),
        "single_name": any(len(v.split()) == 1 for v in people),
        "caps_name": any(v.isupper() for v in people),
        "devanagari": re.search("[\u0900-\u097f]", text) is not None,
        "hinglish": "h" in flags,
        "structured_text": "s" in flags,
        "negative": not entities,
    }
    return {"text": text, "entities": entities, "tags": [t for t, on in checks.items() if on]}


def build():
    rng = random.Random(SEED)
    rows = [build_row(markup, flags, rng) for markup, flags in ROWS]
    rng.shuffle(rows)
    return [{"id": f"k{i:03d}", **row} for i, row in enumerate(rows, 1)]


def check(rows):
    assert len(rows) == TOTAL, f"expected {TOTAL} rows, got {len(rows)}"
    assert len({r["id"] for r in rows}) == TOTAL, "duplicate ids"
    assert len({r["text"] for r in rows}) == TOTAL, "duplicate texts"
    for row in rows:
        assert not set("⟨⟩") & set(row["text"]), f"stray markup in {row['id']}"
        for ent in row["entities"]:
            value = ent["value"]
            assert value and value == value.strip() and value in row["text"], row["id"]
            if ent["type"] == "AADHAAR":
                digits = re.sub(r"[ -]", "", value)
                assert re.fullmatch(r"[2-9]\d{11}", digits) and verhoeff_ok(digits), row["id"]
            if ent["type"] == "PAN":
                assert re.fullmatch(r"[A-Z]{5}\d{4}[A-Z]", value), row["id"]
            if ent["type"] == "PHONE":
                digits = re.sub(r"\D", "", value)
                assert re.fullmatch(r"(91|0)?[6-9]\d{9}", digits), row["id"]
            if ent["type"] == "EMAIL":
                assert re.search(r"@example\.(com|org|in|co\.in)$", value), row["id"]
        if "negative" in row["tags"]:
            assert not row["entities"], row["id"]


def main():
    rows = build()
    check(rows)
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "heldout2.jsonl")
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")
    types = Counter(e["type"] for row in rows for e in row["entities"])
    tags = Counter(t for row in rows for t in row["tags"])
    person_rows = sum(any(e["type"] == "PERSON" for e in row["entities"]) for row in rows)
    print("rows", len(rows), "person_rows", person_rows)
    print("types", dict(sorted(types.items())))
    print("tags", dict(sorted(tags.items())))


if __name__ == "__main__":
    main()
