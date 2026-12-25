"""Word lists for finding Indian names, which English language models often miss."""

# First names and surnames that are rarely ordinary words, so any letter case counts.
NAMES = frozenset(
    """
    aakash aarav aarti aayush abdul abel abhay abhijeet abhijit abhilash abhinav abhishek abraham
    achary acharya adarsh adil aditi aditya advait afreen aftab afzal agarwal aggarwal agnihotri
    ahluwalia ahmad ahmed ahmedi ahuja aibor aien aiyar ajay ajit ajith akanksha akash akhil
    akhilesh akhtar akram akshara akshay akshaya alam alok aloysius alphonse amandeep amarjeet
    ambika ambrose ameen ameena amina amit amita amitabh amjad ammini amol amrita amruta amrutha
    anagha anamika ananthakrishnan ananya anbarasan anbu aneesh angad angami anika aniket anil
    anindita anirban anirudh anita anitha anjali anjana ankit ankita ankur annamma anoop ansari
    ansh anshul antonio antony anuj anup anupam anupama anuradha anurag anushka anwar apang aparna
    apoorva apurva aravind aravindan archana arif arindam arjun armaan arnab arockia arpita arshad
    arti arul aruna arunachalam arundhati arvind arvinder aryan asghar asharani ashish ashok
    ashraf ashutosh ashwin ashwini asif asim aslam aswathy atif atul avantika avinash avinder avni
    ayaan ayesha ayush ayyappan azad azhar azmi babita babu babulal baburao bagchi bahadur baig
    baiju bajaj bakshi bala balaji balakrishnan balamurugan balasubramanian baldev baljeet baljit
    balram balwinder banerjee bano bansal barla barnabas barua baruah basanti basavaraj basheer
    bashir basu basumatary bawa beena beenu begum benedict besra bezbaruah bhagat bhagwan bhandari
    bhanu bharadwaj bhardwaj bhargav bhargavi bharucha bhaskar bhaskaran bhat bhatia bhatnagar
    bhatt bhattacharjee bhattacharya bhavana bhavani bhavesh bhavna bhavya bhil bhoi bhosale
    bhupen bhupender bhupinder bhushan bhutia bhuyan bibi bijoy biju bikash bilal bimal bindu
    binoy bipasha bipin birendra birju bishnoi bishnu biswajit biswanath biswas blessy borah boro
    bose brijesh bunty burhan chacko chakraborty chakravarthy chakravarty chandrakala chandrakant
    chandramohan chandran chandrasekhar chandrashekar chandrashekhar chandrika chandu charan
    charanjit chatterjee chaturvedi chaudhary chaudhuri chauhan chavan chellappa chettiar chettri
    chhaya chhetri chinmay chinnappa chinnasamy chintu chirag chitra choudhary choudhury chowdhury
    cleetus cyril dalip daljit damodar danish darshan darshana daruwala dasgupta dastur datta
    debashish debjani debnath deepa deepak deepali deepika deepti deka deol desai deshmukh
    deshpande devansh devendra devika devraj dhanalakshmi dhananjay dhanraj dhanush dharmendra
    dharmesh dheeraj dhillon dhiraj dhruv dhruva diksha dilbagh dilip dilshad dinesh dipak
    dipankar dipika divakar divya divyansh dixit dolma dorabjee dorai dorjee dsouza dubey dukhiram
    durgesh dutta dwivedi eknath ekta elangbam elango emmanuel esha eswaran ezhil fahad faisal
    faizah faizal faizan falguni farah fareed farhan farida farooq farzana fathima fatima
    fernandes fernando feroz firdaus firoz gadgil gadkari gagan gaikwad gajendra gandhi ganesan
    ganguly garima gaurav gauri gautam gautham gayathri gayatri gayen geeta geetha geeti geetika
    ghanshyam ghosh ghoshal girish gitanjali godbole gogoi gokhale gokul gomes gomez gonsalves
    gopal gopalakrishnan gopi gopinath goswami gouri govind govindan govindaraj gowda gowri goyal
    grewal guha gulshan gulzar gupta gurbachan gurdeep gurdial gurjeet gurmeet gurpreet gursharan
    gurung guruprasad gurvinder habib haider hameed hamid hanif hansda haokip harbans harbhajan
    hardeep hardik haresh hariharan harikrishnan harinder harini harish harjeet harjit haroon
    harpreet harsha harshad harshada harshal harshit harshita harshvardhan harshvardhini hasan
    haseena hassan hazarika hegde hema hemalatha hemangi hemant hemanth hembram hima himani
    himanshu hingorani hiral hitesh hmar hmingthanga hoshiar hrithik humayun husain hussain
    ibomcha ibrahim idris ilyas imran imtiaz inderjit indira indrajit indrani indu iqbal irfan
    irom irshad isha ishaan ishan ishita ishwar ismail iyengar iyer jacob jadhav jagadish
    jaganathan jagannath jagdish jaggi jagjit jagmohan jagruti jahangir jaideep jain jaiswal jamal
    jamatia jamir janaki janardan janardhan jarnail jasmeet jaspreet jasvinder jaswant jaswinder
    jatin javed jaya jayachandran jayakumar jayalakshmi jayalalitha jayant jayanta jayanthi
    jayaram jayashree jayesh jeetendra jennifer jerin jesudas jha jignesh jijo jinnah jitender
    jitendra jobin joginder johnson jomon joseph joshi joshua joydeep jyothi jyotirmoy jyotsna
    kabir kachari kadam kader kailash kajal kakoli kalita kalpana kalyani kamala kamalesh kamaraj
    kamat kamath kamble kamei kamini kamlesh kanchana kanhaiya kannan kapil kapoor karan karthik
    karthika karthikeyan kartik kartikeya karunakaran karunanidhi kashyap kasturi kaur kaushal
    kaushik kavita kavitha kavya kedar kedia keerthana keerthi keshav ketaki ketan khalid khatri
    khongwir khurana kikon kipgen kirti kiruthika kishan kishor kishore kisku kohli komal konwar
    koteswara kothari koushik krishnamurthy krishnan krupa kulbir kuldeep kulkarni kulwant kumar
    kumaran kumari kunal kundu kunjamma kuriakose kurian kurup kushal kuttan kutty lakhan
    lakhwinder lakra lakshman lakshmanan lalduhawma lalit lalita lalitha lalramnghaka lalremruata
    lalrinpuii lalthanmawia laltu latha lavanya laxman laxmi leela leena leo lepcha lohia
    loitongbam lokesh longkumer lyngdoh machado madan madhav madhavan madhavi madhu madhumita
    madhura madhuri madhusudan mahajan mahalakshmi mahanta mahapatra mahato mahendra mahesh
    maheshwari mahima mahmood majumdar majumder malathi malhotra malik malini mallika mamata mamta
    manas manasa manasi mandeep mangesh manimekalai maninder manish manisha manivannan manjeet
    manjiri manjit manju manjula manjunath manohar manoj manpreet mansi mansoor marak marandi
    maria mariam mariamma marwah masood mathew mathews mathur maulik maurya mayank mayur mayuri
    mazumdar md meena meenakshi meera megha meghana mehboob mehra mehrotra mehta melwin mendonca
    menezes menon merchant merin milan milind minakshi minal minz miraj mishra misra mistri mitali
    mithun mitra mittal mohammad mohammed mohan mohana mohanty mohapatra mohd mohini mohit moin
    momin monalisa mondal moni monika monisha monojit mousumi mridula mrinal mrinalini mubarak
    mubeen mudaliar mudassar mudgal mudit muhammad muhammed muivah mukesh mukherjee mukul mumtaj
    mumtaz munda munira munish munna murali muralidharan murmu murthy murugan murugesan mustafa
    muthu muthukumar muthuswamy nabeel nachiappan nadar nadeem nadia nafisa nagalakshmi nagaraj
    nagarajan nagaraju nagendra naidu naik nair nalini nambiar namrata nandakumar nandini nandita
    nandkishore nandu naorem naoroji narang narasimhan narayan narayana narayanan narendra naresh
    nargis nariman narinder naseem nasir nasreen natarajan natasha natwar naushad naveen navin
    navjot navneet navya nawaz nayak nazia neelam neelima neena neeraj neeta neethu neha nemi
    ngaithem nigam nikam nikhat nikhil nikita nilesh nilima nimisha nimmi niranjan nirmal nirmala
    nishad nishant nishikant nishtha nitin nitish nivedita nongrum noor noorjahan norbu nupur
    nusrat ojha okram omkar omprakash oommen oraon osman padma padmaja padmanabhan padmaraj
    padmavathi padmini paite palak palani palaniappan pallavi panchal pandey pandit pandya pankaj
    paresh parikh parinita parmar parminder parthasarathy parul parvathi parvati parveen parvez
    paswan patel pathak pathan pathania patil patnaik patra paulson pavan pavithra pawan pawar
    payal pema pestonjee phadke phoolmati phukan phulmati phuntsog pillai pinto piyush pocker
    poonam poornima prabhakar prabhakaran prabhat prabhu prachi pradeep pradhan pradip pradnya
    pradyumna prafulla prajakta prakash prakruti pramanik pramila pramod pranab pranali pranav
    pranjal prasad prasanna prasanth prasenjeet prasenjit prashant prashanth prateek prathibha
    pratibha pratik pratima praveen pravin preetam preethi preeti premchand prerna pritam prithvi
    priti priya priyadarshini priyanka priyanshu punam puneet punit purnima purohit purushottam
    puthran quraishi qureshi rabha rabindra rachana rachna radha radhakrishnan radhika rafiq
    raghav raghavan raghavendra raghu raghubir raghunath raheem rahim rahman rahul raina raizada
    rajagopal rajalakshmi rajamma rajan rajaram rajat rajeev rajendra rajendran rajesh rajeshwari
    rajeswari rajinder rajini rajiv rajkumar rajnish rajput rajshree raju rajveer rajwinder rakesh
    rakhee rakhi ramachandran ramadevi ramakrishna ramakrishnan ramalingam raman ramanand
    ramanathan ramanuj ramanujam ramaswamy ramdas ramesh rameshwar ramkumar ramlal ramya ranbir
    randeep randhawa randhir ranganathan ranganayaki rangarajan ranjan ranjana ranjeet ranjit
    ranjith rashid rashida rashmi rastogi rathi rathnam rathod rathore raut raveena ravi ravikumar
    ravinder ravindra ravindran rawat raza razak razia reang reddy reena reeta rehan rehana rehman
    rekha remya renjith renu renuka reshma revathi revathy riddhi ridhima rifat rinchen rinku
    rishabh rishi rishika ritesh ritika ritu rituparna riya riyaz rizwan robin rodrigo rohan
    rohini rohit rohith rongmei roopa roshan roshni rozario rubina rucha ruchi ruchika rudra
    rukaiya rukhsana rukmini runa rupa rupali rupam rupesh ruqaiya rustom saba sabharwal sabina
    sabir sabitha sabyasachi sachdeva sachin sadhana saee saha sahil sahoo sahu saif saikia sailo
    saini sajeev sajid sakshi sakthivel saleem salim salma salman saloni salunkhe samarth
    sameeksha sameena sameer samiksha samir samrat samuelson sanchita sandeep sandhu sandip
    sangeeta sangeetha sangita sangma sanjana sanjay sanjeev sanjiv sanjoy sanjukta sankar
    santhanam santhi santhosh santosh santosha sanya sapna sarala saravanan sardar sarfaraz sarika
    sarita saritha sarkar sarla saroj saroja sarojini sashi sasikala sasikumar satheesh sathish
    satish satnam satpal satpathy satyajit satyam satyanarayana saurabh savio savita savitha
    savitri sawant saxena seema selvakumar selvam selvaraj selvi senapati senthil sequeira seth
    sethi sethuraman shabana shabnam shafiq shah shahid shahnawaz shahnaz shahrukh shaikh shailaja
    shailendra shailesh shaista shakeel shakuntala shalini shamim shamsher shamsuddin shanaya
    shankar shankaran shanmugam shanmugasundaram shantanu sharad sharada sharma sharmila shashank
    shashi shashikant shekhar shenoy sherpa shetty shibu shijo shiju shikha shilpa shilpi shinde
    shireen shirin shivaji shivakumar shivam shivani shivraj shobha shobhana shome shraddha
    shreeya shreya shreyas shrikant shrinivas shrivastava shruthi shruti shubham shubhangi shukla
    shweta shyam shyamal shyamala shylaja sibi siddharth siddhi siddiqui sidharth sidhu sijo
    simran simranjeet singh singhal singhania sinha sini sirisha siva sivakumar sivaraman
    sivasankar smita smitha smriti sneha snehal sobha sohail soham sohini sohrab somasundaram
    somnath sonal sonali sonam soni sonia sonowal soren soumya soundararajan soundarya sourav
    souza sowmya sreedevi sreedhar sreeja sreekanth sreekumar sreelakshmi sreenivasan sreeram
    sridevi sridhar srikanth srinath srinivas srinivasan sriram srivastava srushti stalin stephan
    subbaiah subbarao subbu subbulakshmi subhadra subhash subhashini subhasish subodh subramaniam
    subramanian subramanyam sudarshan sudeep sudha sudhakar sudhanshu sudhir sudip sudipta
    sugandha suhas suhasini sujata sujatha sujay sujit sukanya sukhbir sukhdev sukhjinder
    sukhwinder sukumar sulaiman sulochana sultana suman sumanth sumathi sumedha sumeet sumit
    sumitha sumitra sundar sundaram sundari sunder suneeta suneetha sunil sunita sunitha suniti
    suparna supriya suraiya suraj surbhi surekha surender surendra surendran suresh surinder
    surjeet surjit surya suryakant suryawanshi sushant sushil sushila sushma sushmita susmita
    swami swaminathan swapan swapna swapnil swarna swarnalatha swathi swati syed tabassum tahir
    talwar tamanna tanaji tanmay tanuja tanushree tanveer tanvi tanya tapan tarannum tariq tarun
    tashi tejas tejaswini tejinder tenzin thakkar thakur thampi thangam thangaraj thangjam thapa
    thenmozhi thingbaijam thirumalai thomas thomson thoudam tirkey tiwary toppo tripathi tripathy
    trisha trivedi tsering tshering tulika tushar tyagi uday udayan udhayakumar ujjwal uma umesh
    unnikrishnan upadhyay upasana upendra urmila urvashi usharani usman utpal vadakkan vadivel
    vaibhav vaidehi vaidya vaiphei vaishali vaishnavi valli valsala vandana vani vanitha varghese
    varghis varkey varma varsha varun vasant vasantha vasanthan vasanthi vasudevan vasudha vasuki
    vasundhara vedant veena veera veerappan velmurugan velu venkat venkata venkataraman venkatesan
    venkatesh venkateswarlu venugopal verma vetrivel vibha vidhi vidya vignesh vijayakumar
    vijayalakshmi vijayan vijayaraghavan vikas vikram vikrant vimal vimala vinay vinayagam vinayak
    vineet vineeta vineeth vineetha vinita vinod vinoth vipin vipul viraj virender virendra
    vishakha vishal vishnu vishwajeet vishwanath vishwanathan vishwas viswanathan vivek vrinda
    vyas wadhwa waghmare wahid wangchuk wangdi warsi waseem wasif wasim xaxa yadav yadhav yamini
    yaseen yash yashika yashoda yashwant yasin yasmeen yasmin yeshi yogendra yogesh yogita yumnam
    yunus yusuf zaheer zahid zainab zakia zakir zareen zarine zeba zeenat zeliang zimik zohra
    zomuana zoramthanga zothansanga zoya zubair zubin zulfikar zulfiqar
    """.split()
)

