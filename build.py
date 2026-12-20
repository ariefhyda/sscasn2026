"""Bangun index.html dari seluruh formasi SSCASN 2026 + batas provinsi + titik kab/kota.
Jalankan: python3 build.py"""
import csv, json, re, collections, functools, os

os.chdir(os.path.dirname(os.path.abspath(__file__)))

GIS = 'data/gis/'
FORMASI = 'data/formasi_sscasn_2026.csv'
IJAZAH = 'data/formasi_cpns_2026_sesuai_ijazah.csv'
# jumlah pelamar per instansi, BKN via detik.com/sumut d-8803803, data hingga 18 Des 2026 09.00 WIB
PELAMAR = 'data/pelamar_per_instansi.csv'
PELAMAR_ASOF = 'BKN, 18 Des 2026 09.00 WIB'  # hasil analisis ijazah sebelumnya (sumber data PDDIKTI)
LF = 'vendor/leaflet/'
csv.field_size_limit(10**9)

# ---------- kab/kota: titik = rata-rata centroid desa ----------
acc = collections.defaultdict(lambda: [0.0, 0.0, 0])
for d in json.load(open(GIS + 'centroid_desakelurahan.json')):
    a = acc[d['id'][:5]]; a[0] += d['lat']; a[1] += d['lng']; a[2] += 1
KAB = {}  # id -> dict(nama, lat, lng)
for x in json.load(open(GIS + 'index_kabkota.json')):
    if x['nama_kabkota'] and len(x['id']) == 5 and x['id'] in acc:
        a = acc[x['id']]
        KAB[x['id']] = dict(nama=x['nama_kabkota'], lat=round(a[0] / a[2], 4), lng=round(a[1] / a[2], 4))

geo = json.load(open(GIS + '38provinsi.json'))
KODE = {f['properties']['KODE_PROV']: f['properties']['PROVINSI'] for f in geo['features'] if f['properties']['KODE_PROV'] not in ('91', '92')}
PAPUA = {'Papua Selatan': '01 16 17 18', 'Papua Tengah': '04 07 08 09 25 26 27 28',
         'Papua Pegunungan': '02 12 13 14 21 22 23 24'}
PBD = '01 04 05 09 10 71'  # Papua Barat Daya (kode 92)


def prov_of(kid):
    pp, kk = kid.split('_')
    if pp == '91':
        return next((p for p, ks in PAPUA.items() if kk in ks.split()), 'Papua')
    if pp == '92':
        return 'Papua Barat Daya' if kk in PBD.split() else 'Papua Barat'
    return KODE[pp]


for k, v in KAB.items():
    v['prov'] = prov_of(k)
assert {v['prov'] for v in KAB.values()} == {f['properties']['PROVINSI'] for f in geo['features']}

IBUKOTA = {'Aceh': '11_71', 'Sumatera Utara': '12_71', 'Sumatera Barat': '13_71', 'Riau': '14_71', 'Jambi': '15_71',
           'Sumatera Selatan': '16_71', 'Bengkulu': '17_71', 'Lampung': '18_71', 'Kepulauan Bangka Belitung': '19_71',
           'Kepulauan Riau': '21_72', 'DKI Jakarta': '31_71', 'Jawa Barat': '32_73', 'Jawa Tengah': '33_74',
           'Daerah Istimewa Yogyakarta': '34_71', 'Jawa Timur': '35_78', 'Banten': '36_73', 'Bali': '51_71',
           'Nusa Tenggara Barat': '52_71', 'Nusa Tenggara Timur': '53_71', 'Kalimantan Barat': '61_71',
           'Kalimantan Tengah': '62_71', 'Kalimantan Selatan': '63_72', 'Kalimantan Timur': '64_72',
           'Kalimantan Utara': '65_01', 'Sulawesi Utara': '71_71', 'Sulawesi Tengah': '72_71', 'Sulawesi Selatan': '73_71',
           'Sulawesi Tenggara': '74_71', 'Gorontalo': '75_71', 'Sulawesi Barat': '76_02', 'Maluku': '81_71',
           'Maluku Utara': '82_72', 'Papua': '91_71', 'Papua Selatan': '91_01', 'Papua Tengah': '91_04',
           'Papua Pegunungan': '91_02', 'Papua Barat': '92_02', 'Papua Barat Daya': '92_71'}
