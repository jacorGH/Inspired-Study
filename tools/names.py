# Labels people can tell apart, in English and Spanish.
import re, collections
LABEL = {
 'person:Judas.2': ('Judas Iscariot', 'Judas Iscariote'), 'person:Judas': ('Judas (son of James)', 'Judas (hijo de Jacobo)'),
 'person:James': ('James (son of Zebedee)', 'Jacobo (hijo de Zebedeo)'), 'person:James.2': ('James (son of Alphaeus)', 'Jacobo (hijo de Alfeo)'),
 'person:Mary.2': ('Mary (mother of James and Joses)', 'María (madre de Jacobo y José)'),
 'person:Simon.2': ('Simon (the Zealot)', 'Simón (el Zelote)'), 'person:Simon.9': ('Simon (the tanner)', 'Simón (el curtidor)'), 'person:Simon.7': ('Simon (father of Judas Iscariot)', 'Simón (padre de Judas Iscariote)'),
 'person:Philip': ('Philip (the apostle)', 'Felipe (el apóstol)'), 'person:Philip.4': ('Philip (the evangelist)', 'Felipe (el evangelista)'),
 'person:Joseph.10': ('Joseph (son of Jacob)', 'José (hijo de Jacob)'), 'person:Joseph.4': ('Joseph (husband of Mary)', 'José (esposo de María)'), 'person:Joseph.6': ('Joseph of Arimathea', 'José de Arimatea'),
 'person:Herod': ('Herod the Great', 'Herodes el Grande'), 'person:Herod.3': ('Herod Agrippa I', 'Herodes Agripa I'), 'person:Agrippa': ('Agrippa (Herod Agrippa II)', 'Agripa (Herodes Agripa II)'),
 'person:Lazarus.2': ('Lazarus (of Bethany)', 'Lázaro (de Betania)'), 'person:Lazarus': ('Lazarus (in the parable)', 'Lázaro (el de la parábola)'),
 'person:Nathan.2': ('Nathan (the prophet)', 'Natán (el profeta)'), 'person:Nathan': ('Nathan (son of David)', 'Natán (hijo de David)'),
 'person:Jehu.2': ('Jehu (king of Israel)', 'Jehú (rey de Israel)'), 'person:Jehu': ('Jehu (the prophet)', 'Jehú (el profeta)'),
 'person:Ananias.2': ('Ananias (of Damascus)', 'Ananías (de Damasco)'), 'person:Ananias': ('Ananias (husband of Sapphira)', 'Ananías (esposo de Safira)'), 'person:Ananias.3': ('Ananias (the high priest)', 'Ananías (el sumo sacerdote)'),
 'person:Zechariah': ('Zechariah (father of John the Baptist)', 'Zacarías (padre de Juan el Bautista)'), 'person:Zechariah.17': ('Zechariah (the prophet)', 'Zacarías (el profeta)'),
 'person:Jeremiah.6': ('Jeremiah (the prophet)', 'Jeremías (el profeta)'),
 'person:Jeroboam': ('Jeroboam (son of Nebat)', 'Jeroboam (hijo de Nabat)'), 'person:Jeroboam.2': ('Jeroboam II', 'Jeroboam II'),
 'person:Joash.3': ('Joash (king of Judah)', 'Joás (rey de Judá)'), 'person:Joash.4': ('Joash (king of Israel)', 'Joás (rey de Israel)'), 'person:Joash': ('Joash (father of Gideon)', 'Joás (padre de Gedeón)'),
 'person:Darius.2': ('Darius (king of Persia)', 'Darío (rey de Persia)'), 'person:Darius.3': ('Darius (the Mede)', 'Darío (de Media)'),
 'person:Micah.3': ('Micah (of Ephraim)', 'Micaía (de Efraín)'), 'person:Hananiah.15': ('Hananiah (Shadrach)', 'Ananías (Sadrac)'), 'person:Hananiah.12': ('Hananiah (the false prophet)', 'Hananías (el falso profeta)'),
 'person:Mishael.3': ('Mishael (Meshach)', 'Misael (Mesac)'), 'person:Korah.3': ('Korah (who rebelled against Moses)', 'Coré (el que se rebeló contra Moisés)'),
 'person:Tamar': ('Tamar (daughter-in-law of Judah)', 'Tamar (nuera de Judá)'), 'person:Tamar.2': ('Tamar (daughter of David)', 'Tamar (hija de David)'),
 'person:Zedekiah.3': ('Zedekiah (king of Judah)', 'Sedequías (rey de Judá)'), 'person:Zedekiah.2': ('Zedekiah (the false prophet)', 'Sedequías (el falso profeta)'),
 'person:Jonathan.3': ('Jonathan (son of Saul)', 'Jonatán (hijo de Saúl)'), 'person:Jonathan.4': ('Jonathan (son of Abiathar)', 'Jonatán (hijo de Abiatar)'),
 'person:Uriah': ('Uriah (the Hittite)', 'Urías (el hitita)'), 'person:Uriah.3': ('Uriah (the priest)', 'Urías (el sacerdote)'),
 'person:Pharaoh.3': ("Pharaoh (in Abraham's day)", 'Faraón (en tiempos de Abraham)'), 'person:Pharaoh.4': ("Pharaoh (in Joseph's day)", 'Faraón (en tiempos de José)'), 'person:Pharaoh.5': ("Pharaoh (when Moses was born)", 'Faraón (cuando nació Moisés)'), 'person:Pharaoh.6': ('Pharaoh (of the exodus)', 'Faraón (del éxodo)'), 'person:Pharaoh.7': ("Pharaoh (in Solomon's day)", 'Faraón (en tiempos de Salomón)'), 'person:Pharaoh.8': ("Pharaoh (in Hezekiah's day)", 'Faraón (en tiempos de Ezequías)'),
 'person:Jehoshaphat.3': ('Jehoshaphat (king of Judah)', 'Josafat (rey de Judá)'), 'person:Mordecai.2': ("Mordecai (Esther's cousin)", 'Mardoqueo (primo de Ester)'), 'person:Noah': ('Noah', 'Noé'), 'person:Noah.2': ('Noah (daughter of Zelophehad)', 'Noa (hija de Zelofehad)'),
 'person:Zadok.2': ('Zadok (the priest)', 'Sadoc (el sacerdote)'), 'person:Caleb': ('Caleb (son of Jephunneh)', 'Caleb (hijo de Jefone)'), 'person:Adam': ('Adam', 'Adán'), 'place:Adam': ('Adam (a town)', 'Adam (una ciudad)'),
 'person:Zerubbabel.2': ('Zerubbabel', 'Zorobabel'), 'person:Jehoiada.2': ('Jehoiada (the priest)', 'Joiada (el sacerdote)'), 'person:Jehoiada': ('Jehoiada (father of Benaiah)', 'Joiada (padre de Benaía)'),
 'person:Hilkiah.2': ('Hilkiah (the high priest)', 'Hilcías (el sumo sacerdote)'), 'person:Jotham.2': ('Jotham (king of Judah)', 'Jotam (rey de Judá)'), 'person:Naaman.3': ('Naaman (the Syrian commander)', 'Naamán (el general sirio)'),
 'person:Deborah.2': ('Deborah (the judge)', 'Débora (la jueza)'), 'person:Deborah': ("Deborah (Rebekah's nurse)", 'Débora (nodriza de Rebeca)'), 'person:Abel': ('Abel', 'Abel'), 'person:Michael.11': ('Michael (the archangel)', 'Miguel (el arcángel)'), 'person:Nehemiah.2': ('Nehemiah (son of Hacaliah)', 'Nehemías (hijo de Hacalías)'),
 'person:Gamaliel.2': ('Gamaliel (the Pharisee)', 'Gamaliel (el fariseo)'), 'person:Maacah.3': ('Maacah (wife of Rehoboam)', 'Maaca (esposa de Roboam)'), 'person:Zimri.2': ('Zimri (king of Israel)', 'Zimri (rey de Israel)'), 'person:Obadiah': ("Obadiah (Ahab's officer)", 'Abdías (mayordomo de Acab)'),
 'person:Israel': ('Jacob (Israel)', 'Jacob (Israel)'), 'deity:Lord': ('God (the LORD)', 'Dios (Jehová)'), 'deity:HolySpirit': ('Holy Spirit', 'Espíritu Santo'),
 'group:Demons': ('Demons', 'Demonios'), 'deity:Demons': ('Demons', 'Demonios'), 'group:MilitaryMembers': ('Soldiers', 'Soldados'), 'person:MilitaryMember': ('A soldier', 'Un soldado'), 'group:ReligiousOfficials': ('Religious leaders', 'Líderes religiosos'), 'person:ReligiousOfficial': ('A religious leader', 'Un líder religioso'),
 'person:FirstProstitute': ('The mother of the living child', 'La madre del niño vivo'), 'person:SecondProstitute': ('The mother of the dead child', 'La madre del niño muerto'), 'group:Magicians': ('Magicians of Pharaoh', 'Magos de Faraón'), 'deity:Voice': ('A voice', 'Una voz'),
 'person:SyrophonecianWoman': ('The Syrophoenician woman', 'La mujer sirofenicia'), 'person:Centurion.2': ('The centurion at Capernaum', 'El centurión de Capernaúm'), 'person:Centurion.3': ('The centurion at the cross', 'El centurión junto a la cruz'),
 'person:DaughterOfHerodias': ('The daughter of Herodias', 'La hija de Herodías'), 'group:Israel': ('The people of Israel', 'El pueblo de Israel'),
}
MAN = {'m': ('son', 'hijo'), 'f': ('daughter', 'hija')}
bare_ = lambda t: re.sub(r' \(.*', '', t)
def low(t):   # "John (Son of Zebedee)" -> "John (son of Zebedee)"
    t = re.sub(r'\((Son|Father|Mother|Brother|Sister|Wife|Husband|Daughter|Friend|Grandfather|Region|Place|Nation|City|Campsite)\b', lambda m: '(' + m.group(1).lower(), t).rstrip('.')
    return re.sub(r'\((Prophet|Patriarch|King|Gatekeeper)\)', lambda m: '(the ' + m.group(1).lower() + ')', t)
