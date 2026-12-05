# -*- coding: utf-8 -*-
"""Trust pages: About, Editorial policy, Terms of use and Contact (en, ru, el).

Every sentence here describes something the site really does or something that is
generic. The site is published by the CyNews 24 editorial team. There is no named
editor, no company registration and no public postal address; readers reach the team
by email or by a form. source/publisher.json stays empty unless real details are later
provided, and those fields are shown only when they are filled.
Each page is {"t": title, "d": meta description, "sections": [(heading, [paragraphs])]}.
"""

_PHOTOS_EN = ("Photographs are real pictures under open licences that allow commercial use and adaptation — CC0, CC BY or CC BY-SA, "
              "from Wikimedia Commons, Unsplash or Pexels. They are never taken from news sites. Each picture is credited with its author, "
              "source and licence and links to the original file. Where the licence is CC BY-SA, the cropped and watermarked version stays "
              "under that same licence. A picture shows the place or subject of a story; it is not a photograph of a person named in the "
              "article unless the credit says so.")
_PHOTOS_RU = ("Фотографии — настоящие снимки по открытым лицензиям, которые разрешают коммерческое использование и переработку: CC0, CC BY или CC BY-SA, "
              "с Wikimedia Commons, Unsplash или Pexels. Мы не берём фотографии с новостных сайтов. У каждого снимка указаны автор, источник и лицензия "
              "и есть ссылка на оригинал. Если лицензия CC BY-SA, кадрированная версия с водяным знаком остаётся под той же лицензией. Снимок показывает "
              "место или тему материала и не является фотографией человека, названного в тексте, если это прямо не сказано в подписи.")
_PHOTOS_EL = ("Οι φωτογραφίες είναι πραγματικές εικόνες με ανοιχτές άδειες που επιτρέπουν εμπορική χρήση και προσαρμογή — CC0, CC BY ή CC BY-SA, "
              "από το Wikimedia Commons, το Unsplash ή το Pexels. Δεν λαμβάνονται ποτέ από ειδησεογραφικούς ιστότοπους. Κάθε εικόνα αναφέρει δημιουργό, "
              "πηγή και άδεια και συνδέεται με το πρωτότυπο αρχείο. Όταν η άδεια είναι CC BY-SA, η περικομμένη εκδοχή με υδατογράφημα μένει υπό την ίδια άδεια. "
              "Μια εικόνα δείχνει τον τόπο ή το θέμα ενός άρθρου· δεν είναι φωτογραφία προσώπου που ονομάζεται στο κείμενο, εκτός αν το γράφει η λεζάντα.")

