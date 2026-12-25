"""Build eval/heldout3.jsonl, a hand-written blind test set. All data is made up.

Markup: ⟨name⟩ is a PERSON, ⟨TYPE:value⟩ is any other type. A "?" at the end of an
AADHAAR value is replaced by its Verhoeff check digit.
Flags: h hinglish, d devanagari, l lowercase, c caps, s structured, u uncommon.
"""

import json
import random
import re
from collections import Counter
from pathlib import Path

FLAGS = {
    "h": "hinglish",
    "d": "devanagari",
    "l": "lowercase",
    "c": "caps",
    "s": "structured",
    "u": "uncommon",
}

POSITIVE = [
    # single first names
    ("", "Can you draft a polite reminder to ⟨Sudeshna⟩ about the overdue library books?"),
    ("", "⟨Harpreet⟩ said the tractor loan papers are still stuck at the branch."),
    ("u", "My roommate ⟨Lalthanpuia⟩ wants to learn Rust. Suggest a four week plan."),
    ("u", "Ask ⟨Thangjam⟩ whether the Imphal vendor has shipped the looms."),
    (
        "u",
        "⟨Imlirenla⟩ has finished the first draft of the grant proposal, please tighten the abstract.",
    ),
    ("", "The feedback from ⟨Fatima⟩ was that the onboarding form has too many steps."),
    ("u", "Neighbour kid ⟨Tamizhselvan⟩ needs help with quadratic equations, class 10 level."),
    ("", "Tell ⟨Aparajita⟩ I will be fifteen minutes late to the viva."),
    (
        "u",
        "I am mentoring ⟨Jhilik⟩ and ⟨Bitupan⟩ this quarter; suggest goals for two junior analysts.",
    ),
    (
        "",
        "Our cook ⟨Kamala⟩ asked for an advance of 3000, sent to ⟨UPI:kamala.cook@axl⟩. Write a simple receipt for it.",
    ),
    ("u", "⟨Birsa⟩ and I are splitting the rent 60-40, make a small table for twelve months."),
    ("u", "Got a message from ⟨Dhruvit⟩ that the Rajkot warehouse is flooded."),
    ("u", "Why did ⟨Ezhilarasi⟩ get a higher rating than the others? Compare the notes."),
    # full names
    (
        "",
        "Prepare a one page bio of our new trustees, ⟨Meenakshi Sundaresan⟩ and ⟨Hoshang Bharucha⟩, for the annual report.",
    ),
    ("", "⟨Debojyoti Mukhopadhyay⟩ will present the soil sampling results after lunch."),
    (
        "u",
        "The land was sold by ⟨Budhram Hansda⟩ to ⟨Chotelal Marandi⟩ in 1998; explain the mutation process.",
    ),
    ("u", "Please introduce ⟨Temsuinla Jamir⟩ as the keynote speaker in two sentences."),
    ("u", "⟨Khriesinuo Angami⟩ has joined the Kohima office as programme lead."),
    (
        "",
        "Our tenant ⟨Pradyumna Kulkarni⟩ and his wife ⟨Mrunal⟩ gave notice on the 4th. What does the law say about the deposit?",
    ),
    ("u", "⟨Behroze Daruwalla⟩ and ⟨Nergish Contractor⟩ designed the original logo in 1987."),
    ("", "Rewrite: '⟨Lakshmi Narasimhan⟩ was not cooperative during the audit.' Make it neutral."),
    (
        "u",
        "The panel has ⟨Nongthombam Bidyarani⟩, ⟨Rituparna Hazarika⟩ and one member from the ministry.",
    ),
    ("", "⟨Mohammed Shihabudheen⟩ from the Kozhikode team found the bug in the invoice module."),
    (
        "",
        "Witness statement: I saw ⟨Rukmini Behera⟩ and ⟨Kalu Charan Jena⟩ leave the premises at about 9.40 pm.",
    ),
    (
        "u",
        "Please check if ⟨Zoramthangi Ralte⟩ is eligible for the travel allowance, Aadhaar ⟨AADHAAR:3916 5528 704?⟩.",
    ),
    (
        "",
        "The complaint was filed by ⟨Arvinder Kaur Sethi⟩ against the builder, ⟨Naveen Bansal⟩. Her PAN is ⟨PAN:CJTPS1864D⟩.",
    ),
    (
        "",
        "I'm writing a eulogy for my grandfather, ⟨Venkateshwara Prasad Chaganti⟩, a retired railway guard.",
    ),
    ("", "Contract between Bluefin Traders and ⟨Jignesh Ramanlal Vaghela⟩ expires in March."),
    ("u", "Who should review the paper, ⟨Sukanta Mahapatra⟩ or ⟨Ipsita Nayak⟩?"),
    (
        "",
        "Translate this letter for ⟨Shabana Ansari⟩ into simple English and mail it to ⟨EMAIL:shabana_a@example.in⟩.",
    ),
    (
        "u",
        "⟨Perizaad Engineer⟩ asked for the revised floor plan by Friday, her mail is ⟨EMAIL:perizaad.e@example.com⟩.",
    ),
    (
        "u",
        "The defendant, ⟨Vellaisamy Karuppiah⟩, denies all three charges. His brother ⟨Sudalaimuthu⟩ is the second accused.",
    ),
    # initials
    ("", "Kindly send the minutes to ⟨R. K. Bhattacharjee⟩ before noon."),
    ("", "⟨S. Muthulakshmi⟩ and ⟨T. V. Raghavendra⟩ approved the purchase order."),
    ("", "The thesis was examined by ⟨P. Jayachandran⟩ of the physics department."),
    ("", "⟨Vinod K⟩ is on leave, route his tickets to ⟨Sreelatha M⟩."),
    (
        "u",
        "Cheque returned: drawer ⟨K. Elangovan⟩, PAN ⟨PAN:BXWPE6629Q⟩, reason: signature mismatch.",
    ),
    ("", "⟨M.S. Gill⟩ has objected to clause 7. Draft a reply."),
    ("u", "⟨H. Lalrinawma⟩ is the nodal officer for this scheme."),
    ("", "Cite this as ⟨A. B. Deshpande⟩ and ⟨N. Qureshi⟩, 2016, vol. 4."),
    ("", "The survey map was signed by ⟨J. D'Souza⟩ and the village accountant."),
    (
        "u",
        "Please loop in ⟨Chinnadurai V⟩ for the borewell quotation, his number is ⟨PHONE:94433-20871⟩.",
    ),
    # lowercase
    ("l", "hey can u check what ⟨snehal⟩ wrote in the last para, sounds off to me"),
    ("l", "my manager ⟨priyanka menon⟩ keeps moving the deadline, how do i push back nicely"),
    ("lu", "⟨tsering⟩ and me are going to spiti in june, give itinerary for 6 days"),
    (
        "l",
        "write a leave msg to ⟨anand⟩ sir, fever since yesterday",
    ),
    ("l", "ok so ⟨faizan⟩ owes me 1200 and ⟨joel⟩ owes 450, who pays what for the cab"),
    ("lu", "need a caption for my friend ⟨mridusmita⟩'s dance video"),
    ("lu", "pls fix grammar: ⟨arokiaraj⟩ have went to the site and he dont call back"),
    (
        "l",
        "the plumber ⟨santosh yadav⟩ charged 900 for a tap washer, paid to ⟨UPI:santoshplumb@upi⟩, is that normal",
    ),
    ("l", "our team lead is ⟨gayathri krishnan⟩, need a one line intro for the newsletter"),
    ("lu", "⟨nungshitombi⟩ shared the notes for unit 3, summarise them"),
    ("l", "call ⟨ramesh⟩ at ⟨PHONE:9840127756⟩ and ask abt the fridge"),
    ("l", "i told ⟨kavya⟩ to send money on ⟨UPI:kavya.r92@okaxis⟩ but it failed twice, why"),
    (
        "l",
        "tenant name is ⟨abdul rahim⟩, aadhaar ⟨AADHAAR:70441836295?⟩, make a rent receipt for 11500 for august",
    ),
    ("lu", "can someone tell ⟨sushruth⟩ his pr broke the build again"),
    # caps
    ("c", "TRANSFER RS 25,000 TO ⟨SUNITA AGRAWAL⟩ TOWARDS SCHOOL FEES OF ⟨VIHAAN⟩."),
    (
        "cu",
        "NOTICE: ⟨MARIMUTHU PANDIAN⟩ AND ⟨CHELLAMMAL⟩ ARE HEREBY DIRECTED TO APPEAR ON 12 MARCH.",
    ),
    (
        "cs",
        "NAME: ⟨JASWINDER SINGH BRAR⟩\nFATHER'S NAME: ⟨KARNAIL SINGH BRAR⟩\nPAN: ⟨PAN:BRKPB4471L⟩",
    ),
    ("cs", "PASSENGER ⟨NAZNEEN BEGUM⟩ SEAT B2 41 STATUS CNF MOB ⟨PHONE:8527063194⟩"),
    ("c", "URGENT PLEASE CALL ⟨DINESH⟩ BEFORE THE BANK CLOSES"),
    ("cs", "NEFT CR-HDFC0000412-⟨TUSHAR VINAYAK GOKHALE⟩-RENT NOV"),
    ("cu", "WE REGRET THAT ⟨LALBIAKZUALI⟩ HAS NOT CLEARED THE PHYSICAL TEST."),
    ("cs", "PATIENT: ⟨SAROJINI PATNAIK⟩ AGE 67 F WARD 3 BED 12 ATTENDANT ⟨BIKASH PATNAIK⟩"),
    ("c", "CONGRATULATIONS TO ⟨ABHINAV⟩ AND ⟨RIDDHIMA⟩ ON WINNING THE QUIZ!"),
    ("cs", "AADHAAR ⟨AADHAAR:4821 7730 915?⟩ ⟨MOHD ARSHAD KHAN⟩ DOB 01/01/1990"),
    ("cs", "IMPS/P2A/⟨V SRINIVASA RAO⟩/SBIN/TILES PAYMENT"),
    ("cu", "KIND ATTN: ⟨FREDDY MISTRY⟩, ACCOUNTS PAYABLE"),
    # hinglish
    ("h", "⟨Pooja⟩ ne kal ka report abhi tak nahi bheja, ek polite reminder likh do"),
    ("h", "Yaar ⟨Manpreet⟩ ko samjhao ki bina test ke deploy mat kare"),
    (
        "h",
        "Mere bhai ⟨Aftab⟩ ka resume theek kar do, fresher hai BCom wala, email ⟨EMAIL:aftab.bcom@example.org⟩",
    ),
    ("hu", "⟨Ghanshyam⟩ kaka ke liye shaadi ki saalgirah ka message chahiye"),
    ("hl", "⟨neha⟩ bol rahi thi ki meeting cancel ho gayi, sach hai kya"),
    ("hl", "bhai ⟨vikrant⟩ ka number de ⟨PHONE:+91 98203 41167⟩ ye wala band aa raha hai"),
    (
        "h",
        "⟨Rameshwar Tiwari⟩ ji ka pension form kaise bharna hai, Aadhaar ⟨AADHAAR:8260 3375 149?⟩ hai, step by step batao",
    ),
    (
        "h",
        "Papa ka naam ⟨Omprakash Vishwakarma⟩ hai aur PAN ⟨PAN:DLWPV8823K⟩, form mein kahan likhna hai?",
    ),
    ("hl", "⟨sakshi⟩ aur ⟨tanmay⟩ dono late aaye the aaj, hr ko mail likh do"),
    ("h", "Kal ⟨Irfan⟩ bhai ke yahan daawat hai, kya gift le jau?"),
    ("hu", "⟨Bhuvaneshwari⟩ madam ne bola assignment dobara karo, reason samajh nahi aaya"),
    ("hl", "⟨guddu⟩ ko 500 bhej diye ⟨UPI:guddu1987@ybl⟩ pe, screenshot bhi hai"),
    ("h", "Doctor ⟨Sameera Siddiqui⟩ ne ye dawai likhi hai, khaane ke baad leni hai ya pehle?"),
    (
        "hu",
        "Hamare sarpanch ⟨Dhanpat Oraon⟩ aur ⟨Phulmani Oraon⟩ ko road ke liye application likhni hai",
    ),
    ("hu", "Maasi ⟨Shakuntala⟩ aur mausaji ⟨Triloki Nath⟩ Haridwar ja rahe hain, 3 din ka plan do"),
    # devanagari
    ("d", "⟨सुरेश⟩ को कल की बैठक के बारे में एक छोटा संदेश लिख दो।"),
    ("d", "मेरी बेटी ⟨काव्या⟩ के लिए दस वाक्यों का भाषण चाहिए।"),
    ("d", "श्री ⟨रामनिवास चौधरी⟩ ने जमीन के कागज जमा कर दिए हैं।"),
    ("d", "श्रीमती ⟨विमला देवी⟩ का आधार नंबर ⟨AADHAAR:7345 1902 668?⟩ है, आवेदन पत्र बना दो।"),
    ("du", "⟨हरिशंकर परसाल⟩ जी की दुकान का किराया तीन महीने से बाकी है।"),
    ("d", "क्या ⟨आयशा⟩ और ⟨ज़ैनब⟩ दोनों छात्रवृत्ति के लिए पात्र हैं?"),
    ("d", "डॉ. ⟨प्रकाश आमटेकर⟩ ने मरीज को आराम करने की सलाह दी है।"),
    ("d", "⟨मोहन लाल गुर्जर⟩ का मोबाइल ⟨PHONE:7014339826⟩ बंद आ रहा है।"),
    ("d", "शिकायतकर्ता ⟨गीता कुमारी⟩ और उनके पति ⟨रमाकांत⟩ ने बताया कि बिजली का बिल गलत आया है।"),
    ("du", "⟨बुधिया मुंडा⟩ को वृद्धावस्था पेंशन कब मिलेगी?"),
    ("d", "माझा भाऊ ⟨संकेत⟩ पुण्यात नोकरी शोधत आहे, त्याचा बायोडाटा सुधारून द्या."),
    ("d", "⟨अश्विनी जोशी⟩ यांना धन्यवाद पत्र लिहायचे आहे."),
    ("du", "⟨दत्तात्रय भोसले⟩ आणि ⟨यशोदा भोसले⟩ यांच्या नावे सातबारा आहे."),
    ("d", "प्रिय ⟨निधि⟩, तुम्हारा पत्र मिला, पढ़कर बहुत अच्छा लगा।"),
    ("du", "कक्षा अध्यापक ⟨त्रिभुवन नारायण पाठक⟩ ने उपस्थिति कम होने की सूचना दी।"),
    ("d", "मैंने ⟨सलीम अंसारी⟩ से दो हजार रुपये उधार लिए थे, अब ⟨UPI:salim.ansari@okhdfcbank⟩ पर लौटाने हैं।"),
    ("ds", "नाम: ⟨पार्वती बिष्ट⟩\nगाँव: रानीखेत\nपैन: ⟨PAN:CQNPB6150R⟩"),
    ("du", "वकील ⟨इंद्रजीत लांबा⟩ ने अगली तारीख मांगी है।"),
    # honorifics, medical, HR, bank, legal
    ("", "Dr. ⟨Nandini Rao⟩ advised a repeat TSH in six weeks. What does that test measure?"),
    (
        "",
        "Smt. ⟨Kanchan Bala Das⟩ has requested a correction in her ration card, Aadhaar ⟨AADHAAR:9471 0682 357?⟩.",
    ),
    ("", "Shri ⟨Balwant Rai⟩ will inaugurate the new wing on Monday."),
    ("u", "Adv. ⟨Feroze Poonawala⟩ sent a legal notice; explain what section 138 means."),
    (
        "s",
        "Discharge summary\nPt: ⟨Gopalakrishnan Nair⟩, 58/M\nDx: acute gastritis\nConsultant: Dr ⟨Susan Kurien⟩",
    ),
    ("s", "c/o ⟨Munni Devi⟩, 34 F, fever x 3 days, no rash, BP 110/70. Suggest differentials."),
    (
        "s",
        "Employee: ⟨Siddharth Balan⟩\nRating: 3/5\nManager note: good with clients, weak on documentation.\nReviewer: ⟨Rukhsar Mirza⟩\nPAN: ⟨PAN:DVSPB3390G⟩",
    ),
    ("", "Exit interview: ⟨Farheen⟩ cited long commute and lack of growth as reasons."),
    (
        "s",
        "KYC pending for ⟨Parminder Kaur⟩, Aadhaar ⟨AADHAAR:63520418897?⟩, PAN ⟨PAN:EZTPK2096M⟩.",
    ),
    ("", "Loan guarantor ⟨Subrata Ghoshal⟩ has a PAN mismatch: ⟨PAN:AHGPG7312C⟩ on file."),
    ("u", "Sister ⟨Philomina⟩ runs the clinic at Dumka on weekends."),
    ("u", "Capt. ⟨Yumnam Ibochouba⟩ was posted to Leh in 2009."),
    # structured
    (
        "s",
        "id,name,city,amount\n101,⟨Ritesh Jaiswal⟩,Bhilai,4500\n102,⟨Noor Jahan⟩,Malda,3900\n103,⟨Xavier Lobo⟩,Margao,7100",
    ),
    (
        "s",
        '{"customer": "⟨Swapnil Wankhede⟩", "email": "⟨EMAIL:swapnil.w@example.com⟩", "status": "active"}',
    ),
    ("s", '{"user":{"first_name":"⟨Oviya⟩","phone":"⟨PHONE:8056217743⟩"},"plan":"gold"}'),
    (
        "su",
        '[{"emp":"⟨Lhingneikim Haokip⟩","dept":"Finance"},{"emp":"⟨Pranjal Saikia⟩","dept":"Legal"}]',
    ),
    (
        "s",
        "2026-02-11 09:14:22 INFO kyc.service - verified aadhaar=⟨AADHAAR:29084416735?⟩ name=⟨Hemant Solanki⟩ operator=⟨Jagruti⟩",
    ),
    ("s", "INSERT INTO members (name, pan) VALUES ('⟨Aravind Swaminathan⟩', '⟨PAN:FJSPS5548N⟩');"),
    (
        "s",
        "Ticket #48213\nRaised by: ⟨Monalisa Sahoo⟩\nIssue: OTP not received on ⟨PHONE:91-7978450312⟩\nPriority: P2",
    ),
    ("s", "| Name | Role |\n|---|---|\n| ⟨Chirag Thakkar⟩ | Dev |\n| ⟨Bincy Varghese⟩ | QA |"),
    (
        "s",
        "name: ⟨Gurnoor Sandhu⟩\nnominee: ⟨Ekam Sandhu⟩\nupi: ⟨UPI:gurnoor-s@oksbi⟩\nmonthly_limit: 20000",
    ),
    (
        "s",
        "Attendance 14 Jan\n1. ⟨Ayesha Khatun⟩ - P\n2. ⟨Biswajit Pradhan⟩ - A\n3. ⟨Devika Pillai⟩ - P\n4. ⟨Sonam Dorjee⟩ - P",
    ),
    (
        "s",
        "From: ⟨Rajalakshmi Iyer⟩ <⟨EMAIL:r.iyer@example.org⟩>\nTo: accounts\nSubject: Revised quote\n\nPlease see the attached quote.",
    ),
    ("s", "txn_id;payer;vpa\n88120;⟨Mehul Zaveri⟩;⟨UPI:mehulz77@okicici⟩"),
    # signatures and mail threads
    (
        "s",
        "Hi ⟨Tejaswini⟩,\n\nPlease share the GST working for Q2.\n\nRegards,\n⟨Lokesh Gowda⟩\nSenior Accountant",
    ),
    (
        "s",
        "Thanks and regards,\n⟨Ashfaque Hussain⟩\nMob: ⟨PHONE:+91-9007714582⟩\n⟨EMAIL:ashfaque@example.com⟩",
    ),
    (
        "s",
        "On Tue, 3 Feb 2026, ⟨Charulata Sen⟩ wrote:\n> The venue has changed to Hall B.\nNoted, thanks.\n- ⟨Joydeep⟩",
    ),
    (
        "s",
        "Dear Mr. ⟨Ponnuswamy⟩,\nYour request for a duplicate passbook is being processed.\nBranch Manager",
    ),
    ("s", "Sent by ⟨Vaishnavi⟩ from my phone. Please ignore typos."),
    ("su", "Yours faithfully,\n⟨Keduovilie Kire⟩\nHeadmaster\n⟨EMAIL:head.school@example.org⟩"),
    # lists
    (
        "",
        "Split these people into two teams: ⟨Akshay⟩, ⟨Bhavna⟩, ⟨Clement⟩, ⟨Dilshad⟩, ⟨Eshwar⟩ and ⟨Gitanjali⟩.",
    ),
    (
        "u",
        "Shortlisted: ⟨Kuldeep Rathva⟩, ⟨Mary Kharkongor⟩, ⟨Sivagami Chidambaram⟩. Draft the invite mail.",
    ),
    ("l", "make a rota for ⟨suman⟩, ⟨ravi⟩, ⟨shaheen⟩ and ⟨pinto⟩, one person each evening"),
    # words as names
    ("", "⟨Sunny⟩ and ⟨Lovely⟩ are getting married in December, write the invitation text."),
    ("", "Please thank ⟨Baby John⟩ for fixing the generator."),
    ("", "⟨Prince⟩ didn't submit his homework again, write a note to his parents."),
    (
        "u",
        "⟨Badal⟩ drove the school van for twenty years, suggest a retirement gift. We collected money on ⟨UPI:schoolvan@kotak⟩.",
    ),
    ("", "My colleague ⟨Khushi⟩ was upset after the review, how should I talk to her?"),
    (
        "u",
        "Ask ⟨Happy Singh⟩ if the shop is open on Sunday, his PAN for the bill is ⟨PAN:AKLPS9075J⟩.",
    ),
    # foreign
    (
        "",
        "Our auditor ⟨Katarzyna Nowak⟩ lands in Mumbai on the 9th, plan her pickup with our driver ⟨Vithoba⟩.",
    ),
    ("", "⟨Kenji Watanabe⟩ and ⟨Olivia Bennett⟩ will join the call from Osaka and Leeds."),
    # other PII mixes and PII without names
    ("", "Send the invoice to ⟨EMAIL:billing.desk7@example.org⟩ and copy ⟨Trupti⟩."),
    (
        "",
        "Is ⟨AADHAAR:5567-2093-481?⟩ a valid format for the scholarship portal? ⟨Yusuf⟩ typed it with hyphens.",
    ),
    (
        "",
        "⟨Hiral Parekh⟩ gave two numbers, ⟨PHONE:098250 66713⟩ and ⟨PHONE:6352118904⟩. Which one looks like a mobile?",
    ),
]