PUSAT = '31_71'  # formasi pusat -> Jakarta Pusat

# alias nama provinsi -> provinsi (dipetakan ke ibu kota)
PROV_ALIAS = {
    'Aceh': 'ACEH', 'Sumatera Utara': 'SUMATERA UTARA|SUMUT', 'Sumatera Barat': 'SUMATERA BARAT|SUMBAR',
    'Riau': 'RIAU', 'Kepulauan Riau': 'KEPULAUAN RIAU|KEPRI', 'Jambi': 'JAMBI', 'Sumatera Selatan': 'SUMATERA SELATAN|SUMSEL',
    'Bengkulu': 'BENGKULU', 'Lampung': 'LAMPUNG', 'Kepulauan Bangka Belitung': 'BANGKA BELITUNG|KEP. BABEL|BABEL',
    'DKI Jakarta': 'JAKARTA|DKI JAKARTA|DAERAH KHUSUS JAKARTA|METRO JAYA', 'Jawa Barat': 'JAWA BARAT|JABAR',
    'Jawa Tengah': 'JAWA TENGAH|JATENG', 'Daerah Istimewa Yogyakarta': 'YOGYAKARTA|D.I. YOGYAKARTA|DI YOGYAKARTA|DIY',
    'Jawa Timur': 'JAWA TIMUR|JATIM', 'Banten': 'BANTEN', 'Bali': 'BALI', 'Nusa Tenggara Barat': 'NUSA TENGGARA BARAT|NTB',
    'Nusa Tenggara Timur': 'NUSA TENGGARA TIMUR|NTT', 'Kalimantan Barat': 'KALIMANTAN BARAT|KALBAR',
    'Kalimantan Tengah': 'KALIMANTAN TENGAH|KALTENG', 'Kalimantan Selatan': 'KALIMANTAN SELATAN|KALSEL',
    'Kalimantan Timur': 'KALIMANTAN TIMUR|KALTIM', 'Kalimantan Utara': 'KALIMANTAN UTARA|KALTARA',
    'Sulawesi Utara': 'SULAWESI UTARA|SULUT', 'Gorontalo': 'GORONTALO', 'Sulawesi Tengah': 'SULAWESI TENGAH|SULTENG',
    'Sulawesi Tenggara': 'SULAWESI TENGGARA|SULTRA', 'Sulawesi Selatan': 'SULAWESI SELATAN|SULSEL',
    'Sulawesi Barat': 'SULAWESI BARAT|SULBAR', 'Maluku': 'MALUKU', 'Maluku Utara': 'MALUKU UTARA|MALUT',
    'Papua': 'PAPUA', 'Papua Selatan': 'PAPUA SELATAN', 'Papua Tengah': 'PAPUA TENGAH',
    'Papua Pegunungan': 'PAPUA PEGUNUNGAN', 'Papua Barat': 'PAPUA BARAT|PABAR', 'Papua Barat Daya': 'PAPUA BARAT DAYA',
}

