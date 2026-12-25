"""Word lists for finding Indian names, which English language models often miss."""

# First names and surnames that are rarely ordinary words, so any letter case counts.
NAMES = frozenset(
    """
    aadil aadya aafreen aakash aaliyah aarav aarohi aarti aashish aayush abbas abdul abdullah abdur
    abel abhay abhijeet abhijit abhilash abhinav abhishek abida abinaya abraham acharjee achary
    acharya achyut adarsh adhikary adhiraj adiga adil aditi aditya adnan adsule advait advaith
    afreen afroz aftab afzal agarwal agashe aggarwal agnihotri ahalya ahana ahir ahire ahlawat
    ahluwalia ahmad ahmed ahmedi ahuja aibor aien aishwarya aiyar ajay ajeet ajinkya ajit ajith
    akanksha akash akhil akhila akhilesh akhouri akhtar akolkar akram akshara akshata akshay akshaya
    alam alia alisha alka alok aloysius alphonse amandeep amarjeet amarnath ambedkar ambekar ambika
    ambrose ameen ameena ameya amina amisha amit amita amitabh amjad ammini amol amoli amonkar
    amrita amritpal amruta amrutha anagha anahita anamika anandi ananthakrishnan ananya anas anasuya
    anbarasan anbu anchan aneesh angad angami anika aniket anil anindita anirban anirudh anirudha
    anisha anita anitha anjali anjana anju anjum ankit ankita ankur anmol annamma annapurna anoop
    ansari ansh anshul ansuya antonio antony anuj anup anupam anupama anuradha anurag anushka anvi
    anwar anwesha apala apang aparna apeksha apoorva apte apurva aradhana aranha aravind aravinda
    aravindan archana arif arindam arjun armaan arnab arockia arora arpit arpita arpitha arshad
    arshdeep arshi arti arul arulmozhi arumugam aruna arunachalam arundhati arunima arushi arvind
    arvinder aryan asghar asharani ashish ashok ashraf ashutosh ashwin ashwini asif asim aslam asma
    asmita aswathy aswin atharv atharva athawale athira athreya atif attar atul avantika avinash
    avinder avni awasthi awhad ayaan ayesha ayush ayushi ayushman ayyangar ayyappan ayyar azad azeem
    azhar azmi baban babita babu babulal baburao bachchan badami badoni bagade bagchi bagul bahadur
    bahuguna baidya baig baiju bairagi bairwa baisya bajaj bakhshi bakshi bala balaji balakrishnan
    balamurugan balasubramanian baldev baliga baljeet baljit balram balwant balwinder banani
    bandekar bandopadhyay banerjee banerji banik bano bansal banwari bapat baral barla barman
    barnabas barua baruah barve basak basanti basavaraj basheer bashir baskaran basu basudeb
    basumatary batra bawa beena beenu begum behera belliappa bendangla benedict berwa besra
    bezbaruah bhadoria bhaduri bhagat bhagwan bhagwati bhakta bhalerao bhalla bhambri bhandari
    bhangale bhanu bhanumathi bharadwaj bharali bharath bharathi bhardwaj bhargav bhargava bhargavi
    bharti bharucha bhasin bhaskar bhaskara bhaskaran bhat bhati bhatia bhatnagar bhatt
    bhattacharjee bhattacharya bhattacharyya bhattarai bhavana bhavani bhavesh bhavna bhavsar bhavya
    bhide bhil bhima bhimrao bhinder bhise bhoi bhoir bholanath bhosale bhosle bhowmick bhowmik
    bhujbal bhumij bhumika bhunia bhupen bhupender bhupesh bhupinder bhushan bhutani bhutia bhuvan
    bhuvana bhuvaneshwari bhuyan bibi bijoy biju bikash bilal bimal bindu binoy bipasha bipin bipul
    biradar birdi biren birendra birju birsa bishal bishnoi bishnu bisht bishwajit bisoi bisoyi
    biswajit biswanath biswas blessy boopathi boparai borah borgohain borkar boro borthakur boruah
    bose brahmbhatt brar brijesh brijmohan brinda britto budhiraja budhram bunty burhan burman byju
    cariappa chacko chadha chahal chaitali chakraborty chakrapani chakravarthy chakravarty chaliha
    chandana chandel chandok chandrakala chandrakant chandramohan chandran chandrasekhar
    chandrashekar chandrashekhar chandratre chandresh chandrika chandu chandy changkija charan
    charanjit charulata chatterjee chaturvedi chaudhari chaudhary chaudhuri chauhan chaurasia chavan
    chavda cheema chellamma chellappa cherian chettiar chettiyar chettri chhavi chhaya chhetri
    chidambaram chinmay chinnamma chinnappa chinnasamy chinoy chintu chirag chirayu chitnis chitra
    chitralekha chitrangada chitre chopra choudhary choudhury chouhan chowdhury chutia cleetus
    coutinho cyril dabholkar dabral dadasaheb dalip daljit dalvi damayanti damini damodar dandekar
    dange danial danish daniyal darpan darshan darshana daruwala dasari dasgupta dastur datta
    dattatray dattatreya dayal dayanand debabrata debashish debasis debbarma debjani debnath
    debojyoti debolina deeksha deepa deepak deepali deepankar deepika deepthi deepti deka delna
    deokar deol deora desai deshmukh deshpande desmond desouza deuri devadiga devaki devanand
    devansh devarajan devendra devgan devgun devika devnani devraj devyani dhanalakshmi dhananjay
    dhanashree dhankhar dhanraj dhanush dhanya dharini dharmadhikari dharmendra dharmesh dhawan
    dheeraj dhillon dhingra dhiraj dhole dhoot dhriti dhruv dhruva dhumal dhwani digvijay diksha
    dikshit dikshitar dilbagh dilip dilshad dinakaran dinesh dinkar dipak dipankar dipika divakar
    divij divya divyanka divyansh divyanshu diwakar dixit dogra doley dolma doma dorabjee dorai
    doraiswamy dorjee doshi draupadi dsilva dsouza dube dubey dugar duggal dukhiram dulari duraisamy
    durgesh dushyant dutta dwivedi easwaran easwari ebin edappadi ekanath eknath ekta elangbam
    elango emmanuel esha eshan eshwar eswaran evelyn ezhil fahad faisal faiza faizah faizal faizan
    faleiro falguni farah faraz fardeen fareed farhan farida farooq farzana fatema fathima fatima
    febin fernandes fernando feroz firdaus firoz fiza furtado gadgil gadkari gaekwad gagan gagandeep
    gahlot gaikwad gajanan gajendra gajjar galande gambhir ganapathy gandhe gandhi ganesan ganeshan
    gangadhar ganguly garg gargi garima gaurav gauri gautam gautami gautham gavai gavaskar gavit
    gayathri gayatri gayen geeta geetanjali geetha geeti geetika ghanshyam ghatak ghodke ghorpade
    ghose ghosh ghoshal girdhari giridhar girish gitanjali gitika godbole godse goel gogoi gohain
    gokhale gokul golwalkar gomathi gomes gomez gonsalves gopal gopalakrishnan gopi gopika gopinath
    gopinathan gosain goswami goud gounder gouri govardhan govind govindan govindaraj govindasamy
    gowda gowri goyal grewal grover guha guharoy gulati gulshan gulzar gupta gurbachan gurdeep
    gurdial gurinder gurjar gurjeet gurleen gurmeet gurmukh gurnam gurpreet gursharan gursimran
    gurung guruprasad gurvinder gyatso habib hafeez haider haldar hameed hamid handique hanif hansda
    hansdak hansraj haokip harbans harbhajan harchand hardeep hardik haresh haridas hariharan harika
    harikrishnan harikumar harilal harinder harini harish harjeet harjit harman harmeet harnam
    haroon harpreet harsha harshad harshada harshal harshavardhan harshika harshit harshita
    harshitha harshvardhan harshvardhini hasan haseena hasina hasnain hassan hassina hazarika hebbar
    heena hegde hema hemalatha hemangi hemant hemanth hembram hemlata hemrom hetal hetvi hima himani
    himanshu hingorani hiral hiralal hirok hitesh hmar hmingthanga hooda hoshiar hridya hrithik huda
    humayun husain hussain hussein hyder ibomcha ibrahim idris ilango ilyas imnatemsu imran imtiaz
    inamdar inayat inderjit indira indrajit indrani indu indulkar indumathi ipsita iqbal iqra irfan
    irom irshad isha ishaan ishan ishani ishika ishita ishrat ishwar ismail iyengar iyenger iyer
    jacob jadhav jagadeesh jagadish jagan jaganathan jagannath jagannathan jagdeep jagdish jaggi
    jagjit jagmohan jagruti jagtap jahangir jahnavi jaideep jaidka jain jaiswal jakhar jamal jamatia
    jambhulkar jamir jamsetji jamwal janaki janardan janardhan jangid jangra janorkar jariwala
    jarnail jaskaran jaskirat jasleen jasmeet jaspreet jasvinder jaswant jaswinder jatav jatin
    jatinder javed jaya jayachandran jayakumar jayalakshmi jayalalitha jayant jayanta jayanthi
    jayanti jayaprakash jayaram jayaraman jayashree jayasuriya jaydeep jayesh jaywant jeetendra
    jeevitha jena jennifer jerin jesudas jethmalani jethwa jha jhala jhanvi jhunjhunwala jibin
    jignesh jijo jincy jinnah jitender jitendra jithin jobanpreet jobin joginder joglekar johnson
    jomon joseph joshi joshua joydeep juneja jyothi jyothilakshmi jyotika jyotirmayee jyotirmoy
    jyotsna kabir kabita kachari kachhap kadam kader kadian kailas kailash kajal kakati kakkar
    kakoli kakoti kalaivani kalavathi kaldate kalita kaliyaperumal kalpana kalpesh kalra kalyani
    kamala kamalakar kamalesh kamaljeet kamalpreet kamaraj kamat kamath kamble kamboj kamei kamini
    kamla kamlesh kamleshwar kamya kanchana kandasamy kanhaiya kanika kanimozhi kanishk kanishka
    kanitkar kannan kanojia kansal kanungo kapadia kapil kapoor kapse karan karandikar karanth
    kareem karim karishma karkera karmakar karnad karnail karnik karnika karpagam karthick karthik
    karthika karthikeyan kartik kartikeya karunakaran karunanidhi kasana kashyap kasturi kataria
    kathuria katoch katyal kaul kaur kaushal kaushik kavin kavita kavitha kaviya kavya kazi kedar
    kedia keerthana keerthi kelkar kerketta keshav keswani ketaki ketan ketkar ketul kewal khadija
    khalid khandekar khandelwal khanduri khanna khanolkar kharat khare kharkongor khatri khemka
    khetan khongwir khosla khote khound khurana khushboo khushbu kidwai kikon kindo kinikar kipgen
    kiranmayi kirthana kirti kiruthika kishan kishor kishore kishori kisku koel kohli koirala kokila
    kolhe komal konar kondal konwar konyak korada kosambi koteswara kothari kotian kotwal koushik
    krishan krishnakumar krishnamoorthy krishnamurthy krishnan krishnappa krishnaswamy krishnaveni
    kriti kritika krupa kshatriya kshirsagar kshitij kshitiz kujur kulbir kuldeep kulkarni
    kulshreshtha kulsum kulwant kumar kumaran kumaraswamy kumari kumawat kumbhar kumudini kunal
    kundu kunjal kunjamma kuriakose kurian kurien kurmi kurup kushal kushwah kushwaha kusuma kuttan
    kutty lahiri lakhan lakhani lakhotia lakhwinder lakra lakshay lakshman lakshmanan lakshmikant
    lakshmipathi lalan lalbiakzuala lalduhawma lalit lalita lalitha lallan lalramnghaka lalremruata
    lalrinpuii laltanpuii lalthanmawia laltu lalwani lamichhane langthasa lankesh latha lathika
    lavanya laxman laxmi laxmikant leela leena leo lepcha likhith likhitha limaye limboo lipika
    lipsa lobsang lodha lohia loitongbam lokanath lokesh lokhande lokhandwala longkumer lopamudra
    lotlikar luthra lyngdoh machado madaan madan madhav madhava madhavan madhavi madhok madhu
    madhukar madhulika madhumita madhuparna madhura madhuri madhusudan madhuvanti mahadevan mahajan
    mahalakshmi mahale mahalingam mahanand mahant mahanta mahapatra mahapatro maharana mahato
    mahavir mahboob maheen mahendra mahendran mahesh maheshwari mahima mahmood mahtani mahto mahua
    maiti maitra maitreyi maity majumdar majumder makhija makwana malakar malathi malavika malhan
    malhar malhotra malik malini mallika mallikarjun malviya mamata mamta manan manas manasa manasi
    mandakini mandar mandavia mandeep mandira mangesh mangeshkar manikandan manimala manimekalai
    maninder manish manisha manivannan manjari manjeet manjiri manjit manjrekar manju manjula
    manjunath manjusha mankad mankotia manohar manoharan manohari manoj manorama manoranjan manpreet
    mansi mansoor mansukh manvendra manvi marak marandi marathe marbaniang maria mariam mariamma
    marimuthu mariyam marwah marwaha mascarenhas masood masuma mathai mathew mathews mathur
    matondkar maulik maurya mavani mayank mayawati mayilsamy mayur mayuri mayurika mazumdar md medhi
    meena meenakshi meenal meera megha meghana meghna meghwal mehak mehboob meher mehnaz mehra
    mehrishi mehrotra mehta mehul melwin mendonca menezes menon merchant merin mhaske mhatre mihir
    milan milind minakshi minal minocha minz miraj mirchandani mirdha mishra misra mistri mitali
    mithila mithilesh mithun mitra mittal mohammad mohammed mohan mohana mohandas mohanlal mohanraj
    mohanty mohapatra mohapatro mohd mohini mohit mohsin moin moinuddin mokashi momin monalisa
    mondal moni monika monish monisha monojit moolchandani motwani moushumi mousumi mridul mridula
    mrinal mrinalini mrunal mrunalini mubarak mubeen muchhal mudaliar mudassar mudgal mudit muhammad
    muhammed muivah mukerjee mukesh mukherjee mukhopadhyay muktabai mukul mukund mukunda mullick
    mumtaj mumtaz munda mundhra munira munish munjal munna murali muralidharan murmu murthy murugan
    murugappan murugesan mustafa muthiah muthu muthukumar muthuraman muthusamy muthuswamy muzaffar
    naaz nabanita nabeel nachiappan nadaf nadar nadeem nadia nadkarni nafees nafisa nagalakshmi
    nagamani nagappa nagaraj nagarajan nagaraju nagarkar nagendra nagi nagma nagpal nahata naidu
    naik nainwal nair nalawade nalini nambiar namboodiri namboothiri nambudiri namdev namita namrata
    nanak nanavati nandakumar nandal nandan nandhini nandini nandita nandkishore nandlal nandu nandy
    naorem naoroji narang narasimha narasimhan narasimhulu narayan narayana narayanan narayanaswamy
    narendra naresh nargis nariman narinder narottam narsimha narula narzary naseem nasima nasir
    nasreen nasrin natarajan natasha natekar natesan natwar naushad nautiyal navale navdeep naveen
    navin navjot navneet navneeth navya nawaz nayak nayana nayar nayyar nazareth nazia nazneen
    nazreen neelakantan neelam neelesh neelima neelkanth neena neeraj neerja neeru neeta neethu
    neetu negi neha nehal neharika nemi neog nethra ngaithem nidhi nigam niharika nikam nikhat
    nikhil nikhila nikita nikunj nilakshi nilanjan nilanjana nilesh nilima nilofer nimbalkar nimisha
    nimmi ningthoujam niranjan nirav nirbhay nirmal nirmala nirupama nisar nishad nishant nishikant
    nishita nishtha nitesh nithin nithya nitika nitin nitish nivedha nivedita nivetha nongkynrih
    nongrum noor noorjahan noorul norbu noronha nupur nusrat oberoi ojha okram omkar omprakash
    oommen oraon osman oviya oza paban pacheco padhi padhy padma padmaja padmanabha padmanabhan
    padmaraj padmavathi padmini pagare pahwa painuly paite palak palani palaniappan palanisamy
    palekar palit paliwal palkar pallab pallavi panchal panda pandey pandian pandit pandurang pandya
    panicker panigrahi panikkar pankaj panneerselvam pansare parameshwar paramita paramjeet paramjit
    paranjape paranjpe paranjpye paraste parekh paresh parida paridhi parihar parikh parinita
    pariyerum parmar parminder parnika parrikar parthasarathy parthiban parthiv parul parvathi
    parvati parveen parvez parvin pasha pasricha paswan patankar patel pathak pathan pathania
    patidar patil patkar patnaik patowary patra pattanaik pattnaik patwardhan paulson pavan pavani
    pavithra pavithran pawan pawar payal pednekar peerzada pema pendharkar pendse pendurkar
    periyasamy perumal pestonjee phadke phadnis phalke phogat phoolan phoolmati phoolwati phukan
    phukon phulmati phulwanti phuntsog pichai pillai pillay pinto piyali piyush pocker poddar
    ponnappa ponnusamy poojary poojitha poonam poonawalla poornima poorvi potdar poulomi powar
    prabhakar prabhakaran prabhat prabhavathi prabhu prabhudesai prabir prabodh prachi pradeep
    pradeepa pradhaan pradhan pradip pradnya pradyot pradyumna prafulla pragya prahlad prajakta
    prajapat prajapati prajwal prakash prakruti pramanik pramila pramod pranab pranali pranati
    pranav pranay pranita pranjal pranjali pranoy prapti prasad prasanna prasanth prasenjeet
    prasenjit prashant prashanth prasun pratap prateek prathibha pratibha pratik pratiksha pratima
    pratyush praveen praveena pravin pravina preetam preetha preethi preeti preeto premchand prerna
    pritam prithvi prithviraj priti pritika priya priyadarshini priyam priyamvada priyank priyanka
    priyansh priyanshu proma prosenjit pulkit punam puneet puneeth punit purabi purkait purkayastha
    purnendu purnima purohit purushottam purvi pushpalata pushpendra puthenpurackal puthran qasim
    quraishi qureshi rabade rabha rabindra rachana rachna radha radhakrishnan radhamani radheshyam
    radhey radhika rafi rafiq raghav raghavan raghavendra raghu raghubir raghunandan raghunath
    raghuram raghuvanshi raghuvir raheela raheem rahim rahima rahman rahul raikar raina raisa
    raizada rajagopal rajalakshmi rajalaxmi rajamma rajan rajani rajanikanth rajaram rajaraman
    rajasekar rajasekhar rajashree rajat rajbhar rajbir rajbongshi rajdeep rajeev rajendra rajendran
    rajesh rajeshwar rajeshwari rajeswar rajeswari rajguru rajinder rajini rajiv rajkhowa rajkumar
    rajkumari rajlakshmi rajnath rajnish rajpal rajput rajsekhar rajshree raju rajveer rajwar
    rajwinder rakesh rakhee rakhi rakshita rakshith ramachandran ramadevi ramakant ramakrishna
    ramakrishnan ramalingam raman ramana ramanand ramanathan ramani ramanuj ramanujam ramaswamy
    ramavtar rambabu ramdas ramdev rameez ramesh rameshwar ramila ramkumar ramlal ramnath ramnik
    rampal ramprasad ramrao ramratan ramsingh ramswaroop ramteke ramya ranade ranajit ranbir randeep
    randhawa randhir ranganathan ranganayaki rangarajan rangaswamy rangnath rangnekar ranjan ranjana
    ranjeet ranjit ranjith ranka ranveer rasheed rashid rashida rashmi rashmika rasika rastogi rathi
    rathna rathnam rathod rathore rathva ratnakar raut raval ravali ravat raveena ravi ravikumar
    ravinder ravindra ravindran raviraj ravisankar ravishankar ravneet rawal rawat raza razak razia
    reang reba rebello reddy reecha reena reeta rege rehan rehana rehman rehmat rekha remya renjith
    renu renuga renuka reshma reshmi revankar revathi revathy ribhu riddhi ridhi ridhima rifat rihan
    rijiju rijul rimjhim rimpa rinchen rinku rishabh rishi rishika ritam ritesh rithika ritika ritu
    rituparna ritvik riya riyas riyaz rizwan rizwana robin rodrigo rohan rohini rohinton rohit
    rohitash rohith romila ronak rongmei roopa roshan roshni roychoudhury roychowdhury rozario rubab
    rubaiya rubina rucha ruchi ruchika rudra rudraksh rudransh ruhi rukaiya rukhsana rukhsar rukmani
    rukmini ruksana runa rungta rupa rupali rupam rupesh rupinder ruqaiya rustom rutuja saba sabari
    sabharwal sabina sabir sabitha sabnis sabyasachi sachan sachdev sachdeva sachin sadaf sadana
    sadashiv sadhana sadiq saee safiya saha sahai sahani sahil sahni sahoo sahu saif saikia sailo
    saini saira sajal sajan sajeev sajid sajida sakshi sakthivel saleem salgaonkar salil salim salma
    salman saloni salunkhe salvi samaddar samaira samal samant samanta samarth sambhaji sameeksha
    sameena sameer samiksha samina samir sampat sampath samrat samridhi samuelson sanaya sanchita
    sandeep sandhanam sandhu sandip sangeeta sangeetha sangita sangle sangma sangram sangwan sanika
    sanjana sanjay sanjeev sanjib sanjiv sanjoy sanjukta sankar sanket santanu santha santhanam
    santhi santhosh santosh santosha santoshi sanya sanyal saparna sapna saraf sarala saran saraogi
    saraswathi saravana saravanan sardar sardesai sardul sareen sarfaraz sarfraz sargun sarika sarin
    sarita saritha sarkar sarkhel sarla sarnaik saroj saroja sarojini sartaj sarvesh sashi sashikala
    sasikala sasikumar satam satbir sathe satheesh sathish sathya satinder satish satnam satpal
    satpathy satpute satwik satyabhama satyajit satyam satyanarayana satyaprakash satyavati
    satyendra saumya saurabh saurav savio savita savitha savitri savitribai sawant sawhney saxena
    sayali sayan sayantan sayantani sayeed sayyed seema seetha seethalakshmi sehgal sehrawat
    selvakumar selvakumari selvam selvaraj selvaraju selvi senapati sengar sengupta senthil
    senthilkumar sequeira seth sethi sethuraman shabana shabbir shabir shabnam shafiq shah shahbaz
    shahid shahida shahnawaz shahnaz shahrukh shaikh shaila shailaja shailendra shailesh shaista
    shakeel shakila shakuntala shalini shalu shambhavi shambhu shamika shamim shamsher shamsuddin
    shanaya shankar shankaran shanker shanmugam shanmugasundaram shanmukh shantabai shantanu sharad
    sharada sharanya sharath sharma sharmila sharmistha sharvari shashank shashi shashikant shashwat
    shastri shatrughan sheela sheetal shefali shejwal shekhar shekhawat shelar shembekar shenoy
    sherawat sherin sherpa shetty shetye shibu shijo shiju shikha shilpa shilpi shinde shinjini
    shireen shireesha shirin shirish shirke shirodkar shivaji shivakumar shivam shivangi shivani
    shivanna shivansh shivdasani shivendra shivlal shivprasad shivraj shoaib shobana shobha shobhana
    shobhit shokeen shome shovan shrabani shraddha shravan shravani shreeya shrestha shreya
    shreyansh shreyas shridevi shridhar shrikant shrikrishna shrimali shrinidhi shrinivas shrishti
    shrivastava shriya shroff shruthi shruti shubhada shubham shubhangi shubhra shukla shweta shyam
    shyamal shyamala shyamlal shyamsundar shylaja sibi siddaramaiah siddhant siddharth siddhartha
    siddhi siddiqa siddique siddiqui sidharth sidhu sijo sikarwar sikdar silswal simran simranjeet
    sinari singh singhal singhania sinha sini sirisha sirkar sisodia sitanshu sitaram siva sivakumar
    sivaprasad sivaraman sivaranjani sivasankar sivaswamy smita smitesh smitha smriti sneha snehal
    snigdha sobha sobhan sodhi sogani sohail soham sohini sohrab solanki soman somasundaram somesh
    somnath sonal sonali sonam sonawane soni sonia sonika sonkar sonowal sorabjee sorabji soren
    soreng soumen soumitra soumya soumyadeep soundararajan soundarya sourav souza sowmya sreedevi
    sreedhar sreeja sreejith sreekanth sreekumar sreelakshmi sreelatha sreenivasan sreeraj sreeram
    sreevidya sridevi sridhar srijan srijit srikant srikanth srinath srinidhi srinivas srinivasa
    srinivasan srinivasulu sripriya sriram sriramulu srivalli srivastava srivatsan srushti stalin
    stephan stuti subasini subbaiah subbarao subbu subbulakshmi subhadra subhajit subhankar subhas
    subhash subhashini subhasish subhasree subhra subodh subramani subramaniam subramanian
    subramanyam subrat subrata suchandra sucheta suchismita suchitra sudarsan sudarshan sudeep
    sudesh sudha sudhakar sudhanshu sudheer sudhir sudip sudipta sugandha sugumar suhail suhana
    suhas suhasini sujan sujata sujatha sujay sujit sujoy sukanya sukhbir sukhdeep sukhdev
    sukhjinder sukhmani sukhpreet sukhvinder sukhwinder sukriti sukumar sulaiman sule sulekha
    sulochana sultana suman sumana sumanth sumantra sumathi sumedha sumeet sumeru sumit sumitha
    sumitra sumona sunaina sunanda sundar sundaram sundararaman sundaresan sundaresh sundari sundeep
    sunder suneel suneet suneeta suneetha sunetra sunil sunita sunitha suniti suparna supriya
    supriyo suraiya suraj surajit surana suranjana surbhi surekha surender surendra surendran suresh
    suresha surinder surjeet surjit surjo surve surya suryakant suryavanshi suryawanshi sushant
    sushanta sushil sushila sushma sushmita sushmitha sushobhan susmita suthar suvarna suvendu
    swagata swain swami swaminath swaminathan swapan swapna swapnil swarna swarnalatha swaroop
    swarup swastika swathi swati swetha syed tabassum tabrez taher tahiliani tahir tajinder talib
    talpade talukdar talwar tamal tamanna tambat tambe tamilselvan tamilselvi tamizh tanaji tandel
    tandon taneja tanisha tanishq tanmay tannistha tanuja tanushree tanusree tanveer tanvi tanya
    tapadia tapan tapasya tapati tarafdar tarak taran taranjeet taranjit tarannum tariq tarun tashi
    tasneem taufiq tauseef tayade tejal tejas tejashree tejashwini tejasvi tejaswini tejinder
    tendulkar tenzin thackeray thakare thakkar thakker thakor thakre thakur thamarai thampi thangam
    thangaraj thangavel thangjam thanuja thapa tharakan tharoor thatte thejaswini thekkekara
    thenmozhi thevar thiagarajan thingbaijam thirumalai thirunavukkarasu thiyagarajan thokchom
    thomas thomre thomson thorat thosar thoudam thulasi tidke tikku tilekar timmappa tirkey tiwary
    tomar toppo toshniwal totla trehan trilochan triloki tripathi tripathy tripti trisha trishna
    trivedi trupti tsering tshering tukaram tulika tulsidas tupe turakhia tushar tuteja tyagi uday
    udayan udhayakumar uikey ujjwal ujjwala ulhas uma umakant umar umashankar umesh uniyal unnati
    unnikrishnan upadhyay upadhyaya upasana upasna upendra upreti urmila urvashi urvi ushaben
    usharani usman utkarsh utkarsha utkhede utpal uttara vachhani vadakkan vadera vadivel vaghela
    vaibhav vaibhavi vaidehi vaidya vaidyanathan vaiphei vaish vaishali vaishnav vaishnavi vajpayee
    valecha vallabh valli valmiki valsala vamsi vanaja vandana vandita vani vanitha vanjara vanzara
    varadarajan varadkar varalakshmi vardhan varghese varghis varinder varkey varma varsha vartak
    varun vasant vasanth vasantha vasanthan vasanthi vasava vasudev vasudevan vasudha vasuki
    vasundhara vaswani vedant vedanta vedantam vedavathi vedika veena veera veerabhadra veerappan
    veerendra veeresh velayudhan velmurugan velu vengsarkar vengurlekar venkat venkata venkataraman
    venkataramana venkatasubramanian venkatesan venkatesh venkateshwara venkateswarlu venkatraman
    venkatramana vennila venugopal verghese verma vetrivel vibha vichare vidhi vidhya vidya
    vidyasagar vidyut vignesh vihaan vijayakumar vijayalakshmi vijayalaxmi vijayan vijayanand
    vijayaraghavan vijaykumar vijayvargiya vijender vijeta vikas vikash vikram vikrama vikrant
    vilasini vimal vimala vinay vinaya vinayagam vinayak vinayaka vineet vineeta vineeth vineetha
    vinita vinitha vinod vinoth vipasha vipin viplav vipul viraj virender virendra virk vishaka
    vishakha vishal vishnu vishwa vishwajeet vishwajit vishwakarma vishwanadh vishwanath
    vishwanathan vishwas viswanathan vithal vitthal vivaan vivek vivekananda vohra vora vrinda
    vrushali vyas vyshnavi wadhwa wagh waghela waghmare waghmode wahid walavalkar walia wangchuk
    wangdi wankhede warjri warrier warsi waseem wasif wasim wasima wazir xaxa yadav yadhav
    yadhuvanshi yadunandan yakub yamini yamuna yaseen yash yashasvi yashaswini yashika yashoda
    yashodhara yashpal yashvi yashwant yasin yasmeen yasmin yengkhom yeptho yeshi yewale yogendra
    yogesh yogeshwari yogita yousuf yumnam yunus yusra yusuf yuvaraj yuvraj zacharia zachariah zafar
    zaheer zaheera zahid zahir zahira zahra zaina zainab zaira zakia zakir zareen zarina zarine zeba
    zeenat zeenath zeeshan zeliang zende zimik zishan zohaib zoheb zohra zomuana zoramthanga
    zothansanga zoya zubair zubeda zubeida zubin zulekha zulfikar zulfiqar zutshi
    """.split()
)