ABOUT = {
 "en": dict(t="About CyNews 24",
  d="CyNews 24 is an independent Cyprus news digest and practical-guide site in Russian, English and Greek, based in Cyprus.",
  sections=[
   ("Who we are", ["CyNews 24 is an independent Cyprus news digest and practical-guide site. It is published in Russian, English and Greek. Most stories and guides are available in all three languages; where a translation is not ready yet, the page in that language shows the text of the original language until it is. The site is based in Cyprus. CyNews 24 is not affiliated with the outlets or authorities it mentions."]),
   ("What you will find here", ["News: short, plain-language summaries of public reporting and official announcements about Cyprus, written in our own words.",
                                "Guides: longer explainers for people who live in, move to or buy in Cyprus, on residence, tax, banking, property, healthcare, schools and driving. A guide is built from the published pages and figures of the body that sets the rule, and it says where a figure is not published.",
                                "Events: a list of confirmed upcoming events."]),
   ("Mission", ["Our mission is to give readers a clear briefing of what is happening in Cyprus, and what rules apply to daily life here, in the language they read. We select distinct, newsworthy reports, rewrite them so the same facts can be read in Russian, English and Greek, and link a story to the related guide or earlier coverage so a reader can see the background."]),
   ("Coverage", ["We cover Cyprus politics, the economy, real estate and planning, society, tourism, sport, and world news with a Cyprus connection. We do not publish every brief: a story has to be distinct and newsworthy. A section with only a few stories is not promoted until there are enough to be useful."]),
   ("CyNews 24 Editorial Team", ["Stories carry the byline CyNews 24 Editorial Team. We do not use individual reporter bylines, and this page does not name members of staff. For editorial questions, corrections or tips, email cynews24@gmail.com."]),
   ("How stories are produced", ["We follow reporting from Cypriot and international outlets and official publications and write each article as an original rewritten summary. Facts come only from those reports and publications. We do not invent numbers, quotes or events. The text says in words where a claim comes from, for example “police said” or “according to the Statistical Service”. Some older stories also list their sources in a Sources box. The full method, including how we check figures and handle corrections, is on the editorial policy page.", _PHOTOS_EN]),
   ("Contact", ["The site is based in Cyprus. To reach the CyNews 24 editorial team, email cynews24@gmail.com or use the contact page. Advertising enquiries use the advertising page. Editorial standards are set out in the editorial policy, the rules for using the site in the terms of use, and the contact form in the privacy policy."])]),
 "ru": dict(t="О проекте CyNews 24",
  d="CyNews 24 — независимый дайджест новостей Кипра и практические гиды на русском, английском и греческом. Сайт базируется на Кипре.",
  sections=[
   ("Кто мы", ["CyNews 24 — независимый дайджест новостей Кипра и сайт практических гидов. Сайт выходит на русском, английском и греческом языках. Большинство материалов и гидов доступно на всех трёх; если перевод ещё не готов, страница на этом языке до его появления показывает текст на языке оригинала. Сайт базируется на Кипре. CyNews 24 не связан с изданиями и ведомствами, которые упоминает."]),
   ("Что здесь есть", ["Новости: короткие понятные пересказы публичных публикаций и официальных сообщений о Кипре, написанные своими словами.",
                       "Гиды: развёрнутые материалы для тех, кто живёт на Кипре, переезжает или покупает здесь жильё: резидентство, налоги, банки, недвижимость, медицина, школы и вождение. Гид строится на опубликованных страницах и цифрах ведомства, которое устанавливает правило, и прямо говорит, если какая-то цифра не опубликована.",
                       "Мероприятия: список подтверждённых предстоящих событий."]),
   ("Задача", ["Наша задача — давать читателю ясную картину того, что происходит на Кипре и какие правила действуют в повседневной жизни, на том языке, на котором он читает. Мы отбираем отдельные стоящие новости, переписываем их так, чтобы одни и те же факты можно было прочитать по-русски, по-английски и по-гречески, и связываем новость с гидом по теме или прежними материалами, чтобы читатель видел предысторию."]),
   ("О чём мы пишем", ["Мы освещаем политику Кипра, экономику, недвижимость и градостроительство, общество, туризм, спорт и мировые новости, связанные с Кипром. Мы публикуем не каждую заметку: материал должен быть отдельной и значимой новостью. Раздел, в котором пока мало материалов, мы не продвигаем, пока их не станет достаточно для пользы читателю."]),
   ("Редакционная группа CyNews 24", ["Материалы выходят с подписью «Редакционная группа CyNews 24». Мы не ставим подписи отдельных корреспондентов, и на этой странице нет имён сотрудников. Вопросы редакции, поправки и сообщения присылайте на cynews24@gmail.com."]),
   ("Как готовятся материалы", ["Мы следим за публикациями кипрских и международных изданий и официальными документами и пишем каждый материал как оригинальный пересказ. Факты берутся только из этих публикаций и документов. Мы не выдумываем цифры, цитаты и события. Откуда взято утверждение, сказано в тексте словами, например «сообщили в полиции» или «по данным Статистической службы». У части более ранних материалов есть также блок «Источники». Полный порядок работы, в том числе проверка цифр и исправление ошибок, изложен на странице редакционной политики.", _PHOTOS_RU]),
   ("Контакты", ["Сайт базируется на Кипре. Связаться с редакционной группой CyNews 24 можно по адресу cynews24@gmail.com или через страницу контактов. Запросы о рекламе — на странице рекламы. Редакционные правила изложены в редакционной политике, правила пользования сайтом — в условиях использования, а контактная форма описана в политике конфиденциальности."])]),
 "el": dict(t="Σχετικά με το CyNews 24",
  d="Το CyNews 24 είναι ανεξάρτητη σύνοψη ειδήσεων Κύπρου και πρακτικοί οδηγοί, στα ρωσικά, αγγλικά και ελληνικά, με έδρα την Κύπρο.",
  sections=[
   ("Ποιοι είμαστε", ["Το CyNews 24 είναι ανεξάρτητη σύνοψη ειδήσεων Κύπρου και ιστότοπος πρακτικών οδηγών. Εκδίδεται στα ρωσικά, αγγλικά και ελληνικά. Τα περισσότερα άρθρα και οι οδηγοί υπάρχουν και στις τρεις γλώσσες· όπου η μετάφραση δεν είναι ακόμη έτοιμη, η σελίδα σε εκείνη τη γλώσσα δείχνει το κείμενο της αρχικής γλώσσας μέχρι να υπάρξει. Ο ιστότοπος έχει έδρα την Κύπρο. Το CyNews 24 δεν συνδέεται με τα μέσα ή τις αρχές που αναφέρει."]),
   ("Τι θα βρείτε εδώ", ["Ειδήσεις: σύντομες, απλές συνόψεις δημόσιων ρεπορτάζ και επίσημων ανακοινώσεων για την Κύπρο, γραμμένες με δικά μας λόγια.",
                         "Οδηγοί: εκτενέστερα κείμενα για όσους ζουν, μετακομίζουν ή αγοράζουν στην Κύπρο, για διαμονή, φόρους, τράπεζες, ακίνητα, υγεία, σχολεία και οδήγηση. Ένας οδηγός βασίζεται στις δημοσιευμένες σελίδες και τα στοιχεία του φορέα που ορίζει τον κανόνα και λέει ρητά όταν ένα στοιχείο δεν έχει δημοσιευτεί.",
                         "Εκδηλώσεις: κατάλογος επιβεβαιωμένων επερχόμενων εκδηλώσεων."]),
   ("Αποστολή", ["Αποστολή μας είναι να δίνουμε στον αναγνώστη καθαρή εικόνα για όσα συμβαίνουν στην Κύπρο και για τους κανόνες της καθημερινής ζωής εδώ, στη γλώσσα που διαβάζει. Επιλέγουμε διακριτές, άξιες είδηση αναφορές, τις αναδιατυπώνουμε ώστε τα ίδια γεγονότα να διαβάζονται στα ρωσικά, αγγλικά και ελληνικά, και συνδέουμε μια είδηση με τον σχετικό οδηγό ή με προηγούμενο ρεπορτάζ ώστε ο αναγνώστης να βλέπει το ιστορικό πλαίσιο."]),
   ("Θεματολογία", ["Καλύπτουμε πολιτική της Κύπρου, οικονομία, ακίνητα και πολεοδομία, κοινωνία, τουρισμό, αθλητισμό και διεθνείς ειδήσεις με σχέση με την Κύπρο. Δεν δημοσιεύουμε κάθε σύντομη είδηση: πρέπει να είναι διακριτή και σημαντική. Μια ενότητα με λίγα άρθρα δεν προβάλλεται μέχρι να υπάρξουν αρκετά ώστε να είναι χρήσιμη."]),
   ("Συντακτική ομάδα CyNews 24", ["Τα άρθρα φέρουν την υπογραφή «Συντακτική ομάδα CyNews 24». Δεν χρησιμοποιούμε υπογραφές μεμονωμένων ρεπόρτερ και η σελίδα αυτή δεν κατονομάζει μέλη του προσωπικού. Για συντακτικά ερωτήματα, διορθώσεις ή πληροφορίες γράψτε στο cynews24@gmail.com."]),
   ("Πώς παράγονται τα άρθρα", ["Παρακολουθούμε ρεπορτάζ κυπριακών και διεθνών μέσων και επίσημες δημοσιεύσεις και γράφουμε κάθε άρθρο ως πρωτότυπη αναδιατυπωμένη σύνοψη. Τα στοιχεία προέρχονται μόνο από αυτά τα ρεπορτάζ και τις δημοσιεύσεις. Δεν επινοούμε αριθμούς, δηλώσεις ή γεγονότα. Το κείμενο λέει με λέξεις από πού προέρχεται ένας ισχυρισμός, για παράδειγμα «ανέφερε η αστυνομία» ή «σύμφωνα με την Στατιστική Υπηρεσία». Ορισμένα παλαιότερα άρθρα παραθέτουν επιπλέον τις πηγές τους σε πλαίσιο Πηγές. Η πλήρης μέθοδος, μαζί με τον έλεγχο των αριθμών και τον χειρισμό διορθώσεων, υπάρχει στη σελίδα συντακτικής πολιτικής.", _PHOTOS_EL]),
   ("Επικοινωνία", ["Ο ιστότοπος έχει έδρα την Κύπρο. Για επικοινωνία με τη συντακτική ομάδα του CyNews 24, γράψτε στο cynews24@gmail.com ή χρησιμοποιήστε τη σελίδα επικοινωνίας. Τα διαφημιστικά αιτήματα περνούν από τη σελίδα διαφήμισης. Τα συντακτικά πρότυπα ορίζονται στη συντακτική πολιτική, οι κανόνες χρήσης στους όρους χρήσης και η φόρμα επικοινωνίας στην πολιτική απορρήτου."])]),
}

