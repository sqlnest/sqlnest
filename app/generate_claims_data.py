#!/usr/bin/env python3
"""Generate a fictional health insurance claims dataset for the SQL practice tool.

Everything here is made up. Service codes are invented (CPT codes are licensed by
the AMA); diagnosis codes are public ICD-10-CM codes.

Rules the data follows:
  - Claim totals equal the sum of their lines, and allowed = paid + member share.
  - Member share: yearly deductible, then 20% coinsurance, up to the out-of-pocket max.
    In-network preventive care is paid in full.
  - Denied: service after coverage ended, received more than 180 days after service,
    out of network on HMO/EPO plans (except emergencies), exact duplicates,
    and some missing authorizations and non-covered services.
  - Pending: not yet processed on the snapshot date (2025-01-31).
"""

import os
import random
from datetime import date, timedelta

random.seed(2024)  # Reproducible

SNAPSHOT = date(2025, 1, 31)
FIRST_SERVICE, LAST_SERVICE = date(2023, 1, 1), date(2024, 12, 31)
NUM_SUBSCRIBERS = 420
NUM_VISITS = 6000
TIMELY_FILING_DAYS = 180

FEMALE = ['Mary', 'Linda', 'Susan', 'Karen', 'Nancy', 'Lisa', 'Sandra', 'Ashley', 'Emily', 'Donna', 'Carol',
          'Amanda', 'Melissa', 'Rebecca', 'Laura', 'Amy', 'Angela', 'Anna', 'Nicole', 'Grace', 'Maria', 'Priya']
MALE = ['James', 'Robert', 'Michael', 'David', 'William', 'Joseph', 'Thomas', 'Daniel', 'Matthew', 'Anthony',
        'Mark', 'Steven', 'Andrew', 'Kevin', 'Brian', 'George', 'Jason', 'Ryan', 'Jacob', 'Eric', 'Luis', 'Omar']
LAST = ['Smith', 'Johnson', 'Williams', 'Brown', 'Jones', 'Garcia', 'Miller', 'Davis', 'Rodriguez', 'Martinez',
        'Wilson', 'Anderson', 'Taylor', 'Moore', 'Jackson', 'Lee', 'Perez', 'Thompson', 'White', 'Harris', 'Clark',
        'Lewis', 'Robinson', 'Walker', 'Young', 'Allen', 'King', 'Wright', 'Torres', 'Nguyen', 'Hill', 'Green',
        'Adams', 'Nelson', 'Baker', 'Rivera', 'Campbell', 'Mitchell', 'Carter', 'Patel', 'Kim', 'Morgan', 'Cooper']
STATES = ['OH', 'PA', 'TX', 'FL', 'GA']

GROUP_NAMES = [
    ('Quillmark Logistics', 'Transportation'), ('Fernhollow Foods', 'Manufacturing'), ('Brightanvil Steel', 'Manufacturing'),
    ('Lumenport Software', 'Technology'), ('Oakspindle Furniture', 'Retail'), ('Tidewren Hotels', 'Hospitality'),
    ('Copperfinch Electric', 'Construction'), ('Marlowick Schools', 'Education'), ('Pinequarry Builders', 'Construction'),
    ('Silverthistle Bank', 'Finance'), ('Northglade Grocers', 'Retail'), ('Juniperline Trucking', 'Transportation'),
    ('Cobaltfern Analytics', 'Technology'), ('Harrowgate Plastics', 'Manufacturing'), ('Willowmere College', 'Education'),
    ('Amberkite Media', 'Technology'), ('Stonepetal Restaurants', 'Hospitality'), ('Driftmoor Insurance Agency', 'Finance'),
    ('Redlantern Auto Parts', 'Retail'), ('Foxglen Landscaping', 'Construction'),
]
# plan_id, name, type, deductible, out-of-pocket max, monthly premium per member
PLANS = [
    (1, 'Choice PPO 500', 'PPO', 500, 3000, 612.00), (2, 'Choice PPO 1500', 'PPO', 1500, 5000, 518.00),
    (3, 'Select HMO 250', 'HMO', 250, 2500, 486.00), (4, 'Select HMO 1000', 'HMO', 1000, 4000, 421.00),
    (5, 'Connect EPO 750', 'EPO', 750, 3500, 455.00), (6, 'Saver HDHP 3000', 'HDHP', 3000, 6500, 338.00),
]