# institusi/tempat yang namanya tidak memuat nama kab/kota -> id kab/kota
INST = {
    'MALIKUSSALEH': '11_73', 'TEUKU UMAR': '11_05', 'TAKENGON': '11_04', 'KRUENG ACEH': '11_71', 'SYIAH KUALA': '11_71',
    'AR-RANIRY': '11_71', 'AR RANIRY': '11_71', 'GUNUNG LEUSER': '12_71', 'BANGUNAN DAN LISTRIK': '12_71',
    'PADANGSIDIMPUAN': '12_77', 'TARUTUNG': '12_02', 'ANDALAS': '13_71', 'BATUSANGKAR': '13_04', 'PADANGPANJANG': '13_74',
    'TESSO NILO': '14_05', 'SULTAN SYARIF KASIM': '14_71', 'RAJA ALI HAJI': '21_72', 'SRIWIJAYA': '16_71',
    'STABN SRIWIJAYA': '36_03', 'RADEN FATAH': '16_71', 'PENDIDIKAN TINGGI WILAYAH II': '16_71', 'CURUP': '17_02',
    'KETAHUN': '17_03', 'RADEN INTAN': '18_71', 'INSTITUT TEKNOLOGI SUMATERA': '18_01', 'MEDIA KREATIF': '31_74',
    'UNIVERSITAS INDONESIA': '32_76', 'PENDIDIKAN INDONESIA': '32_73', 'PADJADJARAN': '32_11', 'SILIWANGI': '32_78',
    'TANAMAN PADI': '32_13', 'SUMBER DAYA LAHAN PERTANIAN': '32_71', 'MUTU BENIH TANAMAN PANGAN': '32_76',
    'BIDANG MESIN': '32_73', 'BISNIS DAN PARIWISATA': '32_76', 'INSTITUT TEKNOLOGI BANDUNG': '32_73',
    'INSTITUT PERTANIAN BOGOR': '32_01', 'DIPONEGORO': '33_74', 'WALISONGO': '33_74', 'PURWOKERTO': '33_02',
    'SOEDIRMAN': '33_02', 'SEBELAS MARET': '33_72', 'TIDAR': '33_71', 'GADJAH MADA': '34_04', 'SUNAN KALIJAGA': '34_71',
    'AIRLANGGA': '35_78', 'SEPULUH NOPEMBER': '35_78', 'BRAWIJAYA': '35_73', 'TRUNOJOYO': '35_26',
    'POLITEKNIK NEGERI MADURA': '35_27', 'BROMO': '35_73', 'MERU BETIRI': '35_09', 'BALURAN': '35_12',
    'SULTAN AGENG TIRTAYASA': '36_73', 'SULTAN MAULANA HASANUDDIN': '36_73', 'UNIVERSITAS TERBUKA': '36_74',
    'UDAYANA': '51_03', 'GANESHA': '51_08', 'RINJANI': '52_71', 'NUSA CENDANA': '53_71', 'KELIMUTU': '53_08',
    'TANJUNGPURA': '61_71', 'GUNUNG PALUNG': '61_04', 'PALANGKA RAYA': '62_71', 'ANTASARI': '63_71',
    'LAMBUNG MANGKURAT': '63_71', 'DAERAH ALIRAN SUNGAI BARITO': '63_72', 'TAMAN NASIONAL KUTAI': '64_74',
    'INSTITUT TEKNOLOGI KALIMANTAN': '64_71', 'SULTAN AJI MUHAMMAD IDRIS': '64_72', 'MULAWARMAN': '64_72',
    'SAM RATULANGI': '71_71', 'BONE LIMBOTO': '75_71', 'HALU OLEO': '74_71', 'HASANUDDIN': '73_71', 'ALAUDDIN': '73_06',
    'JUSUF HABIBIE': '73_72', 'PATTIMURA': '81_71', 'KHAIRUN': '82_71', 'CENDERAWASIH': '91_71', 'WASUR': '91_01',
    'MUSAMUS': '91_01', 'PENDIDIKAN TINGGI WILAYAH XII': '81_71', 'PENDIDIKAN TINGGI WILAYAH XVII': '92_02',
    'RADJIMAN WEDIODININGRAT': '35_07', 'UIN MADURA': '35_28', 'IAKN TORAJA': '73_18', 'MEULABOH': '11_05',
    'JENEBERANG SADDANG': '73_71', 'KAHAYAN': '62_71', 'SEI JANG DURIANGKANG': '21_72', 'DAERAH ALIRAN SUNGAI TONDANO': '71_71',
    'MPU KUTURAN': '51_08', 'TELUK CENDRAWASIH': '92_02', 'LORE LINDU': '72_71', 'GUNUNG GEDE PANGRANGO': '32_03',
    'BETUNG KERIHUN': '61_06', 'TAMAN NASIONAL LORENTZ': '91_02', 'RAWA AOPA': '74_71', 'AKETAJAWE': '82_72',
    'BOGANI NANI WARTABONE': '71_74', 'BUKIT BARISAN SELATAN': '18_06', 'WAY KAMBAS': '18_07', 'KEPULAUAN TOGEAN': '72_09',
    'BERBAK': '15_71', 'TAMAN NASIONAL KOMODO': '53_15', 'TANJUNG PUTING': '62_01', 'SEBANGAU': '62_71',
    'KAYAN MENTARANG': '65_02', 'MANUPEU': '53_11', 'BANTIMURUNG': '73_09',
    # ejaan lain dari nama kab/kota di data formasi
    'PALANGKARAYA': '62_71', 'LIMA PULUH KOTO': '13_07', 'TOBA SAMOSIR': '12_12', 'LABUHAN BATU': '12_10',
    'LABUHAN BATU SELATAN': '12_22', 'LABUHAN BATU UTARA': '12_23', 'BATANG HARI': '15_04', 'BIAK': '91_06',
    'FAKFAK': '92_03', 'MUKOMUKO': '17_06', 'PAREPARE': '73_72', 'BAUBAU': '74_72', 'TOLITOLI': '72_04',
    'TANJUNGBALAI': '12_74', 'TANJUNG PINANG': '21_72', 'TANJUNGPINANG': '21_72', 'PANGKALPINANG': '19_71',
    'SIDEMPUAN': '12_77', 'PEMATANG SIANTAR': '12_72', 'LUBUKLINGGAU': '16_73', 'PAGARALAM': '16_72',
    'GUNUNG KIDUL': '34_03', 'KULONPROGO': '34_01', 'PANGKAJENE DAN KEPULAUAN': '73_10', 'PANGKEP': '73_10',
    'SELAYAR': '73_01', 'SIAU TAGULANDANG BIARO': '71_09', 'SITARO': '71_09', 'TOJO UNA-UNA': '72_09',
    'BOLAANG MONGONDOW': '71_01', 'MUARO JAMBI': '15_05', 'PENUKAL ABAB LEMATANG ILIR': '16_12', 'PALI': '16_12',
    'OKU': '16_01', 'OKI': '16_02', 'OKU TIMUR': '16_08', 'OKU SELATAN': '16_09', 'MUBA': '16_06',
    'TULANG BAWANG': '18_05', 'TULANGBAWANG': '18_05', 'BANDAR LAMPUNG': '18_71', 'TANAH BUMBU': '63_10',
    'KOTAWARINGIN': '62_01', 'PANGKALAN BUN': '62_01', 'SAMPIT': '62_02', 'TANJUNG SELOR': '65_01',
}
# nama kab/kota polos yang terlalu umum / ambigu -> hanya cocok lewat "KAB./KOTA X"
BARE_SKIP = {'BANJAR', 'METRO', 'BATU', 'PUNCAK', 'BELU', 'MALAKA', 'KOTABARU'}


