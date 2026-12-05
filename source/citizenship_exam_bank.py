# -*- coding: utf-8 -*-
"""Practice questions for the Cyprus "political and social reality" test.

These are CyNews 24's own practice questions. The Ministry of Education has not
published an official question bank, sample paper or past paper. Every fact below
was checked against the official sources named in `src`; nothing here is an
official exam question and nothing is copied from third-party paid banks.
Greek (the exam language) is always present; ru/en are translations.
"""
TOPICS = ("gov", "hist", "geo", "cult", "life")

def N(el, ru, en=None):
    """Option or text with three language forms."""
    return {"el": el, "ru": ru, "en": en or ru}

def S(v):
    """Option that reads the same in every language (numbers, acronyms, dates)."""
    return {"el": v, "ru": v, "en": v}

def _opt(o):
    return S(o) if isinstance(o, str) else o

BANK = []
def Q(topic, el, ru, en, opts, ans, xru, xen, src, xel=None):
    opts = [_opt(o) for o in opts]
    assert len(opts) == 4 and 0 <= ans < 4 and topic in TOPICS
    right = opts[ans]["el"]
    BANK.append({
        "id": len(BANK) + 1, "t": topic,
        "q": {"el": el, "ru": ru, "en": en},
        "o": opts, "a": ans,
        "x": {"ru": xru, "en": xen, "el": xel or f"Σωστή απάντηση: {right}."},
        "s": src if isinstance(src, list) else [src],
    })

# ---------------------------------------------------------------- state and politics
Q("gov", "Ποιο είναι το πολίτευμα της Κυπριακής Δημοκρατίας;", "Какова форма правления Республики Кипр?", "What is the political system of the Republic of Cyprus?",
  [N("Προεδρική Δημοκρατία", "Президентская республика", "Presidential democracy"), N("Κοινοβουλευτική Δημοκρατία", "Парламентская республика", "Parliamentary democracy"), N("Συνταγματική Μοναρχία", "Конституционная монархия", "Constitutional monarchy"), N("Ομοσπονδιακή Δημοκρατία", "Федеративная республика", "Federal republic")], 0,
  "Кипр — президентская республика: президент возглавляет исполнительную власть. Осторожно с греческими словами: «Προεδρική» (президентская) и «Προεδρευόμενη» (парламентская, «с председателем») звучат очень похоже.",
  "Cyprus is a presidential democracy: the President heads the executive. Watch the Greek wording: «Προεδρική» (presidential) and «Προεδρευόμενη» (parliamentary) look almost the same.", ["cypmail", "presidency"])
Q("gov", "Ποιος είναι ο Πρόεδρος της Κυπριακής Δημοκρατίας από τον Φεβρουάριο του 2023;", "Кто президент Республики Кипр с февраля 2023 года?", "Who has been President of the Republic of Cyprus since February 2023?",
  [N("Νίκος Αναστασιάδης", "Никос Анастасиадис"), N("Νίκος Χριστοδουλίδης", "Никос Христодулидис", "Nikos Christodoulides"), N("Δημήτρης Χριστόφιας", "Димитрис Христофиас", "Demetris Christofias"), N("Ανδρέας Μαυρογιάννης", "Андреас Маврояннис", "Andreas Mavroyiannis")], 1,
  "Никос Христодулидис вступил в должность 28 февраля 2023 года; его срок истекает в 2028 году. Анастасиадис был президентом в 2013–2023, Христофиас — в 2008–2013.",
  "Nikos Christodoulides took office on 28 February 2023; his term ends in 2028. Anastasiades was President in 2013–2023, Christofias in 2008–2013.", ["presidency", "philenews-2026"])
Q("gov", "Για πόσα χρόνια εκλέγεται ο Πρόεδρος της Δημοκρατίας;", "На сколько лет избирается президент?", "For how many years is the President elected?",
  ["3", "4", "5", "6"], 2,
  "Президент и депутаты избираются на 5 лет. Следующие президентские выборы — в 2028 году, следующие парламентские — в 2031 году.",
  "The President and the House of Representatives are elected for 5 years. The next presidential election is in 2028, the next parliamentary one in 2031.", ["philenews-2026", "ipu-2026"])
Q("gov", "Ποιος εκλέγει τον Πρόεδρο της Δημοκρατίας στην Κύπρο;", "Кто избирает президента Кипра?", "Who elects the President of Cyprus?",
  [N("Η Βουλή των Αντιπροσώπων", "Палата представителей", "The House of Representatives"), N("Το Υπουργικό Συμβούλιο", "Совет министров", "The Council of Ministers"), N("Οι πολίτες με άμεση ψηφοφορία", "Граждане прямым голосованием", "Citizens by direct vote"), N("Η Ευρωπαϊκή Ένωση", "Европейский союз", "The European Union")], 2,
  "Президент избирается гражданами прямым голосованием (при необходимости — во втором туре).",
  "The President is elected directly by the citizens (with a second round if needed).", ["presidency"])
Q("gov", "Πόσες έδρες έχει συνολικά η Βουλή των Αντιπροσώπων;", "Сколько всего мест в Палате представителей?", "How many seats does the House of Representatives have in total?",
  ["50", "56", "80", "100"], 2,
  "Мест 80: 56 избираются греко-киприотами, 24 закреплены за турко-киприотами и сейчас не заняты.",
  "There are 80 seats: 56 are elected by the Greek Cypriot community and 24 are reserved for Turkish Cypriots and currently vacant.", ["ipu-2026"])
Q("gov", "Πόσους βουλευτές εξέλεξαν οι πολίτες στις βουλευτικές εκλογές του 2026;", "Сколько депутатов избрали граждане на парламентских выборах 2026 года?", "How many MPs did voters elect in the 2026 parliamentary election?",
  ["24", "50", "56", "80"], 2,
  "Выборы 24 мая 2026 года: избрано 56 депутатов (ещё 24 места за турко-киприотами не заняты).",
  "In the 24 May 2026 election 56 MPs were elected (the other 24 seats, reserved for Turkish Cypriots, are vacant).", ["ipu-2026", "philenews-2026"])
Q("gov", "Ποιο κόμμα πήρε τις περισσότερες έδρες στις βουλευτικές εκλογές του Μαΐου 2026;", "Какая партия получила больше всего мест на выборах в мае 2026 года?", "Which party won the most seats in the May 2026 parliamentary election?",
  [N("ΑΚΕΛ", "АКЕЛ", "AKEL"), N("ΔΗΣΥ", "ДИСИ", "DISY"), N("ΕΛΑΜ", "ЕЛАМ", "ELAM"), N("ΔΗΚΟ", "ДИКО", "DIKO")], 1,
  "ДИСИ — 17 мест (27,1 %), АКЕЛ — 15, ЕЛАМ и ДИКО — по 8, АЛМА и «Прямая демократия» — по 4.",
  "DISY won 17 seats (27.1%), AKEL 15, ELAM and DIKO 8 each, ALMA and Direct Democracy 4 each.", ["philenews-2026", "ipu-2026"])
Q("gov", "Ποιος είναι ο Πρόεδρος της Βουλής των Αντιπροσώπων μετά τις εκλογές του 2026;", "Кто председатель Палаты представителей после выборов 2026 года?", "Who is President of the House of Representatives after the 2026 election?",
  [N("Αννίτα Δημητρίου", "Аннита Димитриу", "Annita Demetriou"), N("Στέφανος Στεφάνου", "Стефанос Стефану", "Stefanos Stefanou"), N("Νικόλας Παπαδόπουλος", "Николас Пападопулос", "Nikolas Papadopoulos"), N("Χρίστος Χρίστου", "Христос Христу", "Christos Christou")], 0,
  "Аннита Димитриу (ДИСИ) переизбрана председателем 4 июня 2026 года, получив 29 голосов.",
  "Annita Demetriou (DISY) was re-elected House President on 4 June 2026 with 29 votes.", ["cbn-speaker"])
Q("gov", "Ποιος είναι ο Γενικός Γραμματέας του ΑΚΕΛ;", "Кто генеральный секретарь АКЕЛ?", "Who is the General Secretary of AKEL?",
  [N("Στέφανος Στεφάνου", "Стефанос Стефану", "Stefanos Stefanou"), N("Χρίστος Χρίστου", "Христос Христу", "Christos Christou"), N("Αννίτα Δημητρίου", "Аннита Димитриу", "Annita Demetriou"), N("Φειδίας Παναγιώτου", "Фидиас Панайоту", "Fidias Panayiotou")], 0,
  "Стефанос Стефану возглавляет АКЕЛ с 2021 года. Христос Христу — председатель ЕЛАМ, Аннита Димитриу — председатель ДИСИ.",
  "Stefanos Stefanou has led AKEL since 2021. Christos Christou chairs ELAM and Annita Demetriou chairs DISY.", ["wiki-2026"])
