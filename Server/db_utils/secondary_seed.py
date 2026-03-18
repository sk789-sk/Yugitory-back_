from Server.config import db , app
from .db_create import create_release_set , create_card_skeleton , get_card_release_date , create_alt_art , create_card_in_set , toggle_init_card_flags
from Server.db_utils.api_create import create_card_images , create_all_cards_in_sets
from .s3_image_upload import upload_image_to_S3
import requests
from Server.db_utils.db_update import complete_card_info , get_all_release_sets , get_all_DB_sets , get_all_DB_cards , get_missing_release_sets
from Server.repo.card_repo import CardRepository
from .constants import ALL_CARD_ENDPOINT, ALL_SET_ENDPOINT , SINGLE_SET_ENDPOINT
from urllib.parse import quote
from Server.models import AltArt , Card , ReleaseSet , CardinSet
# from sqlalchemy.sql.expression import text
from sqlalchemy import text
import csv


#Need to add the Missing ReleaseSets
#Remove the wrong/unnecessary information

# filepath='/mnt/c/Users/skm47/Downloads/YugiTory DB Update List (TCG) - Missing Release Sets (TCG).csv'

        # release_set = ReleaseSet(
        #     name = release_set_obj['set_name'],
        #     releaseDate = release_set_obj.get('tcg_date', None),
        #     card_count = release_set_obj.get('num_of_cards',None),
        #     set_code = release_set_obj.get('set_code',None)
        # )

def add_missing_release_sets():
    #Got through the csv and turn it into the format for 
    release_set_list = []

    with open(filepath, 'r', newline='',encoding='utf-8') as csvfile:
        csv_reader = csv.DictReader(csvfile)

        for row in csv_reader:
            print(f' {row["Set Name"]} | {row["Set Code"]} | {row["Release Date"]} | {row["Card Count"]} | {row["Set Type"]}')
            release_set_obj = {
                'set_name': row["Set Name"],
                'tcg_date':row["Release Date"],
                'num_of_cards':row["Card Count"],
                'set_code':row["Set Code"],
                'set_type' : row["Set Type"],
            }
            if row["Set Code"]=='LART':
                release_set_list.append(release_set_obj)
    print(len(release_set_list))

    for release_set_obj in release_set_list:
        result = create_release_set(release_set_obj)
        if not result.is_success():
            print(result['metadata'])
filepath='/mnt/c/Users/skm47/Downloads/YugiTory DB Update List (TCG) - Missing Release Sets (TCG).csv'

# create_release_set()

def add_Alt_Arts():
    #Read the row and then create an ALT ART
    alt_art_list = []
    err_list = []
    db_card_list = get_all_DB_cards()
    db_card_dict = {card.name.lower(): card for card in db_card_list}
    filepath = '/mnt/c/Users/skm47/Downloads/YugiTory DB Update List (TCG) - Alt Art List(TCG).csv'
    



    with open(filepath, 'r', newline='',encoding='utf-8') as csvfile:
        csv_reader = csv.DictReader(csvfile)
        for row in csv_reader:
            card_name = row['Card Name'].lower()
            card_id = db_card_dict.get(card_name,None)
            if card_id:
                db_id = card_id.id
                print(type(db_id))
                print(card_name)
                new_alt_Art = AltArt(
                    ygopro_id = row.get('Image_ygo_pro',None),
                    card_id = db_id,
                    card_image = row['s3_location'],
                    print_number = int(row['Print number']),
                )
                db.session.add(new_alt_Art)
            else:
                err_list.append(row)
                print(row)


def create_alt_release_sets():
    db_card_list = get_all_DB_cards()
    db_card_dict = {card.name.lower(): card for card in db_card_list}
    pass