def norm(n):
    n = n.upper()
    for p in ('KOTA ADMINISTRASI ', 'ADMINISTRASI ', 'KOTA '):
        if n.startswith(p):
            return n[len(p):], True
    return n, False


KAB_BY = collections.defaultdict(dict)  # nama -> {'kota': id, 'kab': id}
for k, v in KAB.items():
    n, kota = norm(v['nama'])
    KAB_BY[n]['kota' if kota else 'kab'] = k


def rx(word):
    return re.compile(r'(?<![A-Z])' + re.escape(word).replace(r'\ ', r'[\s\-]+') + r'(?![A-Z])')


# 1) eksplisit "KAB. X" / "KABUPATEN X" / "KOTA X"
EXPL = []
for n, d in KAB_BY.items():
    for kind, kid in d.items():
        pre = r'(?:KOTA\s+(?:ADMINISTRASI\s+)?)' if kind == 'kota' else r'(?:KAB\.?|KABUPATEN)\s*'
        EXPL.append((len(n), re.compile(r'(?<![A-Z])' + pre + re.escape(n).replace(r'\ ', r'[\s\-]+') + r'(?![A-Z])'), kid))
for a, kid in INST.items():  # ejaan lain juga bisa muncul eksplisit
    if kid in KAB and len(a) > 4:
        pre = r'(?:KOTA\s+)' if norm(KAB[kid]['nama'])[1] else r'(?:KAB\.?|KABUPATEN)\s*'
        EXPL.append((len(a), re.compile(r'(?<![A-Z])' + pre + re.escape(a).replace(r'\ ', r'[\s\-]+') + r'(?![A-Z])'), kid))
