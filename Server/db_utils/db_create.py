from Server.models import ReleaseSet , Card, CardinSet , AltArt
from Server.config import db
from Server.utils.returnclasses import OperationResult
from .constants import S3_BUCKET_NAME , TYPE_ENDPOINT_DICT , CARD_FLAG_ENDPOINT
from sqlalchemy.dialects.postgresql import insert

import requests 


def create_release_set(release_set_obj):
    '''Release Set Object should have the following fields: set_name , 'tcg_date' : which is the release Date, 'num_of_cards','set_code' '''
    try:
        release_set = ReleaseSet(
            name = release_set_obj['set_name'],
            releaseDate = release_set_obj.get('tcg_date', None),
            card_count = release_set_obj.get('num_of_cards',None),
            set_code = release_set_obj.get('set_code',None),
            set_type = release_set_obj.get('set_type',None)
        )
        db.session.add(release_set)
        db.session.flush()
        return OperationResult.ok(data = {'release_set': release_set})
    except Exception as e:
        print(f'Error creating release set: {e}')
        return OperationResult.fail(error_type='placeholder', error_details=str(e), metadata={'set_name': release_set_obj['set_name']})

def create_card_skeleton(card_obj):
    ygpro_id = card_obj['id']

    card_type = 'Monster'
    if 'Spell' in card_obj['type']:
        card_type = 'Spell'
    elif 'Trap' in card_obj['type']:
        card_type = 'Trap'
    try:
        card_skeleton = Card(
            yg_pro_id = ygpro_id,
            name = card_obj['name'],
            description = card_obj['desc'],
            attack = card_obj.get('atk'), #card['atk'] if card['atk'] else None,
            defense = card_obj.get('def'), #card['def'] if card['def'] else None,
            level = card_obj.get('level'), #card['level'] if card['level'] else None,
            isEffect = None if card_type != 'Monster' else False,
            isTuner = None if card_type != 'Monster' else False,
            isFlip = None if card_type != 'Monster' else False,
            isSpirit = None if card_type != 'Monster' else False,
            isUnion = None if card_type != 'Monster' else False,
            isGemini = None if card_type != 'Monster' else False,
            isPendulum = None if card_type != 'Monster' else False,
            isRitual = None if card_type != 'Monster' else False,
            isToon = None if card_type != 'Monster' else False,
            isFusion = None if card_type != 'Monster' else False,
            isSynchro = None if card_type != 'Monster' else False,
            isXYZ = None if card_type != 'Monster' else False,
            isLink = None if card_type != 'Monster' else False,
            card_type = card_type,
            card_race = card_obj.get('race'), #card['race'] if card['race'] else None,
            card_attribute = card_obj.get('attribute'), #card['attribute'] if card['attribute'] else None,
            LegalDate = None,
            card_image = f'https://{S3_BUCKET_NAME}.s3.us-east-2.amazonaws.com/{ygpro_id}.jpg',
            frameType = card_obj['frameType']
        )
        db.session.add(card_skeleton)
        db.session.flush()
        return OperationResult.ok(data={'card_skeleton':card_skeleton})
    except Exception as e:
        print(f'Error creating card skeleton for card {card_obj["name"]}: {e}')
        return OperationResult.fail(error_type='placeholder', error_details=str(e), metadata={'card_name':card_obj['name']})

def create_card_in_set_skip_exists(card_id, release_set_id, card_set_obj):
    statement = insert(CardinSet).values(
        card_id = card_id,
        set_id = release_set_id,
        rarity=card_set_obj['set_rarity'],
        card_code = card_set_obj['set_code'] 
    ).on_conflict_do_nothing(
        index_elements=['card_id','set_id','rarity','card_code']
    )
    db.session.execute(statement)

def check_if_cardinSet_exists(card_id,release_set_id,rarity,card_code):
    return db.session.query(CardinSet.id).filter(
        CardinSet.card_id==card_id, CardinSet.set_id==release_set_id,CardinSet.rarity==rarity,CardinSet.card_code==card_code
    ).scalar() is not None