ADULT_ROUTINE, CHILD_ROUTINE = ('Z00.00', 'Routine adult exam'), ('Z00.129', 'Routine child exam')
# service code: (category, low price, high price)
SERVICES = {
    'OFFICE-NEW': ('Office Visit', 180, 340), 'OFFICE-EST': ('Office Visit', 110, 230),
    'PREVENTIVE': ('Preventive', 190, 340), 'VACCINE': ('Preventive', 40, 160),
    'LAB-BASIC': ('Lab', 35, 140), 'LAB-PANEL': ('Lab', 90, 320),
    'XRAY': ('Imaging', 120, 420), 'MRI': ('Imaging', 1100, 3200), 'CT-SCAN': ('Imaging', 700, 2400),
    'THERAPY-60': ('Behavioral Health', 140, 260), 'PT-SESSION': ('Physical Therapy', 90, 190),
    'PROCEDURE': ('Procedure', 250, 1400), 'ER-VISIT': ('Emergency', 900, 3600),
    'INPATIENT-DAY': ('Inpatient', 2400, 5800), 'SURGERY': ('Surgery', 5200, 26000),
}
# specialty: (claim type, share of visits, providers per state, diagnoses, possible visits)
SPECIALTIES = {
    'Family Medicine': ('Professional', 34, 5,
        [('I10', 'High blood pressure'), ('E11.9', 'Type 2 diabetes'), ('J06.9', 'Upper respiratory infection'),
         ('E78.5', 'High cholesterol'), ('K21.9', 'Acid reflux')],
        [['OFFICE-EST'], ['OFFICE-EST', 'LAB-BASIC'], ['OFFICE-EST', 'LAB-PANEL', 'LAB-BASIC'], ['OFFICE-NEW', 'LAB-PANEL']]),
    'Pediatrics': ('Professional', 12, 2,
        [('J06.9', 'Upper respiratory infection'), ('J45.909', 'Asthma')],
        [['OFFICE-EST'], ['OFFICE-EST', 'LAB-BASIC'], ['OFFICE-NEW']]),
    'Cardiology': ('Professional', 8, 2, [('I10', 'High blood pressure'), ('R07.9', 'Chest pain')],
        [['OFFICE-EST', 'PROCEDURE'], ['OFFICE-NEW', 'PROCEDURE', 'LAB-PANEL']]),
    'Orthopedics': ('Professional', 9, 2, [('M54.50', 'Low back pain'), ('M25.561', 'Right knee pain')],
        [['OFFICE-NEW', 'XRAY'], ['OFFICE-EST', 'PROCEDURE'], ['OFFICE-EST', 'MRI']]),
    'Physical Therapy': ('Professional', 10, 2, [('M54.50', 'Low back pain'), ('M25.561', 'Right knee pain')],
        [['PT-SESSION'], ['PT-SESSION', 'PT-SESSION']]),
    'Behavioral Health': ('Professional', 11, 2, [('F41.1', 'Generalized anxiety'), ('F32.A', 'Depression')],
        [['THERAPY-60']]),
    'Hospital': ('Institutional', 16, 2,
        [('R07.9', 'Chest pain'), ('J18.9', 'Pneumonia'), ('R10.9', 'Abdominal pain'), ('K35.80', 'Acute appendicitis')],
        [['ER-VISIT', 'LAB-PANEL'], ['ER-VISIT', 'CT-SCAN', 'LAB-PANEL'], ['ER-VISIT', 'XRAY'],
         ['INPATIENT-DAY', 'LAB-PANEL', 'CT-SCAN'], ['SURGERY', 'INPATIENT-DAY', 'LAB-PANEL']]),
}
NEEDS_AUTH = {'MRI', 'CT-SCAN', 'INPATIENT-DAY', 'SURGERY'}
HOSPITAL_NAMES = ['Alderbrook', 'Crestfall', 'Danfern', 'Eastmarrow', 'Glenwick', 'Highmoss', 'Ironvale', 'Larkmere',
                  'Mossbridge', 'Thornfield']


def month_start(d):
    return d.replace(day=1)


def month_end(d):
    return (d.replace(day=28) + timedelta(days=4)).replace(day=1) - timedelta(days=1)


def rand_date(lo, hi):
    return lo + timedelta(days=random.randint(0, (hi - lo).days))


# --- Employer groups ---
groups = [(i, name, industry, random.choice(STATES), month_start(rand_date(date(2018, 1, 1), date(2022, 1, 1))),
           random.choice(['Fully Insured', 'Self-Funded']))
          for i, (name, industry) in enumerate(GROUP_NAMES, 1)]