EXPL.sort(key=lambda t: -t[0])

# 2) satu daftar kata kunci, kecocokan terpanjang menang: institusi, nama kab/kota polos, alias provinsi
KW = [(a, kid, 'daerah') for a, kid in INST.items()]
KW += [(n, d.get('kota') or d['kab'], 'daerah') for n, d in KAB_BY.items() if n not in BARE_SKIP]
KW += [(a, IBUKOTA[p], 'provinsi') for p, s in PROV_ALIAS.items() for a in s.split('|')]
KW = [(rx(a), kid, st) for a, kid, st in sorted(KW, key=lambda t: -len(t[0]))]
TAK = re.compile(r'KANTOR WILAYAH|\bWILAYAH [IVXL]+\b|\bREGIONAL\b|UPT IMIGRASI|\bWILAYAH (SUMATERA|JAWA|KALIMANTAN|SULAWESI|MALUKU|PAPUA)')


@functools.lru_cache(maxsize=None)
def lokasi(text):
    """-> (id kab/kota, status) status: daerah | provinsi | pusat | tak_spesifik"""
    segs = text.split('|')
    if len(segs) > 1:  # segmen paling kanan paling spesifik (mis. "RSUP Kariadi Semarang | RSUD Batang")
        for s in reversed(segs):
            r = lokasi(s)
            if r[1] in ('daerah', 'provinsi'):
                return r
    u = text.upper()
    for _, r, kid in EXPL:
        if r.search(u):
            return kid, 'daerah'
    for r, kid, st in KW:
        if r.search(u):
            if st == 'provinsi' and TAK.search(u):  # "Wilayah Maluku Papua", "Regional Sulawesi, Maluku, ..." = lintas provinsi
                break
            return kid, st
    return PUSAT, 'tak_spesifik' if TAK.search(u) else 'pusat'


nm = lambda t: KAB[lokasi(t)[0]]['nama']
assert nm('X | PUSKESMAS TARABINTANG KAB. HUMBANG HASUNDUTAN') == 'Humbang Hasundutan'
assert nm('Kab. Pangkajene Kepulauan') == 'Pangkajene Kepulauan'
assert nm('Kota Kediri') == 'Kota Kediri' and nm('Kab. Kediri') == 'Kediri'
assert nm('POLDA PAPUA TENGAH') == 'Nabire'
assert nm('x | UIN Sultan Maulana Hasanuddin Banten') == 'Kota Serang'
assert nm('x | Politeknik Negeri Malang') == 'Kota Malang'
assert nm('KEPOLISIAN | POLDA METRO JAYA | DITRESKRIMUM') == 'Kota Administrasi Jakarta Pusat'
assert nm('BKKBN | Perwakilan BKKBN Provinsi Kepulauan Bangka Belitung') == 'Kota Pangkal Pinang'
assert nm('Kemenkes | RSUP Dr. Kariadi Semarang | RS UMUM DAERAH BATANG') == 'Batang'
assert lokasi('Kementerian Kehutanan | Sekretariat Jenderal') == (PUSAT, 'pusat')
assert lokasi('Kementerian Hukum - Kantor Wilayah')[1] == 'tak_spesifik'
assert lokasi('Kemenhut | Ditjen Gakkum | Balai Penegakan Hukum Kehutanan Wilayah Maluku Papua')[1] == 'tak_spesifik'
assert lokasi('Regional Sulawesi, Maluku, Papua, Bali, dan Nusa Tenggara')[1] == 'tak_spesifik'