POLICY = {
 "en": dict(t="Editorial policy and corrections",
  d="How CyNews 24 reports and checks stories, attributes claims, separates advertising from news, labels illustrations and handles corrections.",
  sections=[
   ("Accuracy", ["We publish facts that appear in the reports and official publications we rewrite. We do not invent quotes, statistics or events. If sources disagree, we say so or we do not treat the point as settled."]),
   ("How stories are reported and verified", [
      "A news story starts from a published report or an official announcement. We rewrite it in our own words; we do not copy it. Names, numbers, dates and quotations are checked against that original before a story is published, and a claim that only one report makes is attributed to it.",
      "A guide starts from the official pages of the body that sets the rule, such as a ministry, a department, a regulator or the law itself, and from published figures. Where a number is not published, the guide says so instead of estimating. The page shows an Updated time when it changes.",
      "We do not publish unverified rumours, and we do not publish paid material as news."]),
   ("Attribution", ["The text of a story says in words where a claim comes from, for example “police said” or “according to the Statistical Service”. Some older stories also list their sources in a Sources box. The article is a rewritten summary, not a copy of those reports. Naming an outlet is not an endorsement, and it does not mean that outlet wrote our text."]),
   ("Corrections", ["If you believe a story is wrong, email cynews24@gmail.com with the article URL, the passage and the correction. We review the request. When a correction is needed, we change the article and its updated time. A correction is not removed because it is inconvenient."]),
   ("Photographs and illustrations", ["Photographs are used under open licences and credited with author, source and licence. An image that is an illustration and not a photograph is labelled as an illustration."]),
   ("Advertising is separate from news", ["Sponsored or paid material is labelled and kept separate from newsroom reporting. Advertising enquiries go through the advertising page and are not handled as news. Rates are available on request. The site loads Google AdSense so that Google can show ads; Google chooses the ads, and the editors do not change what they write because of them."]),
   ("Affiliate links", ["Some practical guides link to commercial partners such as an insurer or a security service. Those links are labelled, and the affiliate disclosure page explains them. A partner link is not a news story, and it is not a statement of a price or of what a policy covers. The guide does not invent prices, limits or statistics."]),
   ("Contact the newsroom", ["Editorial questions and correction requests: cynews24@gmail.com. The site is based in Cyprus."])]),
 "ru": dict(t="Редакционная политика и поправки",
  d="Как CyNews 24 готовит и проверяет материалы, указывает происхождение утверждений, отделяет рекламу от новостей, помечает иллюстрации и исправляет ошибки.",
  sections=[
   ("Точность", ["Мы публикуем факты, которые есть в публикациях и официальных документах, которые пересказываем. Мы не выдумываем цитаты, статистику и события. Если источники расходятся, мы так и пишем или не подаём спорное как установленное."]),
   ("Как мы готовим и проверяем материалы", [
      "Новость начинается с опубликованного сообщения или официального заявления. Мы пересказываем его своими словами и не копируем. Имена, цифры, даты и цитаты сверяются с оригиналом до публикации, а утверждение, которое приводит только одно издание, мы приписываем ему.",
      "Гид начинается с официальных страниц ведомства, которое устанавливает правило: министерства, департамента, регулятора или самого закона, и с опубликованных цифр. Если цифра не опубликована, гид так и говорит и не подставляет оценку. При изменении страницы виден блок «Обновлено».",
      "Мы не публикуем непроверенные слухи и не выдаём оплаченные материалы за новости."]),
   ("Указание происхождения сведений", ["В тексте словами сказано, откуда взято утверждение, например «сообщили в полиции» или «по данным Статистической службы». У части более ранних материалов есть также блок «Источники». Текст — пересказ, а не копия этих публикаций. Упоминание издания не означает поддержки и не означает, что текст написало это издание."]),
   ("Поправки", ["Если вы считаете, что в материале ошибка, напишите на cynews24@gmail.com: укажите адрес страницы, фрагмент и поправку. Мы рассматриваем обращение. Если поправка нужна, мы меняем материал и время его обновления. Поправку не снимают из-за того, что она неудобна."]),
   ("Фотографии и иллюстрации", ["Фотографии используются по открытым лицензиям, с указанием автора, источника и лицензии. Изображение, которое является иллюстрацией, а не фотографией, помечено как иллюстрация."]),
   ("Реклама отделена от новостей", ["Спонсорские и оплаченные материалы помечаются и отделены от редакционных новостей. Запросы о рекламе идут через страницу рекламы и не оформляются как новости. Стоимость — по запросу. Сайт подключает Google AdSense, чтобы Google мог показывать объявления; объявления выбирает Google, и редакция не меняет текст из-за них."]),
   ("Партнёрские ссылки", ["В некоторых практических материалах есть ссылки на коммерческих партнёров, например на страховщика или сервис защиты данных. Такие ссылки помечены, а страница о партнёрских ссылках объясняет, как они устроены. Партнёрская ссылка — не новость и не утверждение о цене или о составе покрытия. Материал не выдумывает цены, лимиты и статистику."]),
   ("Связь с редакцией", ["Вопросы редакции и просьбы об исправлении: cynews24@gmail.com. Сайт базируется на Кипре."])]),
 "el": dict(t="Συντακτική πολιτική και διορθώσεις",
  d="Πώς το CyNews 24 γράφει και ελέγχει τα άρθρα, αποδίδει ισχυρισμούς, διαχωρίζει τη διαφήμιση από τις ειδήσεις, επισημαίνει εικονογραφήσεις και χειρίζεται διορθώσεις.",
  sections=[
   ("Ακρίβεια", ["Δημοσιεύουμε γεγονότα που εμφανίζονται στα ρεπορτάζ και τις επίσημες δημοσιεύσεις που αναδιατυπώνουμε. Δεν επινοούμε δηλώσεις, στατιστικά ή γεγονότα. Αν οι πηγές διαφωνούν, το λέμε ή δεν παρουσιάζουμε το σημείο ως δεδομένο."]),
   ("Πώς γράφονται και ελέγχονται τα άρθρα", [
      "Μια είδηση ξεκινά από δημοσιευμένο ρεπορτάζ ή επίσημη ανακοίνωση. Την αναδιατυπώνουμε με δικά μας λόγια· δεν την αντιγράφουμε. Ονόματα, αριθμοί, ημερομηνίες και δηλώσεις ελέγχονται με το πρωτότυπο πριν από τη δημοσίευση, και ένας ισχυρισμός που τον κάνει μόνο ένα ρεπορτάζ αποδίδεται σε αυτό.",
      "Ένας οδηγός ξεκινά από τις επίσημες σελίδες του φορέα που ορίζει τον κανόνα, όπως υπουργείο, τμήμα, ρυθμιστική αρχή ή ο ίδιος ο νόμος, και από δημοσιευμένα στοιχεία. Όπου ένας αριθμός δεν έχει δημοσιευτεί, ο οδηγός το λέει αντί να υπολογίζει εκτίμηση. Η σελίδα δείχνει ώρα ενημέρωσης όταν αλλάζει.",
      "Δεν δημοσιεύουμε ανεπιβεβαίωτες φήμες και δεν δημοσιεύουμε πληρωμένο υλικό ως είδηση."]),
   ("Απόδοση πηγών", ["Το κείμενο λέει με λέξεις από πού προέρχεται ένας ισχυρισμός, για παράδειγμα «ανέφερε η αστυνομία» ή «σύμφωνα με την Στατιστική Υπηρεσία». Ορισμένα παλαιότερα άρθρα παραθέτουν επιπλέον τις πηγές τους σε πλαίσιο Πηγές. Το άρθρο είναι αναδιατυπωμένη σύνοψη, όχι αντίγραφο εκείνων των ρεπορτάζ. Η αναφορά σε ένα μέσο δεν είναι εύνοια και δεν σημαίνει ότι εκείνο έγραψε το κείμενό μας."]),
   ("Διορθώσεις", ["Αν πιστεύετε ότι ένα άρθρο έχει λάθος, στείλτε email στο cynews24@gmail.com με τη διεύθυνση του άρθρου, το απόσπασμα και τη διόρθωση. Εξετάζουμε το αίτημα. Όταν χρειάζεται διόρθωση, αλλάζουμε το άρθρο και την ώρα ενημέρωσής του. Μια διόρθωση δεν αποσύρεται επειδή είναι άβολη."]),
   ("Φωτογραφίες και εικονογραφήσεις", ["Οι φωτογραφίες χρησιμοποιούνται με ανοιχτές άδειες και αναφέρουν δημιουργό, πηγή και άδεια. Μια εικόνα που είναι εικονογράφηση και όχι φωτογραφία επισημαίνεται ως εικονογράφηση."]),
   ("Η διαφήμιση είναι χωριστά από τις ειδήσεις", ["Το χορηγούμενο ή πληρωμένο υλικό επισημαίνεται και μένει χωριστά από το ρεπορτάζ. Τα διαφημιστικά αιτήματα περνούν από τη σελίδα διαφήμισης και δεν αντιμετωπίζονται ως ειδήσεις. Οι τιμές δίνονται κατόπιν αιτήματος. Ο ιστότοπος φορτώνει το Google AdSense ώστε η Google να εμφανίζει διαφημίσεις· τις διαφημίσεις τις επιλέγει η Google και η σύνταξη δεν αλλάζει όσα γράφει εξαιτίας τους."]),
   ("Σύνδεσμοι συνεργατών", ["Ορισμένοι πρακτικοί οδηγοί παραπέμπουν σε εμπορικούς συνεργάτες, για παράδειγμα σε έναν ασφαλιστή ή σε μια υπηρεσία προστασίας δεδομένων. Οι σύνδεσμοι επισημαίνονται, και η σελίδα γνωστοποίησης εξηγεί πώς λειτουργούν. Ένας σύνδεσμος συνεργάτη δεν είναι είδηση και δεν δηλώνει τιμή ή τι καλύπτει ένα συμβόλαιο. Ο οδηγός δεν επινοεί τιμές, όρια ή στατιστικά."]),
   ("Επικοινωνία με τη σύνταξη", ["Συντακτικά ερωτήματα και αιτήματα διόρθωσης: cynews24@gmail.com. Ο ιστότοπος έχει έδρα την Κύπρο."])]),
}