group_weights = [random.choice([1, 2, 3, 5]) for _ in groups]
group_plans = {g[0]: random.sample([p[0] for p in PLANS], random.choice([1, 2, 2, 3])) for g in groups}

# --- Members (subscribers, then their spouses and children) ---
members = []


def add_member(first, last, dob, gender, relationship, subscriber_id, base):
    member_id = 1001 + len(members)
    members.append({'member_id': member_id, 'subscriber_id': subscriber_id or member_id, 'first_name': first,
                    'last_name': last, 'date_of_birth': dob, 'gender': gender, 'relationship': relationship, **base})
    return member_id


for _ in range(NUM_SUBSCRIBERS):
    group = random.choices(groups, weights=group_weights)[0]
    start = month_start(rand_date(date(2022, 1, 1), date(2024, 6, 30)))
    end = month_end(rand_date(start + timedelta(days=120), date(2024, 11, 30))) if random.random() < 0.18 else None
    base = {'state': group[3], 'group_id': group[0], 'plan_id': random.choice(group_plans[group[0]]),
            'coverage_start': start, 'coverage_end': end}
    gender, last = random.choice('FM'), random.choice(LAST)
    dob = rand_date(date(1960, 1, 1), date(1999, 12, 31))
    sub = add_member(random.choice(FEMALE if gender == 'F' else MALE), last, dob, gender, 'Subscriber', None, base)
    if random.random() < 0.45:
        g = random.choice('FM')
        spouse_dob = min(dob + timedelta(days=random.randint(-1500, 1500)), date(1999, 12, 31))
        add_member(random.choice(FEMALE if g == 'F' else MALE), last, spouse_dob, g, 'Spouse', sub, base)
    if random.random() < 0.40:
        oldest = max(date(2000, 1, 1), dob + timedelta(days=22 * 365))
        for _ in range(random.choice([1, 1, 2, 2, 3])):
            if oldest < date(2021, 12, 31):
                g = random.choice('FM')
                add_member(random.choice(FEMALE if g == 'F' else MALE), last, rand_date(oldest, date(2021, 12, 31)),
                           g, 'Child', sub, base)

# --- Providers ---
providers, hospital_names = [], iter(HOSPITAL_NAMES)
used_names = set()
for state in STATES:
    for specialty, (_, _, count, _, _) in SPECIALTIES.items():
        for n in range(count):
            if specialty == 'Hospital':
                name = f'{next(hospital_names)} Hospital'
            else:
                while True:
                    name = f'Dr. {random.choice(FEMALE + MALE)} {random.choice(LAST)}'
                    if name not in used_names:
                        break
            used_names.add(name)
            network = 'In-Network' if n == 0 or random.random() < 0.75 else 'Out-of-Network'
            providers.append({'provider_id': 201 + len(providers), 'provider_name': name, 'specialty': specialty,
                              'state': state, 'network_status': network, 'denial_factor': random.choice([0.4, 1, 1, 1, 3])})
by_place = {}
for p in providers:
    by_place.setdefault((p['state'], p['specialty']), []).append(p)