Q("gov", "Ποιος είναι ο Πρόεδρος του ΔΗΚΟ;", "Кто возглавляет ДИКО (Демократическая партия)?", "Who leads DIKO (Democratic Party)?",
  [N("Νικόλας Παπαδόπουλος", "Николас Пападопулос", "Nikolas Papadopoulos"), N("Στέφανος Στεφάνου", "Стефанос Стефану", "Stefanos Stefanou"), N("Οδυσσέας Μιχαηλίδης", "Одиссеас Михаилидис", "Odysseas Michaelides"), N("Χρίστος Χρίστου", "Христос Христу", "Christos Christou")], 0,
  "Николас Пападопулос — председатель ДИКО с 2013 года. Одиссеас Михаилидис возглавляет новую партию АЛМА.",
  "Nikolas Papadopoulos has led DIKO since 2013. Odysseas Michaelides leads the new ALMA party.", ["wiki-2026"])
Q("gov", "Ποιο κόμμα ίδρυσε ο ευρωβουλευτής Φειδίας Παναγιώτου και μπήκε στη Βουλή το 2026;", "Какую партию основал евродепутат Фидиас Панайоту и она впервые вошла в парламент в 2026 году?", "Which party did MEP Fidias Panayiotou found, entering parliament in 2026?",
  [N("ΑΛΜΑ", "АЛМА", "ALMA"), N("Άμεση Δημοκρατία Κύπρος", "«Прямая демократия Кипра»", "Direct Democracy Cyprus"), N("ΕΔΕΚ", "ЭДЕК", "EDEK"), N("ΔΗΠΑ", "ДИПА", "DIPA")], 1,
  "«Прямая демократия Кипра» основана в октябре 2025 года и получила 4 места (5,4 %). АЛМА — другая новая партия (4 места).",
  "Direct Democracy Cyprus was founded in October 2025 and won 4 seats (5.4%). ALMA is the other new party (4 seats).", ["philenews-2026"])
Q("gov", "Ποιο ποσοστό ψήφων απαιτείται για να εκλεγεί ένα κόμμα στη Βουλή;", "Какой процент голосов нужен партии, чтобы войти в парламент?", "What share of votes does a party need to enter parliament?",
  ["1%", "3,6%", "5%", "10%"], 1,
  "Порог — 3,6 %. В 2026 году под него не попали ЭДЕК (3,3 %), Партия охотников (3,2 %), ДИПА и «Вольт» (по 3,1 %).",
  "The threshold is 3.6%. In 2026 EDEK (3.3%), the Hunters' Party (3.2%), DIPA and Volt (3.1% each) fell short.", ["philenews-2026"])
Q("gov", "Πώς ονομάζεται το σώμα στο οποίο συνεδριάζουν οι υπουργοί της Κυπριακής Δημοκρατίας;", "Как называется орган, в котором заседают министры Кипра?", "What is the body in which the ministers of Cyprus meet?",
  [N("Υπουργικό Συμβούλιο", "Совет министров", "Council of Ministers"), N("Εθνικό Συμβούλιο", "Национальный совет", "National Council"), N("Συμβούλιο της Επικρατείας", "Государственный совет", "Council of State"), N("Γερουσία", "Сенат", "Senate")], 0,
  "Министры образуют Совет министров (Υπουργικό Συμβούλιο). Их назначает президент.",
  "The ministers form the Council of Ministers (Υπουργικό Συμβούλιο). The President appoints them.", ["cm-composition"])
Q("gov", "Ποιος διορίζει τους υπουργούς στην Κύπρο;", "Кто назначает министров на Кипре?", "Who appoints the ministers in Cyprus?",
  [N("Η Βουλή", "Парламент", "The House of Representatives"), N("Ο Πρόεδρος της Δημοκρατίας", "Президент республики", "The President of the Republic"), N("Ο Γενικός Εισαγγελέας", "Генеральный прокурор", "The Attorney General"), N("Το Ανώτατο Δικαστήριο", "Верховный суд", "The Supreme Court")], 1,
  "Министров и замминистров назначает и меняет президент, используя полномочия по Конституции (так было и при перестановке в августе 2026 года).",
  "The President appoints and replaces ministers under his constitutional powers (as in the August 2026 mini-reshuffle).", ["cm-aug26"])
Q("gov", "Ποιος είναι ο Υπουργός Εξωτερικών;", "Кто министр иностранных дел Кипра?", "Who is the Foreign Minister?",
  [N("Κωνσταντίνος Κόμπος", "Константинос Комбос", "Constantinos Kombos"), N("Μάκης Κεραυνός", "Макис Кераунос", "Makis Keravnos"), N("Κωνσταντίνος Ιωάννου", "Константинос Иоанну", "Constantinos Ioannou"), N("Βασίλης Πάλμας", "Василис Палмас", "Vasilis Palmas")], 0,
  "МИД — Константинос Комбос. Кераунос — финансы, Иоанну — внутренние дела, Палмас — оборона.",
  "Constantinos Kombos is Foreign Minister. Keravnos is Finance, Ioannou Interior, Palmas Defence.", ["cm-composition"])
Q("gov", "Ποιος είναι ο Υπουργός Οικονομικών;", "Кто министр финансов?", "Who is the Minister of Finance?",
  [N("Μάκης Κεραυνός", "Макис Кераунос", "Makis Keravnos"), N("Κωνσταντίνος Κόμπος", "Константинос Комбос", "Constantinos Kombos"), N("Μιχάλης Δαμιανός", "Михалис Дамианос", "Michael Damianos"), N("Κώστας Φυτιρής", "Костас Фитирис", "Costas Fitiris")], 0,
  "Министр финансов — Макис Кераунос (с марта 2023 года).",
  "Makis Keravnos has been Finance Minister since March 2023.", ["cm-composition"])
Q("gov", "Ποια είναι η Υπουργός Παιδείας, Αθλητισμού και Νεολαίας;", "Кто министр образования, спорта и молодёжи?", "Who is the Minister of Education, Sport and Youth?",
  [N("Αθηνά Μιχαηλίδου", "Афина Михаилиду", "Athena Michaelidou"), N("Ευανθία Τσολάκη", "Эвантия Цолаки", "Evanthia Tsolaki"), N("Τίνα Παύλου", "Тина Павлу", "Tina Pavlou"), N("Ειρήνη Πήκη", "Ирини Пики", "Irini Piki")], 0,
  "Министр образования — Афина Михаилиду. Эвантия Цолаки — министр транспорта, связи и общественных работ (с августа 2026 года).",
  "Athena Michaelidou is Education Minister. Evanthia Tsolaki is Minister of Transport, Communications and Works (since August 2026).", ["cm-composition", "cm-aug26"])
Q("gov", "Ποιος είναι ο Υπουργός Εσωτερικών;", "Кто министр внутренних дел?", "Who is the Minister of the Interior?",
  [N("Κωνσταντίνος Ιωάννου", "Константинос Иоанну", "Constantinos Ioannou"), N("Νεοφύτος Χαραλαμπίδης", "Неофитос Харалампидис", "Neophytos Charalambides"), N("Μαρίνος Μουσιούττας", "Маринос Мусиуттас", "Marinos Mousiouttas"), N("Χρήστος Σενέκης", "Христос Сенекис", "Christos Senekis")], 0,
  "Внутренние дела (включая Департамент записи актов и миграции) — Константинос Иоанну. Здравоохранение — Неофитос Харалампидис.",
  "Constantinos Ioannou heads the Interior Ministry (which covers the Civil Registry and Migration Department). Neophytos Charalambides is Health Minister.", ["cm-composition"])
Q("gov", "Ποιο από τα παρακάτω ΔΕΝ είναι Υπουργείο αλλά Υφυπουργείο;", "Что из перечисленного НЕ министерство, а замминистерство?", "Which of these is NOT a ministry but a deputy ministry?",
  [N("Υπουργείο Άμυνας", "Министерство обороны", "Ministry of Defence"), N("Υπουργείο Υγείας", "Министерство здравоохранения", "Ministry of Health"), N("Υφυπουργείο Ναυτιλίας", "Замминистерство судоходства", "Deputy Ministry of Shipping"), N("Υπουργείο Οικονομικών", "Министерство финансов", "Ministry of Finance")], 2,
  "В правительстве 11 министерств; судоходство, туризм, культура, социальное обеспечение, миграция, исследования и цифровая политика — замминистерства.",
  "There are 11 ministries; shipping, tourism, culture, social welfare, migration and research/digital policy are deputy ministries.", ["cm-composition"])
