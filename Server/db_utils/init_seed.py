from Server.config import db , app
from .db_create import create_release_set , create_card_skeleton , get_card_release_date , create_alt_art , create_card_in_set , toggle_init_card_flags
from Server.db_utils.api_create import create_card_images , create_all_cards_in_sets
from .s3_image_upload import upload_image_to_S3
import requests
from Server.db_utils.db_update import complete_card_info , get_all_release_sets , get_all_DB_sets , get_all_DB_cards , get_missing_release_sets
from Server.repo.card_repo import CardRepository
from .constants import ALL_CARD_ENDPOINT, ALL_SET_ENDPOINT , SINGLE_SET_ENDPOINT
from urllib.parse import quote
# from sqlalchemy.sql.expression import text
from sqlalchemy import text
import csv

ERROR_LOG_PATHS = {
    "set": "Server/error_handling/set_errors.json",
    "card_skeleton":"Server/error_handling/card_skeleton_errors.json",
    "base_image":"Server/error_handling/base_image_errors.json",
    "alt_art_image":"Server/error_handling/alt_art_image_errors.json",
    "card_in_set":"Server/error_handling/card_in_set_errors.json",
}

#normalizing names to lowercase for storage

def create_all_release_sets():
    response = requests.get(ALL_SET_ENDPOINT)
    sets_info = response.json()
    sets_dict = {} #name , id
    for singleSet in sets_info:
        set_creation_result = create_release_set(singleSet)
        if set_creation_result.is_success():
            #add to the dict
            release_set_obj = set_creation_result.data['release_set']
            sets_dict[release_set_obj.name.lower()] = release_set_obj
        else:
            print('error')
    return sets_dict

 
def seed_db():
    #Create the release Sets
    sets_dict = create_all_release_sets()

    #ReleaseSets have been created, now cards have to be created
    response = requests.get(ALL_CARD_ENDPOINT)
    cards_info = response.json() 
    cards_dict = {}
    j=1
    total_cards = len(cards_info['data'])
    for api_card in cards_info['data']:
        if "card_sets" in api_card:
            print(f'Creating Card {j} out of {total_cards}')
            j+=1
            card_skeleton_result = create_card_skeleton(api_card)
            if card_skeleton_result.is_success():
                card_skeleton = card_skeleton_result.data['card_skeleton']
                cards_dict[card_skeleton.name.lower()] = card_skeleton

                #Determine Cards_boolean toggles, release_date
                card_release_date_result = get_card_release_date(api_card, sets_dict)
                if card_release_date_result.is_success():
                    card_legal_date = card_release_date_result.data["release_date"]
                    card_release_set_name = card_release_date_result.data["release_set_name"]
                    card_skeleton.LegalDate = card_legal_date
                    card_skeleton.release_set_name = card_release_set_name
                complete_card_info(card_skeleton, api_card)
                #Upload the Images and create the alt arts
                card_db_id = card_skeleton.id
                card_yg_id = card_skeleton.yg_pro_id
                image_creation_result = create_card_images(card_db_id, api_card,card_yg_id)
                if image_creation_result.is_success():
                    img_data = image_creation_result.data
                    card_skeleton.hasAltArt = card_skeleton.hasAltArt or img_data["altArt"]
                #create the cardsinSets
                create_all_cards_in_sets(card_db_id,sets_dict,api_card)
            else:
                print('na something went wrong')
        else:
            print('anime/manga card, skipping no tcg printing')

def add_missing_card_in_Set():
    #uses the API releaseSets to look for cards that have been released and recorded in their respective releaseSets, but have not been added to the card information in the API. Ex: Stardust Dragon TN23 is missing from the cards array. 
    #Logic should be similar to how the db_update function works
    #Idea here is to go through everyReleaseSet that we have in the database and check those sets on ygpro for items. Ideally we get a second source of info to compare against but work with what he have for now.
    db_set_list = get_all_DB_sets()
    db_card_list = get_all_DB_cards()
    db_card_dict = {card.name.lower(): card for card in db_card_list}
    release_set_dict = {release_set.name.lower() : release_set for release_set in db_set_list}

    for db_release_set in db_set_list:
        #Get the info for the list
        set_name = db_release_set.name
        print(f'Iterate Over:  {set_name}')
        encoded_set_name = quote(set_name)
        release_set_card_info = requests.get(SINGLE_SET_ENDPOINT + encoded_set_name).json()
        if release_set_card_info['data']:
            for api_card_item in release_set_card_info['data']:
                #Since create_card_in_Set checks if the item already exists we can just card_in_set and skip all this stuff
                card_name = api_card_item["name"].lower()
                card_item = db_card_dict.get(card_name)
                if not card_item:
                    print('bruh where is this card')
                    continue

                card_db_id = card_item.id
                card_yg_id = card_item.yg_pro_id
                print(f'Cards {card_name}')

                create_all_cards_in_sets(card_db_id,release_set_dict,api_card_item)
                image_creation_result = create_card_images(card_db_id, api_card_item,card_yg_id)
                if image_creation_result.is_success():
                    img_data = image_creation_result.data
                    card_item.hasAltArt = card_item.hasAltArt or img_data["altArt"]
                    db.session.add(card_item)

    return


def add_missing_releaseSets():
    #Advent Calendar and ETC, using the list we have before. 
    pass



def manual_add_cards_missing():
    #using the list we have manually add cardsinSet and Alt Arts that are missing
    #This also results in us having to toggle cards that have alt art false to true
    pass

def add_missing_entries():
    pass

def get_cards_with_alt_releases(id_list):
    "\COPY (SELECT card_in_set.card_code,card_in_set.rarity,card_in_set.set_id,card.name, release_set.name FROM card_in_set JOIN card ON card_in_set.card_id=card.id JOIN release_set on card_in_set.set_id=set.id where card_id=13911) to 'card_in_set_with_altart.csv';"
    
    query = text(
            """ SELECT card_in_set.card_code,
                card_in_set.rarity, 
                card_in_set.set_id,
                release_set.name as release_set_name,
                card.name as card_name
                FROM card_in_set
                JOIN card on card_in_set.card_id = card.id
                JOIN release_set on card_in_set.set_id = release_set.id
                WHERE card_in_set.card_id = :card_id
            """
        )
    

    with open("card_in_set_with_altart.csv", "w", newline="", encoding="utf-8") as csvfile:
        writer = None

        for card_id in id_list:
            result = db.session.execute(query, {"card_id":card_id})
            rows = result.fetchall()

            if not rows:
                continue
            if writer is None:
                writer = csv.writer(csvfile)
                writer.writerow(result.keys())  # write headers

            writer.writerows(rows)

def get_card_ids():
    file_name = 'Server/db_utils/YugiTory Manual Card Entry - Alt_Art_List.csv'
    read_list = set()
    id_list = []
    print('zzz')
    with open(file_name, newline='',encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            name = row.get('Card Name')
            if not name or name in read_list:
                continue
            result = db.session.execute(text("SELECT id FROM card WHERE name = :name"), {"name": name.strip()}).fetchone()
            if result:
                id_list.append(result[0])
                read_list.add(name)
    return id_list

if __name__ == '__main__':
    with app.app_context():
        # print('???')
        # seed_db()
        # print('init seed complete')
        # db.session.commit()
        # add_missing_card_in_Set()
        # print('manual addition')
        # db.session.commit()
        # print("seeding successful")
        id_list = get_card_ids()
        get_cards_with_alt_releases(id_list)