TERMS = {
 "en": dict(t="Terms of use",
  d="The rules for using CyNews 24: general information only, how the content and photographs may be used, links, and limits of responsibility.",
  sections=[
   ("General information, not advice", ["CyNews 24 publishes news summaries and practical guides. They are general information. They are not legal, tax, financial, immigration, medical or other professional advice, and they do not replace the official page of the authority that applies a rule or a professional who knows your case."]),
   ("Accuracy and change", ["We work to keep the site accurate, and the editorial policy explains how. Rules, rates and deadlines in Cyprus change, and a page shows when it was published and updated. Check the current official source before you act on a figure or a date."]),
   ("Our content", ["Unless a page says otherwise, the text of CyNews 24 is published by CyNews 24. You may link to any page. Please do not republish whole articles or guides without asking us first. Photographs keep their own licence, which is shown in the credit under each picture."]),
   ("Links to other sites and partners", ["A link to another site is not an endorsement, and we are not responsible for that site. Partner and affiliate links are labelled and explained on the affiliate disclosure page. The site also loads Google AdSense; the cookie policy explains how your choice about cookies is handled."]),
   ("Forms and messages", ["If you send a message or fill in a form, the privacy policy explains what happens to your details. Please send only what is needed to answer your question."]),
   ("Limits of responsibility", ["The site is provided as it is. To the extent the law allows, CyNews 24 and its publisher are not responsible for a decision you make or a loss you suffer by relying on the site instead of checking the official source."]),
   ("Changes to these terms", ["If these terms change, the new text replaces this page. Questions about them: cynews24@gmail.com."])]),
 "ru": dict(t="Условия использования",
  d="Правила пользования CyNews 24: только общая информация, как можно использовать тексты и фотографии, ссылки и пределы ответственности.",
  sections=[
   ("Общая информация, а не консультация", ["CyNews 24 публикует пересказы новостей и практические гиды. Это общая информация. Она не является юридической, налоговой, финансовой, иммиграционной, медицинской или иной профессиональной консультацией и не заменяет официальную страницу ведомства, которое применяет правило, или специалиста, знающего вашу ситуацию."]),
   ("Точность и изменения", ["Мы стараемся, чтобы сайт был точным, а как именно, объясняет редакционная политика. Правила, ставки и сроки на Кипре меняются, а на странице указано, когда она опубликована и обновлена. Перед тем как действовать по цифре или дате, проверьте актуальный официальный источник."]),
   ("Наши материалы", ["Если на странице не указано иное, тексты CyNews 24 публикует CyNews 24. Ссылаться на любую страницу можно. Просим не перепечатывать материалы и гиды целиком без нашего согласия. У фотографий своя лицензия, она указана в подписи под снимком."]),
   ("Ссылки на другие сайты и партнёров", ["Ссылка на другой сайт не означает поддержки, и мы не отвечаем за этот сайт. Партнёрские ссылки помечены и объяснены на странице о партнёрских ссылках. Сайт также подключает Google AdSense; как учитывается ваш выбор по cookie, объясняет политика cookie."]),
   ("Формы и сообщения", ["Если вы отправляете сообщение или заполняете форму, политика конфиденциальности объясняет, что происходит с вашими данными. Присылайте только то, что нужно для ответа на ваш вопрос."]),
   ("Пределы ответственности", ["Сайт предоставляется «как есть». В пределах, допустимых законом, CyNews 24 и издатель не отвечают за решение, которое вы приняли, или убыток, который вы понесли, положившись на сайт вместо проверки официального источника."]),
   ("Изменения условий", ["Если условия изменятся, новый текст заменит эту страницу. Вопросы по ним: cynews24@gmail.com."])]),
 "el": dict(t="Όροι χρήσης",
  d="Οι κανόνες χρήσης του CyNews 24: μόνο γενική πληροφόρηση, πώς μπορούν να χρησιμοποιηθούν τα κείμενα και οι φωτογραφίες, σύνδεσμοι και όρια ευθύνης.",
  sections=[
   ("Γενική πληροφόρηση, όχι συμβουλή", ["Το CyNews 24 δημοσιεύει συνόψεις ειδήσεων και πρακτικούς οδηγούς. Είναι γενική πληροφόρηση. Δεν αποτελεί νομική, φορολογική, χρηματοοικονομική, μεταναστευτική, ιατρική ή άλλη επαγγελματική συμβουλή και δεν αντικαθιστά την επίσημη σελίδα της αρχής που εφαρμόζει έναν κανόνα ή έναν επαγγελματία που γνωρίζει την περίπτωσή σας."]),
   ("Ακρίβεια και αλλαγές", ["Φροντίζουμε ο ιστότοπος να είναι ακριβής και η συντακτική πολιτική εξηγεί πώς. Οι κανόνες, οι συντελεστές και οι προθεσμίες στην Κύπρο αλλάζουν, και κάθε σελίδα δείχνει πότε δημοσιεύτηκε και ενημερώθηκε. Ελέγξτε την τρέχουσα επίσημη πηγή πριν ενεργήσετε με βάση ένα ποσό ή μια ημερομηνία."]),
   ("Το περιεχόμενό μας", ["Εκτός αν μια σελίδα λέει διαφορετικά, τα κείμενα του CyNews 24 δημοσιεύονται από το CyNews 24. Μπορείτε να συνδεθείτε με οποιαδήποτε σελίδα. Παρακαλούμε μην αναδημοσιεύετε ολόκληρα άρθρα ή οδηγούς χωρίς να ρωτήσετε πρώτα. Οι φωτογραφίες έχουν τη δική τους άδεια, που αναγράφεται στη λεζάντα κάτω από κάθε εικόνα."]),
   ("Σύνδεσμοι σε άλλους ιστότοπους και συνεργάτες", ["Ένας σύνδεσμος σε άλλον ιστότοπο δεν είναι εύνοια και δεν ευθυνόμαστε για εκείνον τον ιστότοπο. Οι σύνδεσμοι συνεργατών επισημαίνονται και εξηγούνται στη σελίδα γνωστοποίησης. Ο ιστότοπος φορτώνει επίσης το Google AdSense· η πολιτική cookies εξηγεί πώς χειριζόμαστε την επιλογή σας για τα cookies."]),
   ("Φόρμες και μηνύματα", ["Αν στείλετε μήνυμα ή συμπληρώσετε φόρμα, η πολιτική απορρήτου εξηγεί τι γίνεται με τα στοιχεία σας. Στείλτε μόνο ό,τι χρειάζεται για να απαντήσουμε στο ερώτημά σας."]),
   ("Όρια ευθύνης", ["Ο ιστότοπος παρέχεται «ως έχει». Στο μέτρο που επιτρέπει ο νόμος, το CyNews 24 και η εκδότρια δεν ευθύνονται για απόφαση που παίρνετε ή ζημία που υφίστασθε στηριζόμενοι στον ιστότοπο αντί να ελέγξετε την επίσημη πηγή."]),
   ("Αλλαγές στους όρους", ["Αν αλλάξουν οι όροι, το νέο κείμενο αντικαθιστά αυτή τη σελίδα. Ερωτήματα: cynews24@gmail.com."])]),
}