# Rows that carry PII but no name.
NO_NAME = [
    (
        "s",
        "ERROR payment failed user=⟨EMAIL:ishita.dutta@example.in⟩ vpa=⟨UPI:ishitad@paytm⟩ code=U30",
    ),
    (
        "",
        "Update my contact email from ⟨EMAIL:old_box21@example.in⟩ to ⟨EMAIL:newbox.21@example.com⟩ in this letter.",
    ),
    ("h", "Is UPI pe paise bhejo ⟨UPI:7702315648@ibl⟩, aur confirm karo"),
    ("s", "pan_no=⟨PAN:GMYPD3907H⟩&fy=2025-26&form=26AS returned 404, why?"),
    ("", "Mask the middle digits of ⟨AADHAAR:8173 6420 559?⟩ and show me the regex."),
]

NEGATIVE = [
    ("", "Compare Bajaj Pulsar and Hero Splendor on mileage and service cost."),
    ("", "What is the best time to visit Mahabaleshwar and Panchgani?"),
    ("", "The office is on Mahatma Gandhi Road, next to the State Bank of India branch."),
    ("", "Does Tata Motors pay a higher dividend than Mahindra & Mahindra?"),
    ("", "How do I reach Chhatrapati Shivaji Maharaj Terminus from Andheri by local train?"),
    ("", "Give me a recipe for Hyderabadi Biryani and Mirchi Ka Salan for eight people."),
    ("", "Explain the significance of Raksha Bandhan and Bhai Dooj to a ten year old."),
    ("", "Is Crocin the same as Dolo 650? Can it be taken with Pan D?"),
    ("", "Book a cab from Rajiv Chowk to Indira Gandhi International Airport for 5 am."),
    ("", "Which is better for a beginner, Zerodha Kite or Groww?"),
    ("", "The Department of Posts has revised Speed Post tariffs from October."),
    ("", "Summarise the plot of a typical Panchatantra story in five lines."),
    ("", "Our Diwali sale starts Monday: 20% off on Kanjeevaram, Banarasi and Chanderi sarees."),
    ("", "Is Lakme Eyeconic waterproof, or should I buy Maybelline?"),
    ("", "Write a product description for Shakti Bhog Atta, 10 kg pack."),
    ("", "How far is Salem from Madurai by road?"),
    ("", "Draft a tweet about the Kaveri water level at Mettur."),
    ("", "The Sardar Patel Stadium gate closes at 7 pm on match days."),
    ("", "What does Ashoka Buildcon do and how is it different from Larsen & Toubro?"),
    ("", "Plan a menu with Litti Chokha, Thekua and Sattu Sharbat for a Bihari food stall."),
    ("", "Explain the Raman effect for a class 12 student."),
    ("", "Which bank branch in Lajpat Nagar has a locker facility?"),
    ("", "Alphonso, Kesar and Dasheri: which mango has the highest pulp content?"),
    ("", "Write a short note on Durga Puja pandals in Kolkata."),
    ("", "The Bodhi Tree Cafe in Fort Kochi serves good filter coffee."),
    ("", "Compare Royal Enfield Himalayan with the KTM Adventure for Ladakh."),
    ("", "My Himalaya Neem face wash expired in June, is it still safe?"),
    ("", "Is Godrej Interio furniture better than Durian for a small flat?"),
    ("", "Sahyadri School is closed on account of Ganesh Chaturthi."),
    ("", "Rewrite: 'Hope this finds you well. Grace period ends on Friday.'"),
    ("", "Our Customer Success team will meet the Procurement and Legal teams on Thursday."),
    ("", "Dear Sir or Madam, I am writing to enquire about the vacancy in your Pune office."),
    ("", "The Jhelum Express was four hours late at Itarsi Junction."),
    ("", "Suggest names for a bakery. I like short words such as Crumb or Butterfly."),
    ("", "What are the side effects of Ashwagandha and Shatavari taken together?"),
    ("", "Dr. Reddy's Laboratories reported higher revenue this quarter."),
    ("", "Is Sai Baba Colony in Coimbatore a good area to rent a two bedroom flat?"),
    ("", "How is Kathak different from Kuchipudi and Mohiniyattam?"),
    ("", "Convert the PM Kisan eligibility rules into a simple checklist."),
    ("", "The Asian Paints shade 'Morning Glory' looks greener than the card."),
    ("h", "Aaj mausam bahut accha hai, chalo Marine Drive chalte hain"),
    ("h", "Bhai ye Jio ka recharge kitne ka hai ab, sasta wala batao"),
    ("h", "Mummy ne bola doodh aur dahi le aana, list bana do"),
    ("h", "Kal Holi hai, office ke liye chhota sa message likh do"),
    ("hl", "yaar exam ka tension ho raha hai, kuch tips do na"),
    ("hl", "kya scene hai weekend ka, lonavala ya alibaug"),
    ("hl", "umeed hai ki pooja ke baad prasad sabko milega, 50 logon ka hisaab batao"),
    ("h", "Swiggy se order kiya tha, paneer tikka thanda aaya, complaint likho"),
    ("hl", "asha hai aap theek honge, neeche diya gaya form bhar dijiye"),
    ("h", "Ghar ka AC thanda nahi kar raha, Voltas wale ko kya bolu?"),
    ("d", "दिल्ली से जयपुर की सबसे सस्ती ट्रेन कौन सी है?"),
    ("d", "मकर संक्रांति पर तिल के लड्डू बनाने की विधि बताओ।"),
    ("d", "भारतीय स्टेट बैंक में खाता खोलने के लिए कौन से दस्तावेज चाहिए?"),
    ("d", "आशा है कि आप सब कुशल होंगे, कृपया नई किरण योजना की जानकारी भेजें।"),
    ("l", "how do i center a div with tailwind, tried everything"),
    ("l", "is the summer batch at vellore cheaper than the one in manipal"),
    ("l", "my jasmine plant has yellow leaves, too much water or too little"),
    ("c", "FINAL REMINDER: ELECTRICITY BILL DUE ON 15 MARCH. PAY AT ANY BESCOM COUNTER."),
    ("c", "NO PARKING IN FRONT OF GATE. VEHICLES WILL BE TOWED BY TRAFFIC POLICE."),
    ("cs", "SELECT CITY, SUM(AMOUNT) FROM SALES WHERE STATE = 'KERALA' GROUP BY CITY;"),
    (
        "s",
        "2026-01-08 22:10:03 WARN scheduler.Worker - job 918273645546 retried 3 times, host=ganga-02",
    ),
    (
        "s",
        "TypeError: Cannot read properties of undefined (reading 'Rose') at Chart.render (Chart.js:214)",
    ),
    ("s", '{"product": "Nirma Super", "sku": "ABCDE12345", "warehouse": "Kalyan", "qty": 40}'),
    ("s", "sku,brand,mrp\n5501,Amul Gold,68\n5502,Mother Dairy,66\n5503,Nandini,52"),
    ("s", "git checkout -b feature/tulsi-theme && npm run build -- --mode staging"),
    (
        "s",
        "Order ID: 402-8837715-2290114\nItem: Milton Thermosteel 1L\nCourier: Blue Dart\nStatus: Out for delivery",
    ),
    ("s", "class Kiran(BaseModel):\n    wavelength: float\n    # ray model, not a user record"),
    ("s", "Agenda\n1. Budget Review\n2. Hiring Plan\n3. Vendor Selection\n4. Any Other Business"),
    (
        "",
        "Toll-free helpline 1800 11 2211 is not working. Which Consumer Affairs portal can I use?",
    ),
    ("", "Invoice INV-2026-004417 for Rs 98,40,000 was paid through RTGS on 14/02/2026."),
]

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
_P = [[0, 1, 2, 3, 4, 5, 6, 7, 8, 9], [1, 5, 7, 6, 2, 8, 3, 0, 9, 4]]
while len(_P) < 8:
    _P.append([_P[1][i] for i in _P[-1]])