Q("gov", "Σε ποιο Υπουργείο υπάγεται η Υπηρεσία Υδρογονανθράκων;", "К какому министерству относится Служба по углеводородам?", "Which ministry does the Hydrocarbons Service come under?",
  [N("Υπουργείο Ενέργειας, Εμπορίου και Βιομηχανίας", "Министерство энергетики, торговли и промышленности", "Ministry of Energy, Commerce and Industry"), N("Υπουργείο Εξωτερικών", "Министерство иностранных дел", "Ministry of Foreign Affairs"), N("Υπουργείο Γεωργίας", "Министерство сельского хозяйства", "Ministry of Agriculture"), N("Υπουργείο Άμυνας", "Министерство обороны", "Ministry of Defence")], 0,
  "Службу по углеводородам курирует Министерство энергетики, торговли и промышленности (министр — Михалис Дамианос).",
  "The Hydrocarbons Service sits under the Ministry of Energy, Commerce and Industry (Minister Michael Damianos).", ["cm-composition"])
Q("gov", "Πόσους ευρωβουλευτές εκλέγει η Κύπρος;", "Сколько депутатов Европарламента избирает Кипр?", "How many MEPs does Cyprus elect?",
  ["4", "6", "8", "10"], 1,
  "Кипр избирает 6 евродепутатов.", "Cyprus elects 6 MEPs.", ["cypmail"])
Q("gov", "Ποιες είναι οι επίσημες γλώσσες της Κυπριακής Δημοκρατίας;", "Каковы официальные языки Республики Кипр?", "What are the official languages of the Republic of Cyprus?",
  [N("Ελληνικά και Αγγλικά", "греческий и английский", "Greek and English"), N("Ελληνικά και Τουρκικά", "греческий и турецкий", "Greek and Turkish"), N("Μόνο Ελληνικά", "только греческий", "Greek only"), N("Ελληνικά, Τουρκικά και Αγγλικά", "греческий, турецкий и английский", "Greek, Turkish and English")], 1,
  "Официальные языки — греческий и турецкий; английский распространён, но официальным не является.",
  "The official languages are Greek and Turkish; English is widely spoken but not official.", ["vc-lang"])
Q("gov", "Τι απεικονίζεται στη σημαία της Κύπρου;", "Что изображено на флаге Кипра?", "What is shown on the flag of Cyprus?",
  [N("Χάλκινος χάρτης του νησιού πάνω από δύο κλαδιά ελιάς, σε λευκό φόντο", "Медный силуэт острова над двумя оливковыми ветвями на белом фоне", "A copper map of the island above two olive branches on white"), N("Κόκκινος σταυρός σε λευκό φόντο", "Красный крест на белом фоне", "A red cross on white"), N("Ένας κόκκινος ήλιος σε μπλε φόντο", "Красное солнце на синем фоне", "A red sun on blue"), N("Μια περιστερά με ελιά σε μπλε φόντο", "Голубь с оливковой ветвью на синем фоне", "A dove with an olive branch on blue")], 0,
  "Флаг утверждён в 1960 году: на белом фоне медный силуэт всего острова (медь — символ Кипра) над двумя скрещёнными оливковыми ветвями (мир). Голубь с оливковой веткой — на гербе.",
  "Defined in 1960: a copper silhouette of the whole island on white above two crossed olive branches (peace). The dove with an olive branch is on the coat of arms.", ["state-symbols"])

# ---------------------------------------------------------------- history
Q("hist", "Πότε η Κύπρος έγινε ανεξάρτητο κράτος;", "В каком году Кипр стал независимым государством?", "In which year did Cyprus become an independent state?",
  ["1950", "1955", "1960", "1974"], 2,
  "Республика Кипр провозглашена в 1960 году (Соглашения Цюриха и Лондона, 1959).",
  "The Republic of Cyprus was established in 1960 (Zurich and London agreements, 1959).", ["state-symbols", "presidency"])
Q("hist", "Ποια ημερομηνία γιορτάζεται ως Ημέρα Ανεξαρτησίας της Κύπρου;", "Какого числа отмечают День независимости Кипра?", "On which date is Cyprus Independence Day celebrated?",
  ["1 Απριλίου", "25 Μαρτίου", "1 Οκτωβρίου", "28 Οκτωβρίου"], 2,
  "День независимости — 1 октября (официальный выходной). 1 апреля — национальная годовщина, 25 марта и 28 октября — греческие национальные праздники.",
  "Independence Day is 1 October (public holiday). 1 April is the National Anniversary Day; 25 March and 28 October are Greek national days.", ["vc-time"])
Q("hist", "Ποιος ήταν ο πρώτος Πρόεδρος της Κυπριακής Δημοκρατίας;", "Кто был первым президентом Республики Кипр?", "Who was the first President of the Republic of Cyprus?",
  [N("Γεώργιος Γρίβας", "Георгиос Гривас", "Georgios Grivas"), N("Αρχιεπίσκοπος Μακάριος Γ΄", "Архиепископ Макариос III", "Archbishop Makarios III"), N("Γλαύκος Κληρίδης", "Главкос Клиридис", "Glafcos Clerides"), N("Σπύρος Κυπριανού", "Спирос Киприану", "Spyros Kyprianou")], 1,
  "Первый президент — архиепископ Макариос III (1960–1977).",
  "The first President was Archbishop Makarios III (1960–1977).", ["presidency"])
Q("hist", "Τι γιορτάζεται την 1η Απριλίου στην Κύπρο;", "Что отмечают 1 апреля на Кипре?", "What is commemorated in Cyprus on 1 April?",
  [N("Την έναρξη του αγώνα της ΕΟΚΑ το 1955", "Начало борьбы ЭОКА в 1955 году", "The start of the EOKA struggle in 1955"), N("Την ανεξαρτησία το 1960", "Независимость в 1960 году", "Independence in 1960"), N("Την ένταξη στην Ευρωπαϊκή Ένωση", "Вступление в ЕС", "Accession to the EU"), N("Την τουρκική εισβολή", "Турецкое вторжение", "The Turkish invasion")], 0,
  "1 апреля — Национальная годовщина: в 1955 году началась вооружённая борьба ЭОКА против британского правления. Это официальный выходной.",
  "1 April is National Anniversary Day: the EOKA struggle against British rule began in 1955. It is a public holiday.", ["vc-time"])
Q("hist", "Ποιες χώρες είναι εγγυήτριες δυνάμεις της Κυπριακής Δημοκρατίας με βάση τις Συμφωνίες Ζυρίχης–Λονδίνου;", "Какие страны — гаранты Республики Кипр по Соглашениям Цюриха и Лондона?", "Which countries are the guarantor powers under the Zurich–London agreements?",
  [N("Ελλάδα, Τουρκία, Ηνωμένο Βασίλειο", "Греция, Турция, Великобритания", "Greece, Turkey, United Kingdom"), N("Ελλάδα, Τουρκία, ΗΠΑ", "Греция, Турция, США", "Greece, Turkey, USA"), N("Ελλάδα, Γαλλία, Ηνωμένο Βασίλειο", "Греция, Франция, Великобритания", "Greece, France, United Kingdom"), N("Τουρκία, Ηνωμένο Βασίλειο, Γερμανία", "Турция, Великобритания, Германия", "Turkey, United Kingdom, Germany")], 0,
  "Гаранты по Договору о гарантиях 1960 года — Греция, Турция и Великобритания.",
  "The Treaty of Guarantee (1960) names Greece, Turkey and the United Kingdom as guarantors.", ["mfa"])
Q("hist", "Ποιες είναι οι Βρετανικές Κυρίαρχες Βάσεις στην Κύπρο;", "Какие британские суверенные базы есть на Кипре?", "Which are the British Sovereign Base Areas in Cyprus?",
  [N("Ακρωτήρι και Δεκέλεια", "Акротири и Декелия", "Akrotiri and Dhekelia"), N("Λάρνακα και Πάφος", "Ларнака и Пафос", "Larnaca and Paphos"), N("Πρωταράς και Αγία Νάπα", "Протарас и Айя-Напа", "Protaras and Ayia Napa"), N("Κερύνεια και Μόρφου", "Кирения и Морфу", "Kyrenia and Morphou")], 0,
  "Великобритания сохранила две суверенные базы: Акротири и Декелию.",
  "The United Kingdom kept two Sovereign Base Areas: Akrotiri and Dhekelia.", ["mfa"])
Q("hist", "Πότε έγινε το πραξικόπημα κατά του Προέδρου Μακαρίου;", "Когда произошёл переворот против президента Макариоса?", "When was the coup against President Makarios?",
  ["15 Ιουλίου 1974", "20 Ιουλίου 1974", "14 Αυγούστου 1974", "1 Απριλίου 1955"], 0,
  "Переворот — 15 июля 1974 года; турецкое вторжение началось 20 июля, вторая фаза — 14 августа 1974 года.",
  "The coup was on 15 July 1974; the Turkish invasion began on 20 July, its second phase on 14 August 1974.", ["vc-about"])