CONTACT = {
 "en": dict(t="Contact CyNews 24",
  d="How to reach the CyNews 24 newsroom: corrections, tips, general questions, advertising and property enquiries.",
  sections=[
   ("Newsroom, corrections and tips", ["Email cynews24@gmail.com. For a correction, send the page address, the passage you think is wrong and what you believe is correct; the editorial policy explains what happens next. For a tip, say what happened, where and when, and how we can check it."]),
   ("Advertising", ["Advertising and partnership enquiries use the advertising page, which has the formats and the form. Advertising is kept separate from news."]),
   ("Property consultation", ["If you want to talk about buying, renting or selling in Cyprus, use the property consultation page. It is a request for a conversation, not a valuation or an offer."]),
   ("The editorial team", ["Stories are published by the CyNews 24 editorial team. The site is based in Cyprus. There is no public postal address. Write to cynews24@gmail.com or use the forms linked on this page. More about the site is on the about page, and the rules for using it are in the terms of use."]),
   ("Your data", ["The privacy policy explains what happens to your message and to the details you enter in a form."])]),
 "ru": dict(t="Контакты CyNews 24",
  d="Как связаться с редакцией CyNews 24: поправки, подсказки, общие вопросы, реклама и вопросы о недвижимости.",
  sections=[
   ("Редакция, поправки и подсказки", ["Пишите на cynews24@gmail.com. Для поправки пришлите адрес страницы, фрагмент, который вы считаете неверным, и то, что, по-вашему, верно; что происходит дальше, объясняет редакционная политика. Для подсказки напишите, что случилось, где и когда и как мы можем это проверить."]),
   ("Реклама", ["Запросы о рекламе и партнёрстве — на странице рекламы, где есть форматы и форма. Реклама отделена от новостей."]),
   ("Консультация по недвижимости", ["Если вы хотите обсудить покупку, аренду или продажу на Кипре, используйте страницу консультации по недвижимости. Это просьба о разговоре, а не оценка и не предложение."]),
   ("Редакционная группа", ["Материалы публикует редакционная группа CyNews 24. Сайт базируется на Кипре. Публичного почтового адреса нет. Пишите на cynews24@gmail.com или используйте формы, указанные на этой странице. Подробнее о сайте — на странице «О проекте», правила пользования — в условиях использования."]),
   ("Ваши данные", ["Политика конфиденциальности объясняет, что происходит с вашим сообщением и с данными, которые вы вводите в форму."])]),
 "el": dict(t="Επικοινωνία με το CyNews 24",
  d="Πώς να επικοινωνήσετε με τη σύνταξη του CyNews 24: διορθώσεις, πληροφορίες, γενικά ερωτήματα, διαφήμιση και ερωτήματα για ακίνητα.",
  sections=[
   ("Σύνταξη, διορθώσεις και πληροφορίες", ["Γράψτε στο cynews24@gmail.com. Για διόρθωση, στείλτε τη διεύθυνση της σελίδας, το απόσπασμα που θεωρείτε λάθος και ό,τι πιστεύετε ότι είναι σωστό· η συντακτική πολιτική εξηγεί τι ακολουθεί. Για πληροφορία, γράψτε τι έγινε, πού και πότε, και πώς μπορούμε να το ελέγξουμε."]),
   ("Διαφήμιση", ["Τα αιτήματα διαφήμισης και συνεργασίας περνούν από τη σελίδα διαφήμισης, που έχει τις μορφές και τη φόρμα. Η διαφήμιση είναι χωριστά από τις ειδήσεις."]),
   ("Συμβουλευτική για ακίνητα", ["Αν θέλετε να συζητήσετε αγορά, ενοικίαση ή πώληση στην Κύπρο, χρησιμοποιήστε τη σελίδα συμβουλευτικής για ακίνητα. Είναι αίτημα για συζήτηση, όχι εκτίμηση ούτε προσφορά."]),
   ("Η συντακτική ομάδα", ["Τα άρθρα δημοσιεύονται από τη συντακτική ομάδα του CyNews 24. Ο ιστότοπος έχει έδρα την Κύπρο. Δεν υπάρχει δημόσια ταχυδρομική διεύθυνση. Γράψτε στο cynews24@gmail.com ή χρησιμοποιήστε τις φόρμες που συνδέονται σε αυτή τη σελίδα. Περισσότερα για τον ιστότοπο στη σελίδα «Σχετικά» και οι κανόνες χρήσης στους όρους χρήσης."]),
   ("Τα δεδομένα σας", ["Η πολιτική απορρήτου εξηγεί τι γίνεται με το μήνυμά σας και με τα στοιχεία που εισάγετε σε μια φόρμα."])]),
}