def low_es(t):
    return re.sub(r'\((Hijo|Padre|Madre|Hermano|Hermana|Esposa|Esposo|Hija|Amigo|Abuelo|Región|Lugar|Nación|Ciudad|Profeta|Patriarca|Rey)\b', lambda m: '(' + m.group(1).lower(), t).rstrip('.')
def finish(rows, ids, abb):
    """rows: [id, type, sex, en, es, den, des, refs, family, ...] -> unique, readable labels"""
    for i, r in zip(ids, rows):
        if i in LABEL: r[3], r[4] = LABEL[i]
        else: r[3], r[4] = low(r[3]), low_es(r[4] or r[3])
        for k in (5, 6): r[k] = re.sub(r'\b(the|a|of) \1\b', r'\1', r[k] or '')
    # Luke 6:16 leaves open which James he belonged to, and whether as son or brother
    rows[ids.index('person:Judas')][8] = [[], [], [], [], []]
    for k, w in ((3, 0), (4, 1)):
        same = collections.defaultdict(list)
        for n, r in enumerate(rows): same[r[k]].append(n)
        for lab, ns in same.items():
            if len(ns) < 2: continue
            people = [n for n in ns if rows[n][1] == 'p']; big = max(ns, key=lambda n: len(rows[n][7]))
            for n in ns:
                r = rows[n]
                if ids[n] in LABEL or (r[1] in 'dg' and n == big) or re.match(r'An? ', lab): continue
                fam = r[8] and r[8][0]
                if r[1] == 'p' and fam: tag = f"{MAN[r[2] or 'm'][w]} {('of', 'de')[w]} {bare_(rows[fam[0]][k])}"
                elif n == big: continue
                elif r[1] == 'l' and people: tag = ('place', 'lugar')[w]
                elif r[7]:
                    b, c = r[7].split(' ')[0], r[7].split(' ')[1].split(',')[0].split(';')[0]; tag = f"{abb[w][int(b) - 1]} {c}"
                else: continue
                if '(' in lab: r[k] = lab[:-1] + '; ' + tag + ')'
                else: r[k] = f'{lab} ({tag})'