Q("hist", "Ποιο γεγονός έγινε στις 20 Ιουλίου 1974;", "Что произошло 20 июля 1974 года?", "What happened on 20 July 1974?",
  [N("Η τουρκική εισβολή", "Начало турецкого вторжения", "The start of the Turkish invasion"), N("Η ένταξη στην ΕΕ", "Вступление в ЕС", "Accession to the EU"), N("Η ανακήρυξη της ανεξαρτησίας", "Провозглашение независимости", "Declaration of independence"), N("Η εισαγωγή του ευρώ", "Введение евро", "Introduction of the euro")], 0,
  "С 1974 года остров разделён: турецкие войска оккупируют около трети территории, а между зонами проходит буферная зона ООН.",
  "Since 1974 the island has been divided: Turkish forces occupy about a third of the territory and a UN buffer zone separates the two sides.", ["vc-about"])
Q("hist", "Ποιος ελέγχει τη νεκρή ζώνη (Γραμμή Κατάπαυσης του Πυρός) που διαχωρίζει το νησί;", "Кто контролирует буферную зону, разделяющую остров?", "Who controls the buffer zone that separates the island?",
  [N("Τα Ηνωμένα Έθνη", "ООН", "The United Nations"), N("Η Ευρωπαϊκή Ένωση", "ЕС", "The European Union"), N("Το ΝΑΤΟ", "НАТО", "NATO"), N("Η Βρετανία", "Великобритания", "The United Kingdom")], 0,
  "Районы без эффективного контроля правительства отделены от остальной территории буферной зоной под контролем ООН (миротворцы ЮНФИКИП с 1964 года).",
  "The areas outside the government's effective control are separated by a UN-controlled buffer zone (UN peacekeepers, UNFICYP, since 1964).", ["vc-about"])
Q("hist", "Πότε εντάχθηκε η Κύπρος στην Ευρωπαϊκή Ένωση;", "Когда Кипр вступил в Европейский союз?", "When did Cyprus join the European Union?",
  ["1 Μαΐου 2004", "1 Ιανουαρίου 2008", "1 Ιανουαρίου 2002", "16 Αυγούστου 1960"], 0,
  "Вступление в ЕС — 1 мая 2004 года; евро введено 1 января 2008 года.",
  "Cyprus joined the EU on 1 May 2004 and adopted the euro on 1 January 2008.", ["vc-money", "eu-cy"])
Q("hist", "Πότε υιοθέτησε η Κύπρος το ευρώ ως επίσημο νόμισμα;", "Когда Кипр ввёл евро?", "When did Cyprus adopt the euro?",
  ["1 Ιανουαρίου 2004", "1 Ιανουαρίου 2008", "1 Ιανουαρίου 2011", "1 Μαΐου 2004"], 1,
  "Евро заменило кипрский фунт 1 января 2008 года по курсу 1 € = 0,585274 CY£.",
  "The euro replaced the Cyprus pound on 1 January 2008 at €1 = CY£0.585274.", ["vc-money"])
Q("hist", "Τι αποφάσισαν οι δύο κοινότητες στα δημοψηφίσματα του 2004 για το Σχέδιο Ανάν;", "Каков был итог референдумов 2004 года по плану Аннана?", "What was the outcome of the 2004 referendums on the Annan Plan?",
  [N("Οι Ελληνοκύπριοι το απέρριψαν και οι Τουρκοκύπριοι το ενέκριναν", "Греки-киприоты отвергли, турки-киприоты одобрили", "Greek Cypriots rejected it, Turkish Cypriots approved it"), N("Και οι δύο κοινότητες το ενέκριναν", "Обе общины одобрили", "Both communities approved it"), N("Και οι δύο κοινότητες το απέρριψαν", "Обе общины отвергли", "Both communities rejected it"), N("Δεν διεξήχθη δημοψήφισμα", "Референдум не проводился", "No referendum was held")], 0,
  "24 апреля 2004 года план одобрили турки-киприоты и отвергли греки-киприоты; остров вступил в ЕС разделённым.",
  "On 24 April 2004 Turkish Cypriots approved the plan and Greek Cypriots rejected it; the island joined the EU divided.", ["un-annan"])
Q("hist", "Ποια λύση του Κυπριακού υποστηρίζει ο ΟΗΕ;", "Какое решение кипрской проблемы поддерживает ООН?", "Which settlement of the Cyprus problem is backed by the UN?",
  [N("Διζωνική Δικοινοτική Ομοσπονδία", "Двузональная двухобщинная федерация", "Bizonal Bicommunal Federation"), N("Δύο ανεξάρτητα κράτη", "Два независимых государства", "Two independent states"), N("Ένωση με την Ελλάδα", "Объединение с Грецией", "Union with Greece"), N("Παραμονή του στάτους κβο", "Сохранение статус-кво", "Keeping the status quo")], 0,
  "Рамка переговоров ООН — двузональная двухобщинная федерация с политическим равенством (греч. сокр. ΔΔΟ). Правительство Кипра заявляет, что прекращение оккупации и воссоединение остаются главным приоритетом.",
  "The UN framework is a bizonal, bicommunal federation with political equality (Greek acronym ΔΔΟ). The Cyprus government says ending the occupation and reunification remain its top priority.", ["presidency", "un-cyprus"])
Q("hist", "Ποιος είναι ο Τουρκοκύπριος ηγέτης που συναντά τον Πρόεδρο Χριστοδουλίδη το 2026;", "Кто турко-киприотский лидер, встречающийся в 2026 году с Христодулидисом?", "Who is the Turkish Cypriot leader meeting President Christodoulides in 2026?",
  [N("Τουφάν Ερχιουρμάν", "Туфан Эрхюрман", "Tufan Erhürman"), N("Έρσιν Τατάρ", "Эрсин Татар", "Ersin Tatar"), N("Ραούφ Ντενκτάς", "Рауф Денкташ", "Rauf Denktaş"), N("Μεχμέτ Αλί Ταλάτ", "Мехмет Али Талат", "Mehmet Ali Talat")], 0,
  "Туфан Эрхюрман — турко-киприотский лидер; встречи с Христодулидисом проходят в буферной зоне в Никосии (последняя из упомянутых — 24 ноября 2026 года).",
  "Tufan Erhürman is the Turkish Cypriot leader; he meets President Christodoulides in the Nicosia buffer zone (latest reported meeting: 24 November 2026).", ["cypmail-erh"])
Q("hist", "Ποιος ήταν Πρόεδρος της Δημοκρατίας αμέσως πριν από τον Νίκο Χριστοδουλίδη;", "Кто был президентом непосредственно перед Христодулидисом?", "Who was President immediately before Nikos Christodoulides?",
  [N("Νίκος Αναστασιάδης", "Никос Анастасиадис", "Nikos Anastasiades"), N("Δημήτρης Χριστόφιας", "Димитрис Христофиас", "Demetris Christofias"), N("Τάσσος Παπαδόπουλος", "Тассос Пападопулос", "Tassos Papadopoulos"), N("Γεώργιος Βασιλείου", "Георгиос Василиу", "George Vassiliou")], 0,
  "Никос Анастасиадис — президент в 2013–2023 годах.",
  "Nikos Anastasiades was President from 2013 to 2023.", ["presidency"])
Q("hist", "Ποια ημερομηνία είναι η Ελληνική Εθνική Επέτειος και αργία στην Κύπρο;", "Какой из этих дней — Национальный праздник Греции и выходной на Кипре?", "Which of these is the Greek National Day and a public holiday in Cyprus?",
  ["25 Μαρτίου", "1 Μαΐου", "15 Αυγούστου", "6 Ιανουαρίου"], 0,
  "25 марта — День национального праздника Греции (начало революции 1821 года). 28 октября — годовщина «Охи» 1940 года.",
  "25 March is Greek National Day (the 1821 revolution). 28 October is the 1940 'Ochi' anniversary.", ["vc-time"])

# ---------------------------------------------------------------- geography
Q("geo", "Ποια θέση κατέχει η Κύπρος μεταξύ των νησιών της Μεσογείου ως προς το μέγεθος;", "Каково место Кипра среди островов Средиземного моря по площади?", "Where does Cyprus rank among Mediterranean islands by size?",
  [N("Πρώτο", "Первое", "First"), N("Δεύτερο", "Второе", "Second"), N("Τρίτο", "Третье", "Third"), N("Τέταρτο", "Четвёртое", "Fourth")], 2,
  "Кипр — третий по величине остров Средиземного моря после Сицилии и Сардинии; площадь 9 251 км².",
  "Cyprus is the third-largest Mediterranean island after Sicily and Sardinia; area 9,251 km².", ["vc-about"])
Q("geo", "Ποια είναι η πρωτεύουσα της Κύπρου;", "Какой город — столица Кипра?", "What is the capital of Cyprus?",
  [N("Λευκωσία", "Никосия", "Nicosia"), N("Λεμεσός", "Лимассол", "Limassol"), N("Λάρνακα", "Ларнака", "Larnaca"), N("Πάφος", "Пафос", "Paphos")], 0,
  "Столица — Никосия (Λευκωσία), последняя разделённая столица Европы.",
  "The capital is Nicosia (Λευκωσία), the last divided capital in Europe.", ["vc-about"])