def verhoeff_ok(number: str) -> bool:
    c = 0
    for i, digit in enumerate(reversed(number)):
        c = _D[c][_P[i % 8][int(digit)]]
    return c == 0


def fill_check_digit(value: str) -> str:
    digits = re.sub(r"[ -]", "", value)
    return next(value[:-1] + d for d in "0123456789" if verhoeff_ok(digits[:-1] + d))


def parse(markup: str) -> tuple[str, list[dict[str, str]]]:
    text, entities, spans, last = "", [], [], 0
    for m in re.finditer(r"⟨(?:([A-Z]+):)?([^⟨⟩]+)⟩", markup):
        kind, value = m[1] or "PERSON", m[2]
        if kind == "AADHAAR":
            value = fill_check_digit(value)
        text += markup[last : m.start()]
        spans.append((len(text), len(text) + len(value)))
        text += value
        entities.append({"type": kind, "value": value})
        last = m.end()
    text += markup[last:]
    assert "⟨" not in text and "⟩" not in text, text
    # Every standalone copy of a labelled value must itself be labelled.
    for e in entities:
        for m in re.finditer(re.escape(e["value"]), text):
            assert any(s <= m.start() and m.end() <= t for s, t in spans), (e, text)
    return text, entities


SHAPES = {
    "PERSON": r"\D+",
    "PAN": r"[A-Z]{3}P[A-Z]\d{4}[A-Z]",
    "PHONE": r"(?:\+?91[ -]?|0)?[6-9](?:[ -]?\d){9}",
    "UPI": r"[\w.-]+@[a-z]+",
    "EMAIL": r"[\w.]+@example\.(?:com|org|in)",
}