TEAM = {
 "en": dict(t="CyNews 24 Editorial Team",
  d="The CyNews 24 editorial team, based in Cyprus: what it covers, how stories are rewritten and checked, and how to request a correction.",
  kw=["CyNews 24 Editorial Team", "Cyprus newsroom", "editorial team", "Cyprus news", "fact checking", "corrections"],
  sections=[
   ("Who the team is", [
      "CyNews 24 is published by the CyNews 24 editorial team, based in Cyprus. Every story and guide carries that byline. The site does not name individual reporters or members of staff, and it does not publish a public postal address or a phone number. Readers reach the newsroom by email or through the contact page."]),
   ("What we cover", [
      "The team reports Cyprus news in Russian, English and Greek: politics, the economy, real estate and planning, society, tourism, sport, and world news with a Cyprus connection. It also publishes longer practical guides for people who live in, move to or buy in Cyprus, on residence, tax, banking, property, healthcare, schools and driving.",
      "A story has to be distinct and newsworthy; the site does not publish every brief. CyNews 24 is not affiliated with the outlets or authorities it mentions."]),
   ("Sources", [
      "A news story starts from a published report or an official announcement — from a Cypriot or international outlet, a ministry, a department, a regulator or the law itself. The team rewrites the facts in its own words and does not copy the original text. Names, numbers, dates and quotations are checked against that original before a story is published.",
      "The text says in words where a claim comes from, for example “police said” or “according to the Statistical Service”. Some older stories also list their sources in a Sources box. Naming an outlet is not an endorsement, and it does not mean that outlet wrote the CyNews 24 text."]),
   ("Fact-checking and corrections", [
      "Facts come only from those reports and official publications. The team does not invent numbers, quotes or events. If sources disagree, the article says so or does not treat the point as settled. A practical guide is built from the published pages and figures of the body that sets the rule, and it says where a figure is not published.",
      "The full method, including how figures are checked and how corrections are handled, is on the editorial policy page. If you believe a story is wrong, email cynews24@gmail.com with the article address, the passage and the correction. The team reviews the request. When a correction is needed, the article and its updated time are changed. A correction is not removed because it is inconvenient."]),
   ("Rewriting and illustrations", [
      "Rewriting means writing an original summary of facts that have already been published, in the team's own words, so the same facts can be read in Russian, English and Greek. It is not a copy of another site's article.",
      "Photographs are real pictures used under open licences and credited with author, source and licence. An image that is an illustration and not a photograph is labelled as an illustration. Where an illustration is generated with AI, the caption says so, so that it is not mistaken for a photograph of the event."]),
   ("Contact", [
      "Editorial questions, corrections and tips: cynews24@gmail.com. Use the contact page for the newsroom, and the advertising page for advertising enquiries. Advertising is kept separate from news."])]),
 "ru": dict(t="Редакционная группа CyNews 24",
  d="Редакционная группа CyNews 24, базируется на Кипре: что освещает, как пересказывает и проверяет материалы и как сообщить об ошибке.",
  kw=["Редакционная группа CyNews 24", "редакция", "новости Кипра", "проверка фактов", "исправления", "Кипр"],
  sections=[
   ("Кто такая редакция", [
      "CyNews 24 издаёт редакционная группа CyNews 24, которая работает на Кипре. Каждый материал и гид выходит с этой подписью. Сайт не указывает имён отдельных корреспондентов или сотрудников и не публикует почтовый адрес или телефон. С редакцией можно связаться по электронной почте или через страницу контактов."]),
   ("Что мы освещаем", [
      "Редакция публикует новости Кипра на русском, английском и греческом языках: политику, экономику, недвижимость и градостроительство, общество, туризм, спорт и мировые новости, связанные с Кипром. Также выходят более длинные практические гиды для тех, кто живёт на Кипре, переезжает сюда или покупает жильё: о резидентстве, налогах, банках, недвижимости, здравоохранении, школах и вождении.",
      "Материал должен быть самостоятельным и иметь новостной повод; сайт не публикует каждую короткую сводку. CyNews 24 не связан с изданиями и ведомствами, которые упоминает."]),
   ("Источники", [
      "Новость начинается с опубликованного материала или официального сообщения — кипрского или международного издания, министерства, ведомства, регулятора или самого закона. Редакция пересказывает факты своими словами и не копирует исходный текст. Имена, цифры, даты и цитаты сверяются с оригиналом до публикации.",
      "Откуда взято утверждение, сказано в тексте словами, например «сообщили в полиции» или «по данным Статистической службы». У части более ранних материалов есть также блок «Источники». Упоминание издания — не поддержка и не значит, что этот текст написало то издание."]),
   ("Проверка фактов и исправления", [
      "Факты берутся только из этих публикаций и официальных документов. Редакция не выдумывает цифры, цитаты и события. Если источники расходятся, материал так и пишет или не подаёт спорное как установленное. Практический гид строится по опубликованным страницам и цифрам того органа, который устанавливает правило, и прямо говорит, если цифры нет в открытом доступе.",
      "Полный порядок работы, в том числе проверка цифр и исправление ошибок, изложен на странице редакционной политики. Если вы считаете, что в материале ошибка, напишите на cynews24@gmail.com: укажите адрес страницы, фрагмент и как, по-вашему, правильно. Редакция рассматривает обращение. Если поправка нужна, меняются текст и время обновления. Исправление не убирают потому, что оно неудобно."]),
   ("Пересказ и иллюстрации", [
      "Пересказ — это оригинальное изложение уже опубликованных фактов своими словами, чтобы те же факты можно было прочитать на русском, английском и греческом. Это не копия чужой статьи.",
      "Фотографии — настоящие снимки по открытым лицензиям, с указанием автора, источника и лицензии. Изображение, которое является иллюстрацией, а не фотографией, помечается как иллюстрация. Если иллюстрация создана с помощью ИИ, это сказано в подписи, чтобы её не приняли за снимок события."]),
   ("Контакты", [
      "Вопросы редакции, поправки и сообщения: cynews24@gmail.com. Для связи с редакцией используйте страницу контактов, для рекламы — страницу рекламы. Реклама отделена от новостей."])]),
 "el": dict(t="Συντακτική ομάδα CyNews 24",
  d="Η συντακτική ομάδα του CyNews 24, με έδρα την Κύπρο: τι καλύπτει, πώς αναδιατυπώνει και ελέγχει τα θέματα και πώς ζητάτε διόρθωση.",
  kw=["Συντακτική ομάδα CyNews 24", "συντακτική ομάδα", "ειδήσεις Κύπρου", "έλεγχος γεγονότων", "διορθώσεις", "Κύπρος"],
  sections=[
   ("Ποια είναι η ομάδα", [
      "Το CyNews 24 εκδίδεται από τη συντακτική ομάδα CyNews 24, με έδρα την Κύπρο. Κάθε άρθρο και οδηγός φέρει αυτή την υπογραφή. Ο ιστότοπος δεν κατονομάζει μεμονωμένους ρεπόρτερ ή μέλη του προσωπικού και δεν δημοσιεύει δημόσια ταχυδρομική διεύθυνση ή τηλέφωνο. Οι αναγνώστες επικοινωνούν με τη σύνταξη με email ή μέσω της σελίδας επικοινωνίας."]),
   ("Τι καλύπτουμε", [
      "Η ομάδα μεταδίδει ειδήσεις Κύπρου στα ρωσικά, αγγλικά και ελληνικά: πολιτική, οικονομία, ακίνητα και πολεοδομία, κοινωνία, τουρισμό, αθλητισμό και διεθνή νέα με σχέση με την Κύπρο. Δημοσιεύει επίσης εκτενέστερους πρακτικούς οδηγούς για όσους ζουν, μετακομίζουν ή αγοράζουν στην Κύπρο, για τη διαμονή, τη φορολογία, τις τράπεζες, τα ακίνητα, την υγεία, τα σχολεία και την οδήγηση.",
      "Ένα θέμα πρέπει να είναι διακριτό και αξιόλογο ως είδηση· ο ιστότοπος δεν δημοσιεύει κάθε σύντομη είδηση. Το CyNews 24 δεν συνδέεται με τα μέσα ή τις αρχές που αναφέρει."]),
   ("Πηγές", [
      "Ένα ειδησεογραφικό θέμα ξεκινά από δημοσιευμένο ρεπορτάζ ή επίσημη ανακοίνωση — κυπριακού ή διεθνούς μέσου, υπουργείου, υπηρεσίας, ρυθμιστικής αρχής ή του ίδιου του νόμου. Η ομάδα αναδιατυπώνει τα γεγονότα με δικά της λόγια και δεν αντιγράφει το πρωτότυπο κείμενο. Ονόματα, αριθμοί, ημερομηνίες και παραθέσεις ελέγχονται στο πρωτότυπο πριν από τη δημοσίευση.",
      "Το κείμενο λέει με λόγια από πού προέρχεται ένας ισχυρισμός, για παράδειγμα «είπε η αστυνομία» ή «σύμφωνα με τη Στατιστική Υπηρεσία». Ορισμένα παλαιότερα θέματα έχουν επίσης πλαίσιο «Πηγές». Η αναφορά ενός μέσου δεν αποτελεί επιδοκιμασία και δεν σημαίνει ότι το μέσο αυτό έγραψε το κείμενο του CyNews 24."]),
   ("Έλεγχος γεγονότων και διορθώσεις", [
      "Τα γεγονότα προέρχονται μόνο από εκείνα τα ρεπορτάζ και τις επίσημες δημοσιεύσεις. Η ομάδα δεν επινοεί αριθμούς, δηλώσεις ή γεγονότα. Αν οι πηγές διαφωνούν, το άρθρο το λέει ή δεν αντιμετωπίζει το σημείο ως δεδομένο. Ένας πρακτικός οδηγός βασίζεται στις δημοσιευμένες σελίδες και στα στοιχεία του φορέα που θέτει τον κανόνα και αναφέρει πού ένας αριθμός δεν έχει δημοσιευτεί.",
      "Η πλήρης μέθοδος, συμπεριλαμβανομένου του ελέγχου των στοιχείων και της διαχείρισης διορθώσεων, βρίσκεται στη σελίδα της συντακτικής πολιτικής. Αν πιστεύετε ότι ένα θέμα είναι λάθος, στείλτε email στο cynews24@gmail.com με τη διεύθυνση του άρθρου, το απόσπασμα και τη διόρθωση. Η ομάδα εξετάζει το αίτημα. Όταν χρειάζεται διόρθωση, αλλάζουν το άρθρο και η ώρα ενημέρωσης. Μια διόρθωση δεν αφαιρείται επειδή είναι ενοχλητική."]),
   ("Αναδιατύπωση και εικονογραφήσεις", [
      "Αναδιατύπωση σημαίνει πρωτότυπη περίληψη γεγονότων που έχουν ήδη δημοσιευτεί, με τα λόγια της ομάδας, ώστε τα ίδια γεγονότα να διαβάζονται στα ρωσικά, αγγλικά και ελληνικά. Δεν είναι αντίγραφο άρθρου άλλου ιστότοπου.",
      "Οι φωτογραφίες είναι πραγματικές εικόνες με ανοιχτές άδειες και αναφέρουν δημιουργό, πηγή και άδεια. Μια εικόνα που είναι εικονογράφηση και όχι φωτογραφία επισημαίνεται ως εικονογράφηση. Όταν μια εικονογράφηση δημιουργείται με τεχνητή νοημοσύνη, η λεζάντα το λέει, ώστε να μην εκληφθεί ως φωτογραφία του γεγονότος."]),
   ("Επικοινωνία", [
      "Συντακτικά ερωτήματα, διορθώσεις και πληροφορίες: cynews24@gmail.com. Χρησιμοποιήστε τη σελίδα επικοινωνίας για τη σύνταξη και τη σελίδα διαφήμισης για διαφημιστικά αιτήματα. Η διαφήμιση διαχωρίζεται από τις ειδήσεις."])]),
}

PUBLISHER_LABELS = {

 "en": {"h": "Publisher details", "name": "Editor", "role": "Role", "legal": "Publisher entity", "reg": "Registration", "addr": "Address", "phone": "Phone"},
 "ru": {"h": "Данные издателя", "name": "Редактор", "role": "Должность", "legal": "Юридическое лицо", "reg": "Регистрация", "addr": "Адрес", "phone": "Телефон"},
 "el": {"h": "Στοιχεία εκδότη", "name": "Αρχισυντάκτης", "role": "Ιδιότητα", "legal": "Νομικό πρόσωπο", "reg": "Εγγραφή", "addr": "Διεύθυνση", "phone": "Τηλέφωνο"},
}