# Names that are also words, places, gods or brands: count only with a capital letter.
CAPITALIZED_NAMES = frozenset(
    """
    albert alexander aman amar amir anand anant angela ankush anthony anu ao arpan arun asha
    benjamin bharat bharati bina brahma chakma chanda chandan chandni chandra charu
    christopher clement cyrus das david deep dev devi dominic durga edwin elias elizabeth francis
    ganesh ganga george gill girija gladys grace gul gulab guru hari harry huma irani isaac ivan
    jai jaspal jeevan john jose joy jyoti kalyan kamal kanta karuna kaveri kiran krishna
    kumud lakshmi lal lata lily linda lobo mala mani manu mary maya mercy michael
    mirza mistry modi moti nanda nisha nitya om paul pereira peter pinky pooja prem puja puri
    rai raj raja rajni rakshit ram rana rani rao rashi rebeca reddy resham rita rodrigues rose roy
    ruby sagar samuel sandhya sanskriti santa sara sarah saraswati sarma sen shanti sharda shiv
    shiva shree shubh simon sita sona sonu stella stephen subash sunny susan taj tamang tara
    teja tina tiwari usha uttam vijay vijaya vikas wilson xavier zaid
    """.split()
)

DEVANAGARI_NAMES = frozenset(
    """
    अंकित अंजलि अजय अनिता अनिल अनीता अभिषेक अमित अर्चना अर्जुन अली अशोक आरती आरव कमला कविता किरण
    कुमार कुमारी कौर खान गणेश गीता गुप्ता गोपाल चौधरी चौहान जगदीश जोशी ज्योति ठाकुर तिवारी
    त्रिपाठी दिनेश दिलीप दीपक दुबे देवी देशमुख नरेश नीता नीलम नेहा पंकज पटेल पवन पांडे पाटिल पाठक
    पूजा पूनम प्रकाश प्रदीप प्रमोद प्रियंका प्रिया प्रीति फातिमा बबीता बेगम भारती मंजू मनीष मनोज
    महेश मिश्रा मीना मीरा मुकेश मेहता मोहन मोहम्मद यादव रमेश रवि राकेश राजू राजेश राधा राम राहुल
    रीता रेखा लक्ष्मी ललिता वर्मा विकास विजय विनोद शर्मा शांति शिंदे शुक्ला श्याम संगीता संजय
    संतोष सरिता सविता सावित्री सिंह सीता सीमा सुधा सुनीता सुनील सुमन सुरेश सुशीला हरीश
    """.split()
)

