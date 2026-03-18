import requests
from Server.db_utils.constants import ALL_SET_ENDPOINT
from Server.models import Card, ReleaseSet , AltArt
from Server.config import db, app
from Server.db_utils.db_create import create_release_set , create_card_skeleton ,get_card_release_date
from Server.db_utils.constants import SINGLE_SET_ENDPOINT , SINGLE_TOGGLES_DICT
from Server.db_utils.api_create import create_card_images , create_all_cards_in_sets
from urllib.parse import quote

def get_all_release_sets():
    response = requests.get(ALL_SET_ENDPOINT)
    sets_info = response.json()
    return sets_info

def get_all_DB_sets():
    db_release_sets = ReleaseSet.query.all()
    return db_release_sets

def get_all_DB_cards():
    db_cards = Card.query.all()
    return db_cards

def get_missing_release_sets(db_release_sets_list=None, api_release_sets_list=None):
    ''' Returns a list of releaseSets that are missing from the database that are present in the ygpro API'''
    if not db_release_sets_list:
        db_release_sets_list = get_all_DB_sets()
    if not api_release_sets_list:
        api_release_sets_list = get_all_release_sets()

    key = 'name'
    api_set_map = {item['set_name'].lower(): item for item in api_release_sets_list if 'set_name' in item}
    db_set_names = {getattr(release_set, key).lower() for release_set in db_release_sets_list}

    missing_names = set(api_set_map.keys()) - db_set_names

    return [api_set_map[name] for name in missing_names]

def complete_card_info(card_skeleton, api_card_item):
    #This is to take a single card and flip its toggles 

    if api_card_item.get('typeline'):
        for toggle in api_card_item.get('typeline'):
            if SINGLE_TOGGLES_DICT.get(toggle):
                setattr(card_skeleton, SINGLE_TOGGLES_DICT[toggle], True)

def delete_base_image_alt_arts():
    #DELETE FROM alt_arts USING card where card.id = alt_art.card_id AND card.yg_pro_id=alt_art.ygpro_id
    redundant_alt_arts = db.session.query(AltArt).join(Card, AltArt.card_id==Card.id).filter(AltArt.ygopro_id == Card.yg_pro_id).all()

    for item in redundant_alt_arts:
        db.session.delete(item)

    db.session.commit()


def update_database():
    #First need to determine what releaseSets are missing, what 
    #Retreive card information from the database and turns it into a dict for easy access
    db_card_list = get_all_DB_cards()
    db_card_dict = {card.name.lower(): card for card in db_card_list}
    db_release_set_list = get_all_DB_sets()
    release_set_dict = {release_set.name.lower() : release_set for release_set in db_release_set_list}

    #Get the release sets that we need
    release_set_list = get_missing_release_sets()

    print('made the missing list')
    
    #For each release set, we create the release set in the database, create the cards in that release set (card if first instance, release set if not), and then create the card in set alt arts
    db_cards_to_update = []


    for release_set in release_set_list: #Creating all releaseSets first to prevent issue in testing of a card that is being created in multiple releaseSets and one does not exist. 

        create_result = create_release_set(release_set)

        if create_result.is_success():
            release_set_obj = create_result.data['release_set']
            release_set_id = release_set_obj.id
            release_set_name = release_set_obj.name
            release_set_dict[release_set_name.lower()] = release_set_obj

        else:
            print('dandandan')

    print('ReleaseSets Created')

    # for key in release_set_dict:
    #     print(key)

    for release_set in release_set_list:
        # test_list = ['Rage of the Abyss' , 'Gold Series', 'Structure Deck: Yugi Muto', 'Gold Series', 'OTS Tournament Pack 1','2-Player Starter Deck: Yuya & Declan',   '2-Player Starter Set'] #Rage of the Abyss , Gold Series 'Structure Deck: Yugi Muto', 'Gold Series', 'OTS Tournament Pack 1','2-Player Starter Deck: Yuya & Declan',
        # test_list = ['2019 Gold Sarcophagus Tin Mega Pack',"Battles of Legend: Hero's Revenge","Cybernetic Horizon","Maximum Gold"]
        test_list = ['2019 Gold Sarcophagus Tin Mega Pack']

        if release_set.get("set_name") not in test_list:
            continue

        #Get the necessary info
        release_set_obj = release_set_dict[release_set["set_name"].lower()]
        release_set_name = release_set_obj.name

        print(f'Creating cards in releaseSet {release_set["set_name"]}')
        
        encoded_set_name = quote(release_set['set_name'])
        release_set_card_info = requests.get(SINGLE_SET_ENDPOINT + encoded_set_name).json()
        if release_set_card_info['data']:
            for api_card in release_set_card_info['data']:
                card_name = api_card['name'].lower()
                if card_name == 'borrelsword dragon':
                    print(card_name)
                if card_name not in db_card_dict:
                    #New Card Create the Card skeleton
                    card_skeleton_status = create_card_skeleton(api_card)
                    if card_skeleton_status.is_success():
                        card_item = card_skeleton_status.data
                        card_skeleton = card_item['card_skeleton']
                        
                        #Determine card releaseDate and set 
                        release_date_result=get_card_release_date(api_card,release_set_dict)
                        if release_date_result.is_success():
                            legal_date = release_date_result.data["release_date"]
                            set_name = release_date_result.data["release_set_name"]
                            card_skeleton.LegalDate = legal_date
                            card_skeleton.release_set_name = set_name
                        else:
                            print('aw man')
                        complete_card_info(card_skeleton, api_card)
                        db_card_dict[card_skeleton.name.lower()] = card_skeleton

                #Get the card_item and create its images and sets
                card_item = db_card_dict.get(card_name)
                db_card_id = card_item.id
                db_ygo_code = card_item.yg_pro_id
                #Regardless at this point we need to process the images for newly created cards and cards that already were created
                
                if card_name == 'borrelsword dragon':
                    print(api_card)

                image_creation_result = create_card_images(db_card_id, api_card,db_ygo_code)
                if image_creation_result.is_success():
                    img_data = image_creation_result.data
                    card_item.hasAltArt = card_item.hasAltArt or img_data["altArt"]
                    db_cards_to_update.append(card_item)
                    if card_name == 'borrelsword dragon':
                        print(card_item)
                        print(card_item.hasAltArt)
                create_all_cards_in_sets(db_card_id, release_set_dict, api_card)            
        else:
            print(f'release_set with name {release_set["set_name"]} error')
    db.session.add_all(db_cards_to_update)



if __name__ == '__main__':
    with app.app_context():
        print('hihi')
        update_database()
        db.session.commit()
        print('byebye')