Q("geo", "Ποιο είναι το ψηλότερο βουνό της Κύπρου;", "Какая самая высокая гора Кипра?", "What is the highest mountain in Cyprus?",
  [N("Όλυμπος (Χιονίστρα)", "Олимп (Хионистра)", "Olympus (Chionistra)"), N("Παπούτσα", "Папуца", "Papoutsa"), N("Κυπαρισσόβουνο", "Кипарисовуно", "Kyparissovouno"), N("Μαδαρή", "Мадари", "Madari")], 0,
  "Олимп (Хионистра), 1 952 м, находится в горах Троодос — самом большом горном массиве острова. Кипарисовуно относится к хребту Пентадактилос (Кирения).",
  "Mount Olympus (Chionistra), 1,952 m, is in the Troodos range, the island's largest. Kyparissovouno belongs to the Pentadaktylos (Kyrenia) range.", ["wiki-olympus", "vc-climate"])
Q("geo", "Ποια από τις παρακάτω κορυφές ανήκει στην οροσειρά του Πενταδάκτυλου;", "Какая из этих вершин входит в хребет Пентадактилос?", "Which of these peaks belongs to the Pentadaktylos range?",
  [N("Παπούτσα", "Папуца", "Papoutsa"), N("Κυπαρισσόβουνο", "Кипарисовуно", "Kyparissovouno"), N("Όλυμπος", "Олимп", "Olympus"), N("Τρόοδος", "Троодос", "Troodos")], 1,
  "Кипарисовуно — вершина Пентадактилоса (Киренийский хребет на оккупированном севере). Олимп находится в Троодосе, а Папуца, по данным Cyprus Mail, к Пентадактилосу не относится.",
  "Kyparissovouno is a peak of the Pentadaktylos (Kyrenia range) in the occupied north. Olympus is in Troodos, and Cyprus Mail confirms Papoutsa is not in the Pentadaktylos.", ["cypmail"])
Q("geo", "Σε ποια επαρχία βρίσκεται η Πόλις Χρυσοχούς;", "В каком районе находится Полис-Хрисохус?", "In which district is Polis Chrysochous?",
  [N("Πάφου", "Пафос", "Paphos"), N("Λεμεσού", "Лимассол", "Limassol"), N("Λευκωσίας", "Никосия", "Nicosia"), N("Λάρνακας", "Ларнака", "Larnaca")], 0,
  "Полис-Хрисохус — на северо-западе, район Пафоса.", "Polis Chrysochous is in the north-west, in Paphos district.", ["cypmail"])
Q("geo", "Σε ποια επαρχία ανήκουν η Αγία Νάπα και ο Πρωταράς;", "К какому району относятся Айя-Напа и Протарас?", "Which district do Ayia Napa and Protaras belong to?",
  [N("Αμμοχώστου", "Фамагуста (Аммохостос)", "Famagusta (Ammochostos)"), N("Λάρνακας", "Ларнака", "Larnaca"), N("Λεμεσού", "Лимассол", "Limassol"), N("Πάφου", "Пафос", "Paphos")], 0,
  "Айя-Напа и Протарас — курорты района Фамагусты, оставшиеся под контролем правительства.",
  "Ayia Napa and Protaras are resort areas of Famagusta district, under government control.", ["vc-about"])
Q("geo", "Ποια είναι τα διεθνή αεροδρόμια της Κυπριακής Δημοκρατίας;", "Какие аэропорты — международные аэропорты Республики Кипр?", "Which airports are international airports of the Republic of Cyprus?",
  [N("Λάρνακα και Πάφος", "Ларнака и Пафос", "Larnaca and Paphos"), N("Λεμεσός και Λευκωσία", "Лимассол и Никосия", "Limassol and Nicosia"), N("Ερτζάν και Λάρνακα", "Эрджан и Ларнака", "Ercan and Larnaca"), N("Πάφος και Αμμόχωστος", "Пафос и Фамагуста", "Paphos and Famagusta")], 0,
  "Действуют два международных аэропорта: Ларнака и Пафос. Въезд через порты и аэропорты на оккупированной территории (например, Эрджан) считается незаконным.",
  "The two international airports are Larnaca and Paphos. Entering via ports or airports in the occupied areas (such as Ercan) is illegal.", ["vc-entry", "vc-transport"])
Q("geo", "Ποιο από τα παρακάτω χωριά ή πόλεις βρίσκεται στις κατεχόμενες περιοχές;", "Какой из этих городов находится на оккупированной территории?", "Which of these towns is in the occupied area?",
  [N("Κερύνεια", "Кирения", "Kyrenia"), N("Πάφος", "Пафос", "Paphos"), N("Λεμεσός", "Лимассол", "Limassol"), N("Λάρνακα", "Ларнака", "Larnaca")], 0,
  "Кирения (Κερύνεια) находится на оккупированном севере. Пафос, Лимассол и Ларнака — под контролем правительства Республики Кипр.",
  "Kyrenia (Κερύνεια) is in the occupied north. Paphos, Limassol and Larnaca are under the government's control.", ["vc-about"])
Q("geo", "Πού βρίσκεται το Εθνικό Δασικό Πάρκο Κάβο Γκρέκο;", "В каком районе находится национальный лесной парк Каво-Греко?", "In which district is Cape Greco forest park?",
  [N("Αμμοχώστου", "Фамагуста (Аммохостос)", "Famagusta (Ammochostos)"), N("Λεμεσού", "Лимассол", "Limassol"), N("Πάφου", "Пафос", "Paphos"), N("Λευκωσίας", "Никосия", "Nicosia")], 0,
  "Каво-Греко — мыс у Айя-Напы и Протараса, район Фамагусты.",
  "Cape Greco is the headland by Ayia Napa and Protaras, in Famagusta district.", ["vc-about"])
Q("geo", "Πού βρίσκεται το Τεχνολογικό Πανεπιστήμιο Κύπρου (ΤΕΠΑΚ);", "Где находится Технологический университет Кипра (ТЕПАК)?", "Where is the Cyprus University of Technology (TEPAK) based?",
  [N("Λεμεσός", "Лимассол", "Limassol"), N("Λάρνακα", "Ларнака", "Larnaca"), N("Πάφος", "Пафос", "Paphos"), N("Λευκωσία", "Никосия", "Nicosia")], 0,
  "ТЕПАК — в Лимассоле; Университет Кипра — в Никосии.",
  "TEPAK is in Limassol; the University of Cyprus is in Nicosia.", ["cypmail", "moec-exams-en"])
Q("geo", "Η Πέτρα του Ρωμιού, όπου κατά τον μύθο γεννήθηκε η Αφροδίτη, βρίσκεται στην επαρχία…", "Скала Афродиты (Петра ту Ромиу) находится в районе…", "Petra tou Romiou, the legendary birthplace of Aphrodite, is in the district of…",
  [N("Πάφου", "Пафос", "Paphos"), N("Λάρνακας", "Ларнака", "Larnaca"), N("Αμμοχώστου", "Фамагуста", "Famagusta"), N("Λευκωσίας", "Никосия", "Nicosia")], 0,
  "Скала Афродиты — на побережье между Лимассолом и Пафосом, в районе Пафоса.",
  "Aphrodite's Rock is on the coast between Limassol and Paphos, in Paphos district.", ["vc-about"])
Q("geo", "Ποιο από τα παρακάτω μνημεία της Κύπρου βρίσκεται στον κατάλογο Παγκόσμιας Κληρονομιάς της UNESCO;", "Что из перечисленного входит в список Всемирного наследия ЮНЕСКО на Кипре?", "Which of these is on the UNESCO World Heritage list in Cyprus?",
  [N("Οι ζωγραφισμένες εκκλησίες της περιοχής Τροόδους", "Расписные церкви района Троодос", "The painted churches of the Troodos region"), N("Το Κάστρο της Λεμεσού", "Лимассольский замок", "Limassol Castle"), N("Η Αλυκή Λάρνακας", "Соляное озеро Ларнаки", "Larnaca Salt Lake"), N("Ο Ιερός Ναός του Αγίου Λαζάρου", "Церковь Святого Лазаря", "The church of Saint Lazarus")], 0,
  "В список ЮНЕСКО входят, среди прочего, Пафос (археологические памятники), расписные церкви Троодоса и неолитическое поселение Хирокития.",
  "UNESCO sites include Paphos (archaeological sites), the painted churches of Troodos and the Neolithic settlement of Choirokoitia.", ["vc-about", "unesco-cy"])