def main() -> None:
    rows = []
    groups = ((POSITIVE, []), (NO_NAME, []), (NEGATIVE, ["negative"]))
    for source, base in groups:
        for flags, markup in source:
            text, entities = parse(markup)
            assert bool(entities) != bool(base), text
            assert (source is POSITIVE) == any(e["type"] == "PERSON" for e in entities), text
            for e in entities:
                assert e["value"] in text
                if e["type"] == "AADHAAR":
                    digits = re.sub(r"[ -]", "", e["value"])
                    assert re.fullmatch(r"[2-9]\d{11}", digits) and verhoeff_ok(digits)
                else:
                    assert re.fullmatch(SHAPES[e["type"]], e["value"]), e
            tags = base + [FLAGS[f] for f in flags]
            rows.append({"text": text, "entities": entities, "tags": tags})
    random.Random(33).shuffle(rows)
    rows = [{"id": f"n{i:03}", **row} for i, row in enumerate(rows, 1)]

    print(len(rows), "rows:", len(POSITIVE), "with names,", len(NO_NAME), "other PII,", end=" ")
    print(len(NEGATIVE), "negative")
    print("labels:", dict(Counter(e["type"] for r in rows for e in r["entities"])))
    print("tags:", dict(Counter(t for r in rows for t in r["tags"])))
    assert len(rows) == 220
    assert len({r["id"] for r in rows}) == len({r["text"] for r in rows}) == 220

    out = Path(__file__).with_name("heldout3.jsonl")
    body = "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows)
    out.write_text(body, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