# ---------- formasi ----------
ijz = {x['id']: x for x in csv.DictReader(open(IJAZAH, encoding='utf-8-sig'))}
D = collections.defaultdict(dict)  # kamus string per kolom


def code(col, s):
    d = D[col]
    return d.setdefault(s, len(d))


cols = collections.defaultdict(list)
for x in csv.DictReader(open(FORMASI, encoding='utf-8-sig')):
    kid, st = lokasi(x['lokasi_formasi'])
    c = ijz.get(x['id'])
    s2 = c and 'S-2' in x['group_pendidikan'].split(' | ')  # PDDIKTI hanya untuk formasi S-2
    for col, v in (('kab', kid), ('st', st), ('ins', x['instansi']), ('jab', x['nama_jabatan']),
                   ('pg', x['jenis_pengadaan']), ('jf', x['jenis_formasi']), ('jen', x['group_pendidikan'] or '-'),
                   ('pend', x['nama_pendidikan'] or '-'), ('lok', x['lokasi_formasi']),
                   ('pdd', c['pddikti_indikasi_nonpns'] if s2 else ''), ('pdj', c['pddikti_jml_dosen'] if s2 else ''),
                   ('pdp', c['pddikti_prodi'] if s2 else ''), ('ev', x['nama_event']), ('kd', x['jabatan_kode']),
                   ('job', x['jobdesc']), ('syr', x['persyaratan']), ('usia', f"{x['usia_min']}–{x['usia_max']}"),
                   ('str', x['is_butuh_str'] or '0'), ('dis', x['is_disabilitas'] or '0')):
        cols[col].append(code(col, v))
    cols['k'].append(int(x['jumlah'] or 0))
    cols['g1'].append(int(x['penghasilan_min'] or 0))
    cols['g2'].append(int(x['penghasilan_max'] or 0))
    cols['np'].append(int(x['jumlah_pendidikan'] or 0))

print('formasi:', len(cols['k']), {s: cols['st'].count(i) for s, i in D['st'].items()})
miss = collections.Counter()
for t, i in D['lok'].items():
    if lokasi(t)[1] == 'pusat':
        miss[' | '.join(t.split(' | ')[:3])] += 1
print('contoh lokasi yang dianggap pusat:')
for t, n in miss.most_common(40):
    print(f'  {n:4} {t}')

kursi = collections.Counter()
for i, ins in enumerate(cols['ins']):
    kursi[ins] += cols['k'][i]
INS = list(D['ins'])
pel = {}
for x in csv.DictReader(open(PELAMAR, encoding='utf-8-sig')):
    assert x['instansi'] in D['ins'], 'instansi tidak ada di data formasi: ' + x['instansi']
    n = kursi[D['ins'][x['instansi']]]
    pel[x['instansi']] = dict(p=int(x['pelamar']), s=int(x['submit']), kursi=n)
print('rasio pelamar/kursi:', {k[:20]: round(v['p'] / v['kursi'], 1) for k, v in sorted(pel.items(), key=lambda t: t[1]['p'] / t[1]['kursi'])})
data = dict(cols={k: v for k, v in cols.items()}, dict={k: list(d) for k, d in D.items()},
            kab={k: v for k, v in KAB.items()}, pelamar=pel, pelamar_asof=PELAMAR_ASOF)
html = open('template.html').read()
html = html.replace('/*LEAFLET_CSS*/', open(LF + 'leaflet.css').read()).replace('/*LEAFLET_JS*/', open(LF + 'leaflet.js').read())
html = html.replace('/*GEO*/null', json.dumps(geo, separators=(',', ':'))).replace('/*DATA*/null', json.dumps(data, ensure_ascii=False, separators=(',', ':')))
open('index.html', 'w').write(html)
print('OK index.html', round(len(html) / 1e6, 1), 'MB')