Q("geo", "Σε ποια πόλη βρίσκεται ο ναός του Αγίου Λαζάρου;", "В каком городе находится церковь Святого Лазаря?", "In which town is the church of Saint Lazarus?",
  [N("Λάρνακα", "Ларнака", "Larnaca"), N("Λεμεσός", "Лимассол", "Limassol"), N("Πάφος", "Пафос", "Paphos"), N("Λευκωσία", "Никосия", "Nicosia")], 0,
  "Храм Святого Лазаря — в центре Ларнаки.", "The church of Saint Lazarus stands in the centre of Larnaca.", ["vc-about"])
Q("geo", "Ποια χώρα βρίσκεται πιο κοντά στην Κύπρο;", "Какая страна расположена ближе всего к Кипру?", "Which country is closest to Cyprus?",
  [N("Τουρκία", "Турция", "Turkey"), N("Ελλάδα", "Греция", "Greece"), N("Αίγυπτος", "Египет", "Egypt"), N("Ισραήλ", "Израиль", "Israel")], 0,
  "Ближайшая страна — Турция (около 75 км к северу). Сирия и Ливан — около 105–110 км к востоку; Греция — около 800 км к западу.",
  "Turkey is the closest country (about 75 km to the north). Syria and Lebanon are about 105–110 km east; Greece is about 800 km west.", ["vc-about"])
Q("geo", "Ποια είναι η ώρα στην Κύπρο σε σχέση με το GMT τον χειμώνα;", "Какое у Кипра зимнее время относительно GMT?", "What is Cyprus time relative to GMT in winter?",
  ["GMT +1", "GMT +2", "GMT +3", "GMT"], 1,
  "Зимой GMT+2; летнее время вводится в последнее воскресенье марта (+3) и отменяется в последнее воскресенье октября.",
  "GMT+2 in winter; summer time starts on the last Sunday of March (+3) and ends on the last Sunday of October.", ["vc-time"])

# ---------------------------------------------------------------- culture and traditions
Q("cult", "Με ποια εορτή συνδέεται η Γιορτή του Κατακλυσμού;", "С каким праздником связан Катаклисмос (праздник Потопа)?", "Which holiday is the Kataklysmos (Festival of the Flood) linked to?",
  [N("Την Πεντηκοστή (Δευτέρα του Αγίου Πνεύματος)", "С Пятидесятницей (Духов день)", "Pentecost (Whit Monday)"), N("Τα Θεοφάνεια", "С Богоявлением", "Epiphany"), N("Την Καθαρά Δευτέρα", "С Чистым понедельником", "Green Monday"), N("Την Πρωτομαγιά", "С Первым мая", "May Day")], 0,
  "Катаклисмос отмечают в понедельник после Пятидесятницы — это переходящий официальный выходной, праздник воды (главные торжества в Ларнаке).",
  "Kataklysmos is held on the Monday after Pentecost — a movable public holiday and water festival (the biggest celebrations are in Larnaca).", ["vc-time"])
Q("cult", "Τι σηματοδοτεί η Καθαρά Δευτέρα;", "Что означает Чистый понедельник (Кафара Дефтера)?", "What does Green Monday (Kathara Deftera) mark?",
  [N("Την έναρξη της Σαρακοστής πριν το Πάσχα", "Начало Великого поста перед Пасхой", "The start of Lent before Easter"), N("Τη Δευτέρα του Πάσχα", "Светлый понедельник", "Easter Monday"), N("Την Πρωτοχρονιά", "Новый год", "New Year"), N("Την ημέρα του Κατακλυσμού", "День Потопа", "Flood Day")], 0,
  "Чистый понедельник открывает Великий пост: это официальный выходной, его дата зависит от православной Пасхи.",
  "Green Monday opens Lent: it is a public holiday whose date depends on Orthodox Easter.", ["vc-time"])
Q("cult", "Πώς γιορτάζεται παραδοσιακά τα Θεοφάνεια (6 Ιανουαρίου) στην Κύπρο;", "Как традиционно отмечают Богоявление (6 января) на Кипре?", "How is Epiphany (6 January) traditionally celebrated in Cyprus?",
  [N("Με τον αγιασμό των υδάτων και βουτιά για τον σταυρό", "Освящением воды и ныряниями за крестом", "Blessing of the waters and diving for the cross"), N("Με στολισμό πόλεων με σημαίες", "Украшением городов флагами", "Decorating towns with flags"), N("Με εκδρομή στην ύπαιθρο με νηστίσιμα", "Выездом на природу с постной едой", "A picnic with Lenten food"), N("Με πυροτεχνήματα στις 12 τα μεσάνυχτα", "Фейерверком в полночь", "Midnight fireworks")], 0,
  "6 января — официальный выходной: священник освящает воду и бросает в неё крест, а ныряльщики стараются его достать.",
  "6 January is a public holiday: the priest blesses the water and throws in a cross that swimmers dive for.", ["vc-time"])
Q("cult", "Ποια από τις παρακάτω ημερομηνίες ΔΕΝ είναι επίσημη αργία στην Κύπρο;", "Какая из этих дат НЕ является официальным выходным на Кипре?", "Which of these dates is NOT an official public holiday in Cyprus?",
  ["25 Μαρτίου", "15 Αυγούστου", "26 Δεκεμβρίου", "10 Νοεμβρίου"], 3,
  "Фиксированные выходные: 1 января, 6 января, 25 марта, 1 апреля, 1 мая, 15 августа, 1 октября, 28 октября, 24, 25 и 26 декабря. 10 ноября в списке нет.",
  "Fixed public holidays: 1 Jan, 6 Jan, 25 Mar, 1 Apr, 1 May, 15 Aug, 1 Oct, 28 Oct, 24, 25 and 26 Dec. 10 November is not on the list.", ["vc-time"])
Q("cult", "Ποια από τις παρακάτω αργίες είναι κινητή (αλλάζει ημερομηνία κάθε χρόνο);", "Какой из этих праздников — переходящий (дата меняется каждый год)?", "Which of these public holidays is movable (changes date each year)?",
  [N("Πρωτομαγιά", "Первое мая", "Labour Day"), N("Ημέρα Ανεξαρτησίας", "День независимости", "Independence Day"), N("Μεγάλη Παρασκευή", "Страстная пятница", "Good Friday"), N("Χριστούγεννα", "Рождество", "Christmas")], 2,
  "Переходящие выходные зависят от православной Пасхи: Чистый понедельник, Страстная пятница, Светлый понедельник, Катаклисмос.",
  "Movable holidays depend on Orthodox Easter: Green Monday, Good Friday, Easter Monday, Kataklysmos.", ["vc-time"])
Q("cult", "Τι γιορτάζεται στις 15 Αυγούστου στην Κύπρο;", "Что отмечают 15 августа на Кипре?", "What is celebrated on 15 August in Cyprus?",
  [N("Η Κοίμηση της Θεοτόκου", "Успение Богородицы", "The Assumption of the Virgin Mary"), N("Η Ημέρα της Εργασίας", "День труда", "Labour Day"), N("Η Ημέρα του ΟΧΙ", "День «Охи»", "Ochi Day"), N("Τα Θεοφάνεια", "Богоявление", "Epiphany")], 0,
  "15 августа — Успение Пресвятой Богородицы, официальный выходной.",
  "15 August is the Assumption of the Virgin Mary, a public holiday.", ["vc-time"])
Q("cult", "Ποιο κυπριακό προϊόν έχει καταχωριστεί ως προϊόν προστατευόμενης ονομασίας προέλευσης (ΠΟΠ) της ΕΕ;", "Какой кипрский продукт зарегистрирован в ЕС с защищённым наименованием происхождения (PDO)?", "Which Cypriot product is registered as an EU protected designation of origin (PDO)?",
  [N("Χαλλούμι", "Халуми", "Halloumi"), N("Μπακλαβάς", "Пахлава", "Baklava"), N("Φέτα", "Фета", "Feta"), N("Ταραμοσαλάτα", "Тарамасалата", "Taramosalata")], 0,
  "Халуми (по-турецки hellim) зарегистрирован как PDO в 2021 году. Фета защищена как греческий продукт.",
  "Halloumi (hellim) became an EU PDO in 2021. Feta is protected as a Greek product.", ["eu-halloumi"])
Q("cult", "Τι είναι η Κουμανδαρία;", "Что такое «Коммандария»?", "What is Commandaria?",
  [N("Παραδοσιακός γλυκός οίνος της Κύπρου", "Традиционное сладкое вино Кипра", "A traditional sweet wine of Cyprus"), N("Ένα παραδοσιακό τυρί", "Традиционный сыр", "A traditional cheese"), N("Ένα είδος δαντέλας", "Вид кружева", "A kind of lace"), N("Ένα κάστρο", "Замок", "A castle")], 0,
  "Коммандария — сладкое десертное вино из района Троодоса, один из самых известных традиционных продуктов Кипра.",
  "Commandaria is a sweet dessert wine from the Troodos foothills, one of Cyprus' best-known traditional products.", ["vc-about"], )
