import csv
import re
from collections import defaultdict
from pprint import pprint


PHONE_PATTERN = re.compile(
    r'(\+7|8)\s*\(*(\d{3})\)*\s*\-*(\d{3})\-*(\d{2})\-*(\d{2})(\s*\(*(доб\.|доб)\.?\s*(\d+)\)*)?'
)

with open('phonebook_raw.csv', encoding='utf-8') as f:
  rows = csv.reader(f, delimiter=',')
  contacts_list = list(rows)
pprint(contacts_list)

headers = contacts_list[0]
contacts = contacts_list[1:]

for contact in contacts:
    while len(contact) < len(headers):
        contact.append('')

def fix_name_fields(contact):
    full_name = ' '.join(contact[:3]).strip().split()
    full_name = [part for part in full_name if part]

    lastname = full_name[0] if len(full_name) > 0 else ''
    firstname = full_name[1] if len(full_name) > 1 else ''
    surname = full_name[2] if len(full_name) > 2 else ''

    return [lastname, firstname, surname] + contact[3:]


fixed_contacts = [fix_name_fields(contact) for contact in contacts]

def fix_phone(phone):
    phone = phone.strip()
    if not phone:
        return ''

    match = PHONE_PATTERN.search(phone)
    if not match:
        return phone

    code = match.group(2)
    num1 = match.group(3)
    num2 = match.group(4)
    num3 = match.group(5)
    ext = match.group(8)

    formatted = f'+7({code}){num1}-{num2}-{num3}'
    if ext:
        formatted += f' доб.{ext}'

    return formatted

for contact in fixed_contacts:
    contact[5] = fix_phone(contact[5])

max_len = max(len(contact) for contact in fixed_contacts)

merged = defaultdict(lambda: [''] * max_len)

for contact in fixed_contacts:
    key = (contact[0], contact[1])

    if len(merged[key]) < len(contact):
        merged[key] = merged[key] + [''] * (len(contact) - len(merged[key]))

    for i, value in enumerate(contact):
        if value and (not merged[key][i]):
            merged[key][i] = value

merged_contacts = [headers] + list(merged.values())

with open('phonebook.csv', 'w', encoding='utf-8', newline='') as f:
    writer = csv.writer(f, delimiter=',')
    writer.writerows(merged_contacts)

print('Адресная книга успешно обработана и сохранена в "phonebook.csv"')
