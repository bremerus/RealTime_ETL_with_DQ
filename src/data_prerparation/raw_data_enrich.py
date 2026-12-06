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





                                                                        #Orders






df_orders = pd.read_csv(r'C:\Users\user\Desktop\thesis\raw_data\olist_orders_dataset.csv')

cust_generator_map = dict(zip(df_customers['customer_id'], generators))                                                 #synchronise the orders country with customer country

cust_street_map = {cid: gen.street_address() for cid, gen in cust_generator_map.items()}
cust_zip_map = {cid : gen.postcode() for cid, gen in cust_generator_map.items()}

df_orders = pd.merge(
    df_orders, df_customers[['customer_id', 'customer_country']],
    on='customer_id',
    how='left'
).rename(columns={'customer_country': 'order_shipping_country'})



df_orders['order_shipping_street'] = df_orders['customer_id'].map(cust_street_map)
df_orders['order_zipcode'] = df_orders['customer_id'].map(cust_zip_map)

#ena pososto twn dieuthinsevn ana pelati tha einai se diaforetikew gia na mhn einai panta sto idio

alt_idx = df_orders.sample(frac=0.20, random_state=42).index

df_orders.loc[alt_idx, 'order_shipping_street'] = [
    cust_generator_map[cid].street_address() for cid in df_orders.loc[alt_idx, 'customer_id']
]

df_orders.loc[alt_idx, 'order_zipcode'] = [
    cust_generator_map[cid].postcode() for cid in df_orders.loc[alt_idx, 'customer_id']
]

df_orders.to_csv(r'C:\Users\user\Desktop\thesis\enriched_data/enriched_olist_orders_dataset.csv', index=False)


                                                                                    #reviews


df_reviews = pd.read_csv(r'C:\Users\user\Desktop\thesis\raw_data\olist_order_reviews_dataset.csv')              #we generate reviews based on cutomer's language and review rate

df_reviews = df_reviews.drop(columns=['review_comment_title'])

language_map = {faker_el : 'gr', faker_en : 'en', faker_ru : 'ru'}
customer_language_map = {cid : language_map[gen] for cid, gen in cust_generator_map.items()}

order_language_map = dict(zip(df_orders['order_id'], df_orders['customer_id'].map(customer_language_map)))

df_reviews['review_language'] = df_reviews['order_id'].map(order_language_map)


# returns a review based on the rating
def pick_review(language : str, rating : int): 
    parts = {
    'gr': {
        'pos': {
            'intro': ['Πολύ ικανοποιημένος.', 'Άψογη αγορά!', 'Όλα τέλεια.', 'Το προτείνω ανεπιφύλακτα.'],
            'prod': ['Εξαιρετική ποιότητα κατασκευής.', 'Ακριβώς όπως στη φωτογραφία.', 'Πολύ καλό για την τιμή του.', 'Φαίνεται πολύ ανθεκτικό.'],
            'ship': ['Ήρθε πολύ γρήγορα.', 'Άψογη συσκευασία.', 'Παρέλαβα νωρίτερα από το αναμενόμενο.', 'Ευγενικότατος ο courier.']
        },
        'neu': {
            'intro': ['Μέτρια εμπειρία.', 'Καλό γενικά.', 'Ούτε κρύο ούτε ζέστη.', 'Αποδεκτό.'],
            'prod': ['Η ποιότητα είναι απλώς ικανοποιητική.', 'Κάνει τη δουλειά του, τίποτα παραπάνω.', 'Λίγο ακριβό για αυτό που προσφέρει.', 'Μέτρια υλικά.'],
            'ship': ['Άργησε λίγο η αποστολή.', 'Η συσκευασία ήταν ταλαιπωρημένη.', 'Κανονικός χρόνος παράδοσης.', 'Χρειάστηκε να περιμένω αρκετά.']
        },
        'neg': {
            'intro': ['Πολύ απογοητευμένος.', 'Μακριά!', 'Κακή αγορά.', 'Δεν αξίζει τα λεφτά του.'],
            'prod': ['Χαμηλή ποιότητα κατασκευής.', 'Δεν ανταποκρίνεται στην περιγραφή.', 'Ήρθε ελαττωματικό.', 'Χάλασε από την πρώτη μέρα.'],
            'ship': ['Άργησε πάρα πολύ να έρθει.', 'Χάλια συσκευασία.', 'Κακή εξυπηρέτηση.', 'Έφτασε χτυπημένο.']
        }
    },
    'en': {
        'pos': {
            'intro': ['Very satisfied.', 'Great purchase!', 'Everything was perfect.', 'Highly recommended.'],
            'prod': ['Excellent build quality.', 'Looks just like the pictures.', 'Great value for money.', 'Feels very durable.'],
            'ship': ['Arrived super fast.', 'Well packaged.', 'Delivered earlier than expected.', 'Smooth delivery.']
        },
        'neu': {
            'intro': ['Average experience.', 'Decent overall.', 'Just okay.', 'Acceptable.'],
            'prod': ['Quality is merely satisfactory.', 'Does the job, nothing special.', 'A bit pricey for what it is.', 'Average materials.'],
            'ship': ['Shipping took a bit long.', 'Box was slightly damaged.', 'Standard delivery time.', 'Had to wait longer than expected.']
        },
        'neg': {
            'intro': ['Very disappointed.', 'Stay away!', 'Terrible purchase.', 'Not worth the money.'],
            'prod': ['Poor build quality.', 'Does not match the description.', 'Arrived defective.', 'Broke on the first day.'],
            'ship': ['Arrived way too late.', 'Terrible packaging.', 'Poor customer service.', 'Arrived damaged.']
        }
    },
    'ru': {
        'pos': {
            'intro': ['Очень доволен.', 'Отличная покупка!', 'Все прошло идеально.', 'Однозначно рекомендую.'],
            'prod': ['Отличное качество сборки.', 'Точно как на фото.', 'Отличное соотношение цены и качества.', 'Выглядит очень надежно.'],
            'ship': ['Пришло очень быстро.', 'Хорошо упаковано.', 'Доставили раньше срока.', 'Отличная доставка.']
        },
        'neu': {
            'intro': ['Средний опыт.', 'В целом неплохо.', 'Ничего особенного.', 'Приемлемо.'],
            'prod': ['Качество просто удовлетворительное.', 'Со своей задачей справляется.', 'Немного дороговато для такого товара.', 'Средние материалы.'],
            'ship': ['Доставка заняла много времени.', 'Коробка была немного помята.', 'Обычное время доставки.', 'Пришлось долго ждать.']
        },
        'neg': {
            'intro': ['Очень разочарован.', 'Не советую!', 'Ужасная покупка.', 'Не стоит своих денег.'],
            'prod': ['Плохое качество.', 'Не соответствует описанию.', 'Пришел с браком.', 'Сломался в первый же день.'],
            'ship': ['Пришло слишком поздно.', 'Ужасная упаковка.', 'Плохой сервис.', 'Доставили поврежденным.']
        }
    }
    }
    if rating == 5:
        opinion = 'pos'
    elif rating >= 3:
        opinion = 'neu'
    else:
        opinion = 'neg'

    review = parts[language][opinion]
    category = random.choice(['intro', 'prod', 'ship'])
    return random.choice(review[category])