# After a name, these show it belongs to a place, business, temple or festival.
NOT_A_PERSON_AFTER = frozenset(
    """
    airport automobiles bank bazaar bhandar bhavan bhawan caterers chaturthi chowk circle clinic
    college colony cooperative court dairy electricals electronics enterprises express expressway
    fashion foundation garden garments ghat ghee group hall hospital hotel hotels industries
    institute jayanti jewellers jewels junction lake layout limited ltd mahal mall mandir marg
    market masala medical mill mills mobiles motors nagar opticals palace park path pharma
    pharmacy pickles pooja prakashan puja pur pustakalaya pvt rail railway restaurant river road
    sagar sarees sarovar school society stadium station steel store stores street supermarket
    sweets temple textiles theatre tower towers traders trading trust university vidyalaya vihar
    yojana
    """.split()
)

# Hinglish, English and Hindi words the language model mistakes for names.
NOT_NAMES = frozenset(
    """
    aadhaar aadhar aaj aana aap aapka aapke aapki aaya aaye aayega aayi ab abhi accha acha achha
    agar aisa aise and apka apna apne apni are arey atm aur aya baad baat bana banana banao banaye
    band bank bas bata bataiye batana batao bataya beta beti bhai bhar bharna bharni bhej bheja
    bheje bhejna bhejne bhejo bhi bhool bilkul bimaar block bol bola bole bolna bolo bolta bolte
    bot buddy but bye card chahie chahiye chal chala chalo chhutti cod code complaint customer cvv
    dal dala de dear dedo dekh dekha dekho dena dene dijiye dikha din diya diye do dobara docker
    dono dost driver emi error fail fees file for form from galat gaya gaye gayi ghar gst hai hain
    hello help hi hisab ho hoga hogi hoon hota hu hua hue hui hum hun id ifsc in invoice is iska
    iske iski isko issue itna jab jaise jaldi jana jao jata jo json ka kab kahan kahin kaisa kaise
    kal kam kar karke karna karne karni karo karta karte karu karun karunga ke ki kisi kisko kitna
    kitne ko koi kripya kuch kya kyc kyu kyun lag laga lagao le lekin lena lene likh likha likhna
    likho liya liye lo log login madam mail main maine mast mat me mein mera mere meri message
    meter mil mila mile milega mili mobile mujhe mujhse mummy naam nahi nahin nai namaste name
    naya nhi no nomor not note number of ok or order otp pahle paisa paise pan papa par parcel
    pata pe pehle phir phone pin please pls plz pnr poochho poora portal pura raha rahe rahi rakh
    rakhna rakho refund regards rent report retry roz ruk saath sab sabse sahi sakta sakte sakti
    samay sath se send shaam shayad shukriya si sir sirf sms sorry status subah subject tab tak
    team tha thank thanks the theek thi thoda ticket time to toh tu tum tumhara unka unko update
    upi uska uske uski usko utr vapas vo wala wale wali wapas whatsapp wo woh ya yaar yah ye yeh
    yes zaroor zyada आधार और का की कृपया के को नंबर नमस्ते नाम पर पैन फोन बोल मुझे में मेरा मेरी
    मेरे मैं रहा रही से हूँ है हैं
    """.split()
)