Q("cult", "Για ποιο παραδοσιακό προϊόν είναι γνωστό το χωριό Λεύκαρα;", "Чем известна деревня Лефкара?", "What traditional craft is the village of Lefkara known for?",
  [N("Τα λευκαρίτικα (δαντέλα) και το ασήμι", "Кружевом (лефкаритика) и серебром", "Lefkara lace (lefkaritika) and silverwork"), N("Τη ζιβανία", "Зиванией", "Zivania"), N("Το λουκούμι", "Лукумом", "Loukoumi"), N("Τα αγγεία", "Керамикой", "Pottery")], 0,
  "Лефкара (район Ларнаки) известна кружевом «лефкаритика» и изделиями из серебра; кружево внесено в список нематериального наследия ЮНЕСКО.",
  "Lefkara (Larnaca district) is known for 'lefkaritika' lace and silverwork; the lace is on UNESCO's intangible heritage list.", ["unesco-lefkara"])
Q("cult", "Σε ποια επαρχία παράγεται το περίφημο λουκούμι Γεροσκήπου;", "В каком районе делают знаменитый лукум Героскипу?", "In which district is Geroskipou loukoumi made?",
  [N("Πάφου", "Пафос", "Paphos"), N("Λάρνακας", "Ларнака", "Larnaca"), N("Λεμεσού", "Лимассол", "Limassol"), N("Αμμοχώστου", "Фамагуста", "Famagusta")], 0,
  "Героскипу — городок рядом с Пафосом, известный своим лукумом.",
  "Geroskipou is a town next to Paphos, famous for its loukoumi.", ["wiki-geroskipou"])
Q("cult", "Σε ποια πόλη γίνεται το μεγαλύτερο καρναβάλι της Κύπρου;", "В каком городе проходит самый большой карнавал Кипра?", "In which city is Cyprus' biggest carnival held?",
  [N("Λεμεσός", "Лимассол", "Limassol"), N("Λευκωσία", "Никосия", "Nicosia"), N("Πάφος", "Пафос", "Paphos"), N("Λάρνακα", "Ларнака", "Larnaca")], 0,
  "Главный карнавал острова — в Лимассоле (перед Великим постом).",
  "The island's main carnival takes place in Limassol (before Lent).", ["limassol-carnival"])
Q("cult", "Ποια είναι η Ελληνική Εθνική Επέτειος της 28ης Οκτωβρίου;", "Что отмечают 28 октября?", "What is the 28 October holiday?",
  [N("Η Επέτειος του ΟΧΙ (1940)", "Годовщина «Охи» (1940)", "The 'Ochi' anniversary (1940)"), N("Η Ημέρα Ανεξαρτησίας της Κύπρου", "День независимости Кипра", "Cyprus Independence Day"), N("Η Ημέρα της Εργασίας", "День труда", "Labour Day"), N("Η έναρξη της ΕΟΚΑ", "Начало ЭОКА", "The start of EOKA")], 0,
  "28 октября — Греческая национальная годовщина (отказ Греции от ультиматума в 1940 году), официальный выходной на Кипре.",
  "28 October is the Greek National Anniversary Day (Greece's 1940 refusal of an ultimatum), a public holiday in Cyprus.", ["vc-time"])
Q("cult", "Ποια από τις παρακάτω ημέρες είναι επίσημη αργία στην Κύπρο;", "Какой из этих дней — официальный выходной на Кипре?", "Which of these is an official public holiday in Cyprus?",
  [N("24 Δεκεμβρίου (Παραμονή Χριστουγέννων)", "24 декабря (канун Рождества)", "24 December (Christmas Eve)"), N("31 Δεκεμβρίου", "31 декабря", "31 December"), N("2 Ιανουαρίου", "2 января", "2 January"), N("27 Δεκεμβρίου", "27 декабря", "27 December")], 0,
  "В официальный список входят 24, 25 и 26 декабря. Магазины в канун Рождества и Нового года должны закрыться к 18:00.",
  "The official list includes 24, 25 and 26 December. Shops must close by 18:00 on Christmas Eve and New Year's Eve.", ["vc-time"])

# ---------------------------------------------------------------- everyday life, economy, transport, health
Q("life", "Ποιο είναι το επίσημο νόμισμα της Κύπρου;", "Какая валюта на Кипре?", "What is the official currency of Cyprus?",
  [N("Κυπριακή λίρα", "Кипрский фунт", "Cyprus pound"), N("Ευρώ", "Евро", "Euro"), N("Δολάριο", "Доллар", "Dollar"), N("Τουρκική λίρα", "Турецкая лира", "Turkish lira")], 1,
  "Евро — официальная валюта с 1 января 2008 года; кипрский фунт вышел из обращения.",
  "The euro has been the official currency since 1 January 2008; the Cyprus pound was withdrawn.", ["vc-money"])
Q("life", "Ποιος είναι ο ενιαίος αριθμός έκτακτης ανάγκης στην Κύπρο;", "Какой единый номер экстренных служб на Кипре?", "What is the single emergency number in Cyprus?",
  ["100", "112", "199", "911"], 1,
  "112 — скорая, пожарные и полиция. Жалобы на полицию принимают по номеру 1460.",
  "112 covers ambulance, fire service and police. Police complaints: 1460.", ["vc-health"])
Q("life", "Σε ποιο τηλέφωνο γίνονται παράπονα προς την Αστυνομία Κύπρου;", "По какому номеру подают жалобы в полицию Кипра?", "Which number is used for complaints to the Cyprus Police?",
  ["1460", "1441", "11892", "1498"], 0,
  "1460 — жалобы; 1498 — информация по наркотикам; 1441 — координационный центр поиска и спасения на море и в воздухе; 11892 — ночные аптеки и справочная.",
  "1460 — complaints; 1498 — drugs information; 1441 — search and rescue; 11892 — night pharmacies and directory enquiries.", ["vc-health", "vc-comm"])
Q("life", "Από ποια πλευρά του δρόμου κινούνται τα οχήματα στην Κύπρο;", "По какой стороне дороги движутся автомобили на Кипре?", "Which side of the road does traffic use in Cyprus?",
  [N("Δεξιά", "По правой", "Right"), N("Αριστερά", "По левой", "Left"), N("Εναλλάξ", "Попеременно", "Alternating"), N("Ανάλογα με την επαρχία", "Зависит от района", "Depends on the district")], 1,
  "Левостороннее движение (как в Великобритании), знаки международные, скорость — в км/ч.",
  "Traffic drives on the left (as in the UK); signs are international and speeds are in km/h.", ["vc-transport"])
Q("life", "Ποιο είναι το μέγιστο όριο ταχύτητας στους αυτοκινητόδρομους της Κύπρου;", "Каково максимальное ограничение скорости на кипрских автострадах?", "What is the maximum speed limit on Cyprus motorways?",
  ["80 χλμ./ώρα", "100 χλμ./ώρα", "110 χλμ./ώρα", "120 χλμ./ώρα"], 1,
  "Автострада — 100 км/ч (минимум 65), другие дороги — 80 км/ч, населённые пункты — 50 км/ч, если нет другого знака.",
  "Motorway 100 km/h (minimum 65), other roads 80 km/h, built-up areas 50 km/h unless signed otherwise.", ["vc-transport"])
Q("life", "Ποιο είναι το γενικό όριο ταχύτητας εντός κατοικημένων περιοχών;", "Какое общее ограничение скорости в населённых пунктах?", "What is the general speed limit in built-up areas?",
  ["30 χλμ./ώρα", "50 χλμ./ώρα", "60 χλμ./ώρα", "80 χλμ./ώρα"], 1,
  "50 км/ч, если не указано иное.", "50 km/h unless signed otherwise.", ["vc-transport"])
Q("life", "Ποιο είναι το τηλεφωνικό πρόθεμα της Κύπρου;", "Каков телефонный код Кипра?", "What is the international dialling code of Cyprus?",
  ["+30", "+357", "+90", "+44"], 1,
  "Код Кипра +357 (00357 из-за границы); номера состоят из 8 цифр.",
  "Cyprus is +357 (00357 from abroad); numbers have eight digits.", ["vc-comm"])
Q("life", "Τι ισχύει για τους σιδηροδρόμους στην Κύπρο;", "Что на Кипре с железными дорогами?", "What is the situation with railways in Cyprus?",
  [N("Δεν υπάρχει σιδηρόδρομος ούτε μετρό", "Нет ни железных дорог, ни метро", "There is no railway and no underground"), N("Υπάρχει τρένο μεταξύ Λευκωσίας και Λεμεσού", "Есть поезд Никосия — Лимассол", "A train links Nicosia and Limassol"), N("Υπάρχει μετρό στη Λευκωσία", "Есть метро в Никосии", "There is a metro in Nicosia"), N("Υπάρχει τραμ στη Λάρνακα", "Есть трамвай в Ларнаке", "There is a tram in Larnaca")], 0,
  "На Кипре нет ни поездов, ни метро: передвигаются автобусами, такси и на автомобилях.",
  "Cyprus has no trains or underground: people use buses, taxis and cars.", ["vc-transport"])