# Names that are also words, places, gods or brands: count only with a capital letter or
# next to another name.
CAPITALIZED_NAMES = frozenset(
    """
    aastha adam adhikari aisha akbar alan albert alexander ali alice aman amar amir amrit amy anand
    anant angela ankush anna anne annu anthony anu ao appu arpan arthur arun arya asha asher badal
    bai bandana bandi barik barkha basil basudev bedi ben benjamin bharat bharati bhim bhola bina
    bosco brahma brian bruce cama carlos carol chaitanya chakma chanda chandan chandni chandra
    charles charu chawla chloe christopher clement cletus cyrus dalal daniel dar darji das david
    daya deb deep dennis dev devi dhar dhara dharam dharma diana dimple diwan dominic donald dorothy
    durga dutt edward edwin elias eliza elizabeth ella emily emma eric ethan evan faiz felix francis
    frank fred ganesh ganga garde gary gavin george gera gill girija gladys grace gul gulab gunjan
    guru halima hamsa hannah hari harry helen henry hina horo hota hugo huma ian irani irene isaac
    ivan jack jagat jai jalan james jane jasmin jasmine jason jaspal jean jeena jeevan jeff jerry
    jessica jiban jim jindal jivan joan joel john jonathan jose joy juan jude juhi julia julie jyoti
    kale kalyan kamal kanak kanta karen karuna karve kate kaveri kelly kevin khan kher khushi kiran
    kohl koli krishna kumud kusum lakshmi lal lamba lata laura leah lele leon liam likhar lily linda
    lisa lobo lucas lucy luke mahadev mala malay malti mandal mangal mangala mani mannat manu
    margaret marie mario martha martin mary masih matthew maya megan mercy mia michael miguel mike
    mir mirza misal mistry modi moti mukta munni munshi musa muskan nahar nain naina naman nancy
    nanda nath nathan neil nelson nene netra nicholas nick nisha nitya noah noel nora ojas oliver
    olivia om oscar pai pal pamela pappu parag patricia patrick paul pereira peri peter philip pinky
    pius pooja pragati prakriti prem puja pujari puri pushkar pushpa rachel rai raj raja raje rajni
    rakshit ram rana rane rani rao rashi ratan ratna rebeca rebecca resham richard rita robert
    rodrigues roger ronald roque rose roy royston ruben ruby rupal ruth ryan sagar sagarika sahay
    saheb sahib salve sam samar samuel sandhya sandra sankalp sanskriti santa sara sarah saraswati
    sarma scott sean sebastian sen shanti sharda sharon shaun sheikh sheldon shiv shiva shree shubh
    simon sindhu sita sofia sona sonu sophia sophie stella stephen steve steven subash sue suhani
    sunny susan susanna swara taj tamang tapas tara tate teja teli teresa theresa tilak tim tina
    tiwari tom tony trevor trilok tuli tulsi umang usha uttam vaani vakil valerie vaz victor
    victoria vijay vijaya vilas vincent vira virat vishesh vivian walter wani wendy william wilson
    xavier zaid zara zia zoe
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
    admin agar aisa aise all and apka apna apne apni applicant are arey atm aunty aur aya baad baat
    bana banana banao banaye band bank bas bata bataiye batana batao bataya beta beti bhai bhaiya
    bhar bharna bharni bhej bheja bheje bhejna bhejne bhejo bhi bhool bilkul bimaar block bol bola
    bole bolna bolo bolta bolte bot bua buddy but bye card chacha chachi chahie chahiye chal chala
    chalo chhutti cod code colleague colleagues complaint customer cvv dada dadi dal dala de dear
    dedo dekh dekha dekho dena dene didi dijiye dikha din diya diye do dobara docker dono dost
    driver emi error everyone fail fees file folks for form from galat gaya gaye gayi ghar gst
    guruji guys hai hain hello help hi hiring hisab ho hoga hogi hoon hota hr hu hua hue hui hum hun
    id ifsc in invoice is iska iske iski isko issue itna jab jaise jaldi jana jao jata jo json ka
    kab kahan kahin kaisa kaise kal kam kar karke karna karne karni karo karta karte karu karun
    karunga ke ki kisi kisko kitna kitne ko koi kripya kuch kya kyc kyu kyun lag laga lagao le lekin
    lena lene likh likha likhna likho liya liye lo log login madam mail main maine mama mami manager
    mast mat mataji mausi me mein mera mere meri message meter mil mila mile milega mili mobile
    mujhe mujhse mummy naam nahi nahin nai namaste name nana nani naya nhi no nomor not note number
    of ok or order otp pahle paisa paise pan pandas papa par parcel pata pe pehle phir phone pin
    pitaji please pls plz pnr poochho poora portal pura raha rahe rahi rakh rakhna rakho recipient
    refund regards rent report retry roz ruk saath sab sabse sahi sakta sakte sakti samay sath se
    send shaam shayad shukriya si sir sirf sms sorry status subah subject support tab tak team tha
    thank thanks the theek thi thoda ticket time to toh tu tum tumhara uncle unka unko update upi
    user uska uske uski usko utr vapas vo wala wale wali wapas whatsapp wo woh ya yaar yah ye yeh
    yes zaroor zyada आधार और का कारण किसान की कृपया के को खाना गुरु तारीख दीदी नंबर नमस्ते नाम पत्नी
    पत्र पर पिता पैन फोन बहन बीमा बोल भाई मंदिर माता मुझे में मेरा मेरी मेरे मैं रद्द रहा रही राज्य
    श्री श्रीमती सरकार सीट से हूँ है हैं
    """.split()
)

# Names that are everyday words in Hindi: count only next to another name.
DEVANAGARI_WORDS = frozenset(
    """
    आकाश आलोक आशा उदय कमल करण कल्पना काजल कुशल चंदन जय दर्शन दस देव धर्म प्रसाद बाल भारत भावना मंगल
    मधु माया रचना राज राजा लाल वंदना विद्या शक्ति संगीत सपना सरल सागर सूर्य सोना
    """.split()
)