# --- Visits (a few members use far more care than others; some use none) ---
usage = [0 if random.random() < 0.07 else random.paretovariate(1.3) for _ in members]
usage = [min(u, 12) for u in usage]
visits, seen = [], set()
while len(visits) < NUM_VISITS:
    m = random.choices(members, weights=usage)[0]
    covered_from = max(FIRST_SERVICE, m['coverage_start'])
    covered_to = min(LAST_SERVICE, m['coverage_end'] or LAST_SERVICE)
    if m['coverage_end'] and m['coverage_end'] < date(2024, 11, 1) and random.random() < 0.06:
        service = rand_date(m['coverage_end'] + timedelta(days=1), min(LAST_SERVICE, m['coverage_end'] + timedelta(days=75)))
        if service < FIRST_SERVICE:
            continue
    elif covered_from <= covered_to:
        service = rand_date(covered_from, covered_to)
    else:
        continue
    age = (service - m['date_of_birth']).days / 365.25
    names = [s for s in SPECIALTIES if (s != 'Pediatrics' or age < 18) and not (age < 18 and s in ('Family Medicine', 'Cardiology'))]
    specialty = random.choices(names, weights=[SPECIALTIES[s][1] for s in names])[0]
    options = by_place[(m['state'], specialty)]
    provider = random.choices(options, weights=[8 if p['network_status'] == 'In-Network' else 1 for p in options])[0]
    if (m['member_id'], provider['provider_id'], service) in seen:
        continue
    seen.add((m['member_id'], provider['provider_id'], service))
    claim_type, _, _, diagnoses, templates = SPECIALTIES[specialty]
    if specialty in ('Family Medicine', 'Pediatrics') and random.random() < 0.28:
        diagnosis = CHILD_ROUTINE if age < 18 else ADULT_ROUTINE
        codes = ['PREVENTIVE'] + (['VACCINE'] if random.random() < 0.5 else [])
    else:
        diagnosis = random.choice(diagnoses)
        weights = [5, 4, 4, 2, 1] if specialty == 'Hospital' else None
        codes = random.choices(templates, weights=weights)[0]
    lines = []
    for code in codes:
        units = random.choice([1, 2, 2, 3, 4]) if code == 'INPATIENT-DAY' else 1
        _, low, high = SERVICES[code]
        lines.append((code, units, units * random.randint(low * 100, high * 100)))  # amounts are in cents
    late = random.random() < 0.015
    received = service + timedelta(days=random.randint(TIMELY_FILING_DAYS + 1, 260) if late else min(90, 2 + int(random.expovariate(1 / 9))))
    if received <= SNAPSHOT:
        visits.append({'m': m, 'p': provider, 'type': claim_type, 'dx': diagnosis, 'service': service,
                       'received': received, 'lines': lines, 'duplicate': False})
for v in random.sample(visits, 70):  # the same claim, accidentally sent again
    again = v['received'] + timedelta(days=random.randint(3, 40))
    if again <= SNAPSHOT and (again - v['service']).days <= TIMELY_FILING_DAYS:
        visits.append({**v, 'received': again, 'duplicate': True})
visits.sort(key=lambda v: (v['received'], v['m']['member_id'], v['p']['provider_id'], v['duplicate']))

# --- Process claims in the order they were received ---
plan_by_id = {p[0]: p for p in PLANS}
spent = {}  # (member, year) -> [deductible met, out-of-pocket met]
claims, claim_lines = [], []
for claim_id, v in enumerate(visits, 500001):
    m, p, plan = v['m'], v['p'], plan_by_id[v['m']['plan_id']]
    codes = {code for code, _, _ in v['lines']}
    out_of_network = p['network_status'] == 'Out-of-Network'
    processed = v['received'] + timedelta(days=min(60, 2 + int(random.expovariate(1 / (16 if v['type'] == 'Institutional' else 8)))))
    reason = None
    if v['duplicate']:
        reason = 'Duplicate claim'
    elif m['coverage_end'] and v['service'] > m['coverage_end']:
        reason = 'Coverage ended'
    elif (v['received'] - v['service']).days > TIMELY_FILING_DAYS:
        reason = 'Timely filing'
    elif out_of_network and plan[2] in ('HMO', 'EPO') and 'ER-VISIT' not in codes:
        reason = 'Out of network'
    elif codes & NEEDS_AUTH and 'ER-VISIT' not in codes and random.random() < 0.10 * p['denial_factor']:
        reason = 'Missing authorization'
    elif random.random() < 0.02 * p['denial_factor']:
        reason = 'Not a covered service'
    status = 'Pending' if processed > SNAPSHOT else 'Denied' if reason else 'Paid'
    if status == 'Pending':
        processed = reason = None

    met = spent.setdefault((m['member_id'], v['service'].year), [0, 0])
    deductible, oop_max = plan[3] * 100, plan[4] * 100
    rate = random.uniform(0.72, 0.9) if out_of_network else random.uniform(0.45, 0.7)
    totals = [0, 0, 0, 0]
    for n, (code, units, billed) in enumerate(v['lines'], 1):
        if status == 'Pending':
            amounts = (billed, None, None, None)
        elif status == 'Denied':
            amounts = (billed, 0, 0, 0)
        else:
            allowed, share = round(billed * rate), 0
            if SERVICES[code][0] != 'Preventive' or out_of_network:
                to_deductible = min(allowed, deductible - met[0])
                share = min(to_deductible + round((allowed - to_deductible) * 0.2), oop_max - met[1])
                met[0] += to_deductible
                met[1] += share
            amounts = (billed, allowed, allowed - share, share)
        totals = [None if a is None else t + a for t, a in zip(totals, amounts)]
        claim_lines.append((len(claim_lines) + 1, claim_id, n, code, SERVICES[code][0], units, *amounts))
    claims.append((claim_id, m['member_id'], p['provider_id'], v['type'], *v['dx'], v['service'], v['received'],
                   processed, status, reason, *totals))