Q("life", "Ποιες είναι οι πιο θερμές περίοδοι του έτους στην Κύπρο;", "Какие месяцы на Кипре самые жаркие?", "Which months are the hottest in Cyprus?",
  [N("Ιούλιος και Αύγουστος", "Июль и август", "July and August"), N("Μάιος και Ιούνιος", "Май и июнь", "May and June"), N("Σεπτέμβριος και Οκτώβριος", "Сентябрь и октябрь", "September and October"), N("Δεκέμβριος και Ιανουάριος", "Декабрь и январь", "December and January")], 0,
  "Жаркое сухое лето — с середины мая до середины октября, самые горячие июль и август (до 38 °C на равнине), самый холодный месяц — январь; в горах Троодос зимой бывает снег.",
  "Long dry summers run from mid-May to mid-October, July and August are hottest (up to 38 °C on the plain), January is the coolest; Troodos gets snow in winter.", ["vc-climate"])
Q("life", "Τι είναι το ΓεΣΥ;", "Что такое ГеСИ (ΓεΣΥ)?", "What is GeSY (ΓεΣΥ)?",
  [N("Το Γενικό Σύστημα Υγείας", "Общая система здравоохранения", "The General Healthcare System"), N("Το Γενικό Σύστημα Υδάτων", "Общая система водоснабжения", "The General Water System"), N("Η Γενική Στατιστική Υπηρεσία", "Служба статистики", "The Statistical Service"), N("Το Γενικό Σύστημα Υπηρεσιών", "Общая система услуг", "The General Services System")], 0,
  "ГеСИ — национальная система медицинского страхования; её управляет Организация медицинского страхования (ΟΑΥ).",
  "GeSY is the national health insurance system run by the Health Insurance Organisation (HIO/ΟΑΥ).", ["gesy"])
Q("life", "Τι σημαίνει ΑΤΗΚ (Cyta);", "Как расшифровывается ΑΤΗΚ (сегодня Cyta)?", "What does ΑΤΗΚ (today Cyta) stand for?",
  [N("Αρχή Τηλεπικοινωνιών Κύπρου", "Телекоммуникационное управление Кипра", "Cyprus Telecommunications Authority"), N("Αρχή Ηλεκτρισμού Κύπρου", "Управление электроснабжения Кипра", "Electricity Authority of Cyprus"), N("Αρχή Τηλεόρασης Κύπρου", "Телевизионное управление Кипра", "Cyprus Television Authority"), N("Αρχή Τουρισμού Κύπρου", "Управление туризма Кипра", "Cyprus Tourism Authority")], 0,
  "ΑΤΗΚ — Αρχή Τηλεπικοινωνιών Κύπρου (ныне Cyta). Электроэнергию поставляет ΑΗΚ — Αρχή Ηλεκτρισμού Κύπρου. Телеком-рынок либерализован с 2003 года.",
  "ΑΤΗΚ is the Cyprus Telecommunications Authority (now Cyta). Electricity comes from ΑΗΚ, the Electricity Authority of Cyprus. Telecoms were liberalised in 2003.", ["vc-comm"])
Q("life", "Τι ισχύει για την είσοδο στην Κυπριακή Δημοκρατία μέσω των κατεχομένων;", "Что действует при въезде в Республику Кипр через оккупированные районы?", "What applies to entering the Republic of Cyprus via the occupied areas?",
  [N("Η είσοδος μέσω λιμανιών και αεροδρομίων των κατεχομένων είναι παράνομη", "Въезд через порты и аэропорты оккупированных районов незаконен", "Entering via ports or airports in the occupied areas is illegal"), N("Επιτρέπεται χωρίς έλεγχο", "Разрешён без контроля", "It is allowed without checks"), N("Επιτρέπεται μόνο με βίζα Σένγκεν", "Только со шенгенской визой", "Only with a Schengen visa"), N("Επιτρέπεται μόνο τη νύχτα", "Только ночью", "Only at night")], 0,
  "Въезд допускается через признанные порты въезда (аэропорты Ларнаки и Пафоса, порты); въезд через оккупированные районы — незаконен, а пересечение линии разграничения возможно только через официальные пункты.",
  "Entry is through recognised ports of entry (Larnaca and Paphos airports and the seaports); entry via occupied areas is illegal, and crossing the line is possible only at designated crossing points.", ["vc-entry"])
Q("life", "Ποια είναι τα συνηθισμένα ωράρια των δημόσιων υπηρεσιών;", "Каково обычное время работы государственных учреждений?", "What are the usual working days of public services?",
  [N("Δευτέρα–Παρασκευή, από 07:30–08:30 έως 15:00–16:00", "Пн–пт, с 07:30–08:30 до 15:00–16:00", "Monday–Friday, about 07:30–08:30 to 15:00–16:00"), N("Δευτέρα–Σάββατο, 09:00–21:00", "Пн–сб, 09:00–21:00", "Monday–Saturday, 09:00–21:00"), N("Καθημερινά, 24 ώρες", "Ежедневно, круглосуточно", "Daily, 24 hours"), N("Τρίτη–Κυριακή, 10:00–14:00", "Вт–вс, 10:00–14:00", "Tuesday–Sunday, 10:00–14:00")], 0,
  "Госслужбы работают с понедельника по пятницу (начало между 07:30 и 08:30, конец между 15:00 и 16:00). Магазины обычно открыты 07:00–21:00 пн–сб.",
  "Public services work Monday–Friday (opening between 07:30 and 08:30, closing between 15:00 and 16:00). Shops are usually open 07:00–21:00 Monday–Saturday.", ["vc-time"])
Q("life", "Ποια γλώσσα μιλιέται ευρέως στην Κύπρο, αν και δεν είναι επίσημη;", "Какой язык широко распространён на Кипре, хотя не является официальным?", "Which language is widely spoken in Cyprus although it is not official?",
  [N("Αγγλικά", "Английский", "English"), N("Γαλλικά", "Французский", "French"), N("Ιταλικά", "Итальянский", "Italian"), N("Ισπανικά", "Испанский", "Spanish")], 0,
  "Английский широко распространён (наследие британского периода); во внешнем туризме используют также русский, немецкий и французский.",
  "English is widely spoken; Russian, German and French are also used in tourism.", ["vc-lang"])
Q("life", "Ποια είναι η επικρατούσα θρησκεία των Ελληνοκυπρίων;", "Какова основная религия греков-киприотов?", "What is the main religion of Greek Cypriots?",
  [N("Ελληνορθόδοξη Χριστιανοσύνη", "Греко-православное христианство", "Greek Orthodox Christianity"), N("Ισλάμ", "Ислам", "Islam"), N("Ρωμαιοκαθολικισμός", "Католицизм", "Roman Catholicism"), N("Ιουδαϊσμός", "Иудаизм", "Judaism")], 0,
  "Большинство греков-киприотов — греко-православные; есть общины армян, маронитов и католиков. Турко-киприоты в основном мусульмане. Три религиозные группы имеют представителей в Палате.",
  "Most Greek Cypriots are Greek Orthodox; Armenians, Maronites and Roman Catholics are also represented. Turkish Cypriots are mostly Muslim. The three religious groups have representatives in the House.", ["vc-lang", "cbn-speaker"])
Q("life", "Πόσο διαρκεί συνήθως το κύριο θερινό διάστημα (ξηρό καλοκαίρι) στην Κύπρο;", "Сколько длится сухое лето на Кипре?", "How long is the long dry summer in Cyprus?",
  [N("Από τα μέσα Μαΐου έως τα μέσα Οκτωβρίου", "С середины мая до середины октября", "Mid-May to mid-October"), N("Από τον Ιούνιο έως τον Αύγουστο μόνο", "Только июнь–август", "June to August only"), N("Από τον Μάρτιο έως τον Νοέμβριο", "С марта по ноябрь", "March to November"), N("Όλο τον χρόνο", "Круглый год", "All year")], 0,
  "Лето с середины мая до середины октября, зима мягкая (декабрь–февраль), между ними короткие весна и осень.",
  "Summer runs from mid-May to mid-October; winters are mild (December–February) with short spring and autumn.", ["vc-climate"])
Q("life", "Ποιος είναι ο αριθμός για τα νυχτερινά φαρμακεία και την τηλεφωνική πληροφόρηση;", "Какой номер у ночных аптек и справочной?", "Which number gives night pharmacies and directory enquiries?",
  ["11892", "1460", "1498", "112"], 0,
  "11892 — ночные аптеки и справочная 24 часа.", "11892 — night pharmacies and 24-hour directory enquiries.", ["vc-health", "vc-comm"])
