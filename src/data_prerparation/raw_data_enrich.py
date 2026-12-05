#here will follow the change of the raw data their enrichment but also the error adding
from faker import Faker
import pandas as pd
import random
import re
from unidecode import unidecode
from datetime import date, timedelta, datetime


 
def to_clean_latin(text):
    #Transforms Greek and Cyrillic texts to latin
    text = text.replace(' ', '')
    latin = unidecode(str(text).lower())
    return re.sub(r'[^a-z]', '', latin)

random.seed(42)
Faker.seed(42)

                                                                            #enrichment of table olist_customers_dataset.csv

df_customers = pd.read_csv(r'C:\Users\user\Desktop\thesis\raw_data\olist_customers_dataset.csv')

#we drop the collum customer_unique_id since it is of no use

df_customers = df_customers.drop(columns= ['customer_unique_id'])
df_customers = df_customers.drop(columns= ['customer_state'])
df_customers = df_customers.drop(columns= ['customer_city'])

faker_el = Faker('el_GR')
faker_en = Faker('en_US')
faker_ru = Faker('ru_RU')

n = len(df_customers)

generators = random.choices(
    [faker_el, faker_en, faker_ru],
    weights=[0.13, 0.80, 0.07],
    k=n
)

df_customers['customer_fullname'] = [g.name() for g in generators]                                          #fullname

domains = [                                                                                                 #email
    faker_en.free_email_domain() if random.random() < 0.75 else faker_en.domain_name() 
    for _ in range(n)
    ]                
df_customers['customer_email'] = [f'{to_clean_latin(fullname)}@{domain}' for fullname, domain in zip(df_customers['customer_fullname'], domains)]

df_customers['customer_tax_id'] = [faker_el.numerify('#########') for _ in range(n)]                        #tax_id

df_customers['customer_phone'] = [g.phone_number() for g in generators]                                              #phone number

df_customers['customer_country'] = [g.country() for g in generators]                                                 #country

df_customers['customer_ip'] = [g.ipv4() for g in generators]                                                  #ip

start_threashold = date(1940, 1, 1)
end_threashold = date(1998, 1, 1)

days_between = (end_threashold - start_threashold).days

df_customers['customer_dob'] = [(start_threashold + timedelta(days=random.randint(0, days_between))) for _ in range(n)]     #dob


start_threashold_datetime = datetime(2019, 1, 1, 8, 0, 0)
end_threashold_datetime = datetime(2026, 1, 1, 20, 0, 0)

diff_seconds= int((end_threashold_datetime - start_threashold_datetime).total_seconds())

df_customers['customer_last_login_timestamp'] = [(start_threashold_datetime + timedelta(seconds=random.randint(0, diff_seconds))) for _ in range(n)]    #last_login_timestamp

df_customers.to_csv('enriched_data/enriched_olist_customers_dataset.csv', index=False)