# --- Write SQL file ---
SCHEMA = """CREATE TABLE employer_groups (
  group_id INTEGER PRIMARY KEY,
  group_name TEXT NOT NULL,
  industry TEXT,
  state TEXT,
  effective_date TEXT,
  funding_type TEXT
);
CREATE TABLE plans (
  plan_id INTEGER PRIMARY KEY,
  plan_name TEXT NOT NULL,
  plan_type TEXT,
  deductible REAL,
  out_of_pocket_max REAL,
  monthly_premium REAL
);
CREATE TABLE members (
  member_id INTEGER PRIMARY KEY,
  subscriber_id INTEGER REFERENCES members(member_id),
  first_name TEXT NOT NULL,
  last_name TEXT NOT NULL,
  date_of_birth TEXT,
  gender TEXT,
  relationship TEXT,
  state TEXT,
  group_id INTEGER REFERENCES employer_groups(group_id),
  plan_id INTEGER REFERENCES plans(plan_id),
  coverage_start TEXT,
  coverage_end TEXT
);
CREATE TABLE providers (
  provider_id INTEGER PRIMARY KEY,
  provider_name TEXT NOT NULL,
  specialty TEXT,
  state TEXT,
  network_status TEXT
);
CREATE TABLE claims (
  claim_id INTEGER PRIMARY KEY,
  member_id INTEGER REFERENCES members(member_id),
  provider_id INTEGER REFERENCES providers(provider_id),
  claim_type TEXT,
  diagnosis_code TEXT,
  diagnosis TEXT,
  service_date TEXT,
  received_date TEXT,
  processed_date TEXT,
  status TEXT,
  denial_reason TEXT,
  billed_amount REAL,
  allowed_amount REAL,
  paid_amount REAL,
  member_amount REAL
);
CREATE TABLE claim_lines (
  line_id INTEGER PRIMARY KEY,
  claim_id INTEGER REFERENCES claims(claim_id),
  line_number INTEGER,
  service_code TEXT,
  service_category TEXT,
  units INTEGER,
  billed_amount REAL,
  allowed_amount REAL,
  paid_amount REAL,
  member_amount REAL
);"""


def sql_val(v):
    if v is None:
        return 'NULL'
    if isinstance(v, (str, date)):
        return "'" + str(v).replace("'", "''") + "'"
    return str(v)


def dollars(row, start):
    return row[:start] + tuple(None if c is None else f'{c // 100}.{c % 100:02d}' for c in row[start:])


def literal(row, start):
    return ', '.join([sql_val(v) for v in row[:start]] + ['NULL' if v is None else v for v in row[start:]])


MEMBER_COLUMNS = ['member_id', 'subscriber_id', 'first_name', 'last_name', 'date_of_birth', 'gender', 'relationship',
                  'state', 'group_id', 'plan_id', 'coverage_start', 'coverage_end']
tables = {
    'employer_groups': [', '.join(map(sql_val, g)) for g in groups],
    'plans': [', '.join(map(sql_val, p)) for p in PLANS],
    'members': [', '.join(sql_val(m[c]) for c in MEMBER_COLUMNS) for m in members],
    'providers': [', '.join(sql_val(p[c]) for c in ['provider_id', 'provider_name', 'specialty', 'state', 'network_status'])
                  for p in providers],
    'claims': [literal(dollars(c, 11), 11) for c in claims],
    'claim_lines': [literal(dollars(line, 6), 6) for line in claim_lines],
}

output_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'claims.sql')
with open(output_path, 'w') as f:
    f.write('-- Health Insurance Claims Dataset for SQL Practice (all data is fictional)\n')
    f.write('-- Generated by generate_claims_data.py\n\n' + SCHEMA + '\n\n')
    for name, rows in tables.items():
        for i in range(0, len(rows), 500):
            f.write(f'INSERT INTO {name} VALUES\n' + ',\n'.join(f'({r})' for r in rows[i:i + 500]) + ';\n')

for name, rows in tables.items():
    print(f'{name}: {len(rows)}')
print(f'File size: {os.path.getsize(output_path) / 1024:.0f} KB')