mask_has_comment = df_reviews['review_comment_message'].notna()

df_reviews.loc[mask_has_comment, 'review_comment_message'] = [
    pick_review(lang, score)
    for lang, score in zip(
        df_reviews.loc[mask_has_comment, 'review_language'],
        df_reviews.loc[mask_has_comment, 'review_score']
    )
]

df_reviews.to_csv(r'C:\Users\user\Desktop\thesis\enriched_data\enriched_olist_order_reviews_dataset.csv', index=False)



                                                                                        #payments

df_payment = pd.read_csv(r'C:\Users\user\Desktop\thesis\raw_data\olist_order_payments_dataset.csv')

df_payment = df_payment.drop(columns=['payment_sequential'])

df_payment['payment_type'] = df_payment['payment_type'].replace('boleto', 'cash')

df_payment['payment_card_number'] = None
df_payment['payment_card_expiry'] = None
df_payment['payment_iban'] = None

card_mask = df_payment['payment_type'].isin(['credit_card', 'debit_card'])
n_card = card_mask.sum()

df_payment.loc[card_mask, 'payment_card_number'] = [faker_en.credit_card_number() for _ in range(n_card)]
df_payment.loc[card_mask, 'payment_card_expiry'] = [faker_en.credit_card_expire() for _ in range(n_card)]
df_payment.loc[card_mask, 'payment_iban'] = [faker_en.iban() for _ in range(n_card)]

df_payment.to_csv(r'C:\Users\user\Desktop\thesis\enriched_data\enriched_olist_order_payments_dataset.csv', index=False)


                                                                                            #items

df_items = pd.read_csv(r'C:\Users\user\Desktop\thesis\raw_data\olist_order_items_dataset.csv')

df_items = df_items.drop(columns=['seller_id'])
df_items = df_items.drop(columns=['freight_value'])

df_items.to_csv(r'C:\Users\user\Desktop\thesis\enriched_data\enriched_olist_order_items_dataset.csv', index=False)


                                                                                        #Products

df_products = pd.read_csv(r'C:\Users\user\Desktop\thesis\raw_data\olist_products_dataset.csv')

df_products = df_products.drop(columns=['product_name_lenght'])
df_products = df_products.drop(columns=['product_description_lenght'])
df_products = df_products.drop(columns=['product_photos_qty'])

df_translation = pd.read_csv(r'C:\Users\user\Desktop\thesis\raw_data\product_category_name_translation_old.csv')

category_map = dict(zip(df_translation['product_category_name'], df_translation['product_category_name_english']))

df_products['product_category_name'] = df_products['product_category_name'].map(category_map).fillna(df_products['product_category_name'])

df_products.to_csv(r'C:\Users\user\Desktop\thesis\enriched_data\enriched_olist_products_dataset.csv', index= False)