def create_card_in_set(card_id,release_set_id, card_set_obj):

    is_exists = check_if_cardinSet_exists(card_id, release_set_id, card_set_obj['set_rarity'], card_set_obj['set_code'])
    if not is_exists:
        try:
            new_card_in_set = CardinSet(
                card_code = card_set_obj['set_code'],
                rarity = card_set_obj['set_rarity'],
                card_id = card_id,
                set_id = release_set_id
            )
            db.session.add(new_card_in_set)
            db.session.flush()
            return OperationResult.ok(data={'card_in_set': new_card_in_set})
        except Exception as e:
            print(f'Error creating card in set: {e}')
            return OperationResult.fail(error_type='placeholder',error_details=str(e),metadata={'card_code':card_set_obj['set_code']})
    else:
        return OperationResult.ok(data={'Duplicate': True, 'data':{}})

def check_if_AltArt_exists(ygpro_id,card_id): #ygoproid is stored as a string in db, but from an API object it would be an int
    return db.session.query(AltArt.id).filter(AltArt.card_id==card_id,AltArt.ygopro_id==str(ygpro_id)).scalar() is not None


def create_alt_art(card_db_id, alt_ygopro_id=None, print_number='TBD'):
    '''Creates the AltArt object for the database. Does not upload the image to S3 '''
    is_exists = check_if_AltArt_exists(alt_ygopro_id,card_db_id)
    if not is_exists:
        try:
            new_alt_art = AltArt(
                card_id = card_db_id,
                ygopro_id = alt_ygopro_id,
                card_image = f'https://{S3_BUCKET_NAME}.s3.us-east-2.amazonaws.com/{alt_ygopro_id}_{print_number}.jpg'
            )
            db.session.add(new_alt_art)
            return OperationResult.ok()
        except Exception as e:
            print('?')
            print(f'Error creating ALTART: {e} for card_id {card_db_id}')
            return OperationResult.fail(error_type='placeholder',error_details=str(e),metadata={'image_id': alt_ygopro_id})
    else:
        return OperationResult.ok(data={'Duplicate': True, 'data':{}})

def get_card_release_date(API_card_obj, release_set_dict):
    '''
    release_set_dict is the dictionary of release_sets by name: object. name is normalized to lower case
    need to return. This is needed for the initial seed. Also needed for update for the scenario when multiple releaseSets need to be created, that both share a new Card to be created
    '''
    card_release_date = '9999-99-99'
    card_release_set_id = None
    return_obj = {
        'release_date':'',
        'release_set_id':None,
        'release_set_name':''
    }
    try:
        for card_in_set in API_card_obj['card_sets']:
            set_name = card_in_set['set_name']

            release_set= release_set_dict.get(set_name.lower())
            release_set_db_id = release_set.id
            if release_set:
                release_set_date = release_set.releaseDate
                if release_set_date < card_release_date: 
                    return_obj['release_date'] =card_release_date = release_set_date
                    return_obj['release_set_id'] = release_set_db_id
                    return_obj['release_set_name']=set_name
        return OperationResult.ok(data=return_obj)
    except Exception as e:
        return OperationResult.fail(
            error_type='placeholder', error_details=str(e)
        )


def toggle_init_card_flags(card_skeletons):
    #card_skeletons is a dictionary of card_skeletons that can be found by ygopro_id
    #Its is a dictionary of card_skeletons by name not id
    #This is needed for the initial seed
    for key in TYPE_ENDPOINT_DICT:
        current_toggles = TYPE_ENDPOINT_DICT[key]
        req_url = CARD_FLAG_ENDPOINT + key

        req_info = requests.get(req_url, timeout= 30.0)
        key_request_data = req_info.json()
        print(f'Current Key {current_toggles}')
        total_entries = len(key_request_data['data'])
        print(f'Total entries for key: {total_entries}')
        for card in key_request_data['data']:
            if card_skeletons.get(card['name']):
                card_skeleton = card_skeletons[card['name']]
                for toggle in current_toggles:
                    setattr(card_skeleton, toggle, True)
                # card_skeletons[card['id']] = card_skeleton
    return OperationResult.ok()