def write_errors_to_csv(filename,err_list):
    fieldnames=['Error Type', 'Set Name','Card Name','Card Code','Row']
    with open(filename,mode='w',newline='',encoding='utf-8') as f:
        writer = csv.DictWriter(f,fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(err_list)

def update_card_in_set_with_alts():
    #For Each Column we need to see what the releaseSet is 
    #{"cardname":{print_num:loc,...},...}
    #Then go through each row and and figure out which cardinSet it refers to or if it needs to be created
    alt_art_list = db.session.query(AltArt,Card.name).join(Card,AltArt.card_id==Card.id).all()
    # print(len(alt_art_list))
    print(alt_art_list[0])

    card_printing_dict = {}

    for alt_art in alt_art_list:
        card_name = alt_art[1].lower()
        alt_art_obj = alt_art[0]
        print_num = alt_art_obj.print_number
        alt_id=alt_art_obj.id
        print(card_name,print_num,alt_id)


        if card_name not in card_printing_dict.keys():
            card_printing_dict[card_name] = {print_num:alt_id}
        else:
            card_printing_dict[card_name][print_num]=alt_id

    print(card_printing_dict['dark magician'][10])
    ##Now we need to read the csv file and start creating/updating.     

    filepath = '/mnt/c/Users/skm47/Downloads/YugiTory DB Update List (TCG) - Alt Art Printings (TCG).csv'
    card_dict = {}
    release_set_dict = {}
    err_list = []

    with open(filepath, 'r', newline='',encoding='utf-8') as csvfile:
        csv_reader = csv.DictReader(csvfile)
        for idx,row in enumerate(csv_reader,start=1):
            card_name = row['Card Name'].lower()
            card_code = row['Konami Card Code']
            card_rarity = row['Rarity']
            print_num = int(row['Print Number'])
            release_set_name = row['Release Set']


            if card_name.lower() not in card_dict.keys():
                #get it from the DB
                card_item = Card.query.filter(Card.name.ilike(card_name)).first()
                if card_item:    
                    card_id = card_item.id
                    card_dict[card_name]=card_id
                else:
                    err_list.append({'Error Type':'Card not found','Card Name':card_name,'row':idx})
                    continue
            else:
                card_id = card_dict[card_name]

            if release_set_name.lower() not in release_set_dict.keys():
                release_set_item = ReleaseSet.query.filter(ReleaseSet.name.ilike(release_set_name)).first()
                if release_set_item:
                    release_set_id = release_set_item.id
                    release_set_dict[release_set_name]=release_set_id
                else:
                    err_list.append({'Error Type':'Release Set not Found','Set Name':release_set_name,'Row':idx})
                    continue
            else:
                release_set_id = release_set_dict[release_set_name]

            #We have the releaseSet id and the Card id. 

            if row['Dupe Card Code?']=='Y':
                #We need to create another cardinSet for this item
                new_cis = CardinSet(
                    card_id=card_id,
                    set_id=release_set_id,
                    alt_art_id= card_printing_dict[card_name][print_num],
                    rarity=card_rarity,
                    additional_display_text=row['Duplicate Card Code'],
                    card_code = card_code
                )
                db.session.add(new_cis)

            else: #update something that exists
                cardinSet_entry = CardinSet.query.filter(CardinSet.card_id==card_id,CardinSet.card_code==card_code,CardinSet.rarity==card_rarity,CardinSet.set_id==release_set_id).first()
                if cardinSet_entry:
                    if row['Duplicate Card Code'] !='':
                        cardinSet_entry.additional_display_text=row['Duplicate Card Code']
                    print(card_name)
                    print(card_printing_dict[card_name])
                    # print(card_printing_dict[card_name][2])
                    # print(type(print_num))
                    alt_art_id = card_printing_dict[card_name][print_num]
                    
                    cardinSet_entry.alt_art_id=alt_art_id
                    db.session.add(cardinSet_entry)
                else:
                    if 'LART' in row['Konami Card Code']:
                        #Create it for now
                        new_cis = CardinSet(
                            card_id=card_id,
                            set_id=release_set_id,
                            alt_art_id= card_printing_dict[card_name][print_num],
                            rarity=card_rarity,
                            additional_display_text=row['Duplicate Card Code'],
                            card_code = card_code
                        )
                        db.session.add(new_cis)       
                    else:
                        err_list.append({'Error Type':'CardinSet not Found','Card Code':row['Konami Card Code'],'Row':idx})
                        continue
        
    write_errors_to_csv('errlist.csv',err_list)
            


if __name__ == '__main__':
    with app.app_context():
        # add_missing_release_sets()
        # add_Alt_Arts()
        update_card_in_set_with_alts()
        db.session.commit()