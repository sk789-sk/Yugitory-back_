from Server.db_utils.db_create import create_alt_art , create_release_set , create_card_in_set
from Server.db_utils.s3_image_upload import upload_image_to_S3
from Server.utils.returnclasses import OperationResult
import requests

##Functions that create the database objects from the API data and images etc


def create_card_images(card_id, api_card_obj, card_yg_code, upload=False):
    """ Function creates the card images on S3 for the card object from the ygoproapi. Will create Alt_art entries if needed. Returns an OperationResult that will contain information on whether or not altArts are made as well.  

    Returns information on items that were created, whether or not Alt art entries were created. 
    """
    creation_info = {
        'altArt' : False , 
        'art_count': 0,
        'failed_ids' : [],
        'all_uploaded' : True
    }
    for card_image in api_card_obj['card_images']:
        # print(f'image_id: {card_image["id"]}, base_id: {api_card_obj["id"]}')
        # if card_image['id'] == api_card_obj['id']: #both from the API both are ints
        #     #When iterating over the card id used in the set is not the base id. 
        #     # cards in the sets the id is sometimes not the base id
        #     #Example is Obelist the tormentor has id 10000000, but if I look in 2016 Megatins card set the id used is 10000002 which is not the base id and then when we look for id 1000000 we will wrongly thing it is a base id. 
        #     #upload the imagetos3
        #     pass
        if str(card_yg_code) == str(card_image['id']):
            if upload:
                upload_status = upload_image_to_S3(card_image['image_url_small'], api_card_obj['id'])
                if not upload_status.is_success():
                    creation_info['failed_ids'].append(card_image['id'])
                    creation_info['all_uploaded'] = False   
        else:
            # print('making alt_art?')
            alt_art_status = create_alt_art(card_id, card_image['id'])
            if alt_art_status.is_success():
                # print('alt_art_made')
                creation_info['altArt'] = True
                creation_info['art_count'] +=1 
                if upload:
                    s3_upload_status = upload_image_to_S3(card_image['image_url_small'], card_image['id'])
                    if not s3_upload_status.is_success():
                        creation_info['failed_ids'].append(card_image['id'])
                        creation_info['all_uploaded'] = False 
            else:
                return OperationResult.fail(error_type='',error_details=f'Failed to create AltArt entry for {card_image["id"]}',metadata={'card_id':card_id,"alt_art_id":card_image["id"]})
    return OperationResult.ok(data=creation_info)

def create_all_cards_in_sets(card_id, release_set_dict,api_card_obj):
    creation_info = {
        'all_created' : True,
        'failed_ids' : []
    }


    for card_printing in api_card_obj['card_sets']:
        set_info = release_set_dict.get(card_printing['set_name']) #There is the situation that came up, where we have a card. We have not created the releaseSet yet and in the card_sets there is a releaseSet that does not exist yet. 2 ideas one create all the new releaseSets first so this situation cannot happen. Two we can check if the releaseSet exists. If not we save this and recreate it later. The situaton came up with stampede and the geargia rampage structure deck were both deleted. Geargarmor is printed in both so the setes list contains both. So when we are creating the stampede entries first and come across geargia rampage structure deck we run into an issue since one of the releaseSets do not exist yet. First solution is just simpler and better imo. 
        release_set_id = release_set_dict.get(card_printing['set_name'].lower()).id
        card_in_set_status = create_card_in_set(card_id,release_set_id,card_printing)
        if not card_in_set_status.is_success():
            creation_info['all_created'] = False
            creation_info['failed_ids'].append((card_id, release_set_id))
    return OperationResult.ok()


if __name__ == '__main__':
    # test_card=requests.get('https://db.ygoprodeck.com/api/v7/cardinfo.php?name=geargiarmor').json()
    # info = test_card["data"]
    redu_obj = {
"id": 923596,
"name": "Geargiarmor",
"typeline": [
"Machine",
"Effect"
],
"type": "Effect Monster",
"humanReadableCardType": "Effect Monster",
"frameType": "effect",
"desc": "Once per turn: You can change this card to face-down Defense Position. When this card is flipped face-up: You can add 1 \"Geargia\" monster from your Deck to your hand, except \"Geargiarmor\".",
"race": "Machine",
"atk": 1100,
"def": 1900,
"level": 4,
"attribute": "EARTH",
"archetype": "Geargia",
"ygoprodeck_url": "https://ygoprodeck.com/card/geargiarmor-82",
"card_sets": [
{
"set_name": "Geargia Rampage Structure Deck",
"set_code": "SDGR-EN008",
"set_rarity": "Common",
"set_rarity_code": "(C)",
"set_price": "1.23"
},
{
"set_name": "Quarter Century Stampede",
"set_code": "RA04-EN187",
"set_rarity": "Platinum Secret Rare",
"set_rarity_code": "(PS)",
"set_price": "0"
},
{
"set_name": "Quarter Century Stampede",
"set_code": "RA04-EN187",
"set_rarity": "Quarter Century Secret Rare",
"set_rarity_code": "",
"set_price": "0"
},
{
"set_name": "Return of the Duelist",
"set_code": "REDU-EN030",
"set_rarity": "Super Rare",
"set_rarity_code": "(SR)",
"set_price": "0"
}
],
"card_images": [
{
"id": 923596,
"image_url": "https://images.ygoprodeck.com/images/cards/923596.jpg",
"image_url_small": "https://images.ygoprodeck.com/images/cards_small/923596.jpg",
"image_url_cropped": "https://images.ygoprodeck.com/images/cards_cropped/923596.jpg"
}
],
"card_prices": [
{
"cardmarket_price": "0.02",
"tcgplayer_price": "0.43",
"ebay_price": "0.99",
"amazon_price": "0.99",
"coolstuffinc_price": "0.39"
}
]
}
    Stampede_obj = {
"id": 923596,
"name": "Geargiarmor",
"typeline": [
"Machine",
"Effect"
],
"type": "Effect Monster",
"humanReadableCardType": "Effect Monster",
"frameType": "effect",
"desc": "Once per turn: You can change this card to face-down Defense Position. When this card is flipped face-up: You can add 1 \"Geargia\" monster from your Deck to your hand, except \"Geargiarmor\".",
"race": "Machine",
"atk": 1100,
"def": 1900,
"level": 4,
"attribute": "EARTH",
"archetype": "Geargia",
"ygoprodeck_url": "https://ygoprodeck.com/card/geargiarmor-82",
"card_sets": [
{
"set_name": "Geargia Rampage Structure Deck",
"set_code": "SDGR-EN008",
"set_rarity": "Common",
"set_rarity_code": "(C)",
"set_price": "1.23"
},
{
"set_name": "Quarter Century Stampede",
"set_code": "RA04-EN187",
"set_rarity": "Platinum Secret Rare",
"set_rarity_code": "(PS)",
"set_price": "0"
},
{
"set_name": "Quarter Century Stampede",
"set_code": "RA04-EN187",
"set_rarity": "Quarter Century Secret Rare",
"set_rarity_code": "",
"set_price": "0"
},
{
"set_name": "Return of the Duelist",
"set_code": "REDU-EN030",
"set_rarity": "Super Rare",
"set_rarity_code": "(SR)",
"set_price": "0"
}
],
"card_images": [
{
"id": 923596,
"image_url": "https://images.ygoprodeck.com/images/cards/923596.jpg",
"image_url_small": "https://images.ygoprodeck.com/images/cards_small/923596.jpg",
"image_url_cropped": "https://images.ygoprodeck.com/images/cards_cropped/923596.jpg"
},
{
"id": 923596,
"image_url": "https://images.ygoprodeck.com/images/cards/923596.jpg",
"image_url_small": "https://images.ygoprodeck.com/images/cards_small/923596.jpg",
"image_url_cropped": "https://images.ygoprodeck.com/images/cards_cropped/923596.jpg"
}
],
"card_prices": [
{
"cardmarket_price": "0.02",
"tcgplayer_price": "0.44",
"ebay_price": "0.99",
"amazon_price": "0.99",
"coolstuffinc_price": "0.39"
}
]
}
    Structure_deck_obj = {
"id": 923596,
"name": "Geargiarmor",
"typeline": [
"Machine",
"Effect"
],
"type": "Effect Monster",
"humanReadableCardType": "Effect Monster",
"frameType": "effect",
"desc": "Once per turn: You can change this card to face-down Defense Position. When this card is flipped face-up: You can add 1 \"Geargia\" monster from your Deck to your hand, except \"Geargiarmor\".",
"race": "Machine",
"atk": 1100,
"def": 1900,
"level": 4,
"attribute": "EARTH",
"archetype": "Geargia",
"ygoprodeck_url": "https://ygoprodeck.com/card/geargiarmor-82",
"card_sets": [
{
"set_name": "Geargia Rampage Structure Deck",
"set_code": "SDGR-EN008",
"set_rarity": "Common",
"set_rarity_code": "(C)",
"set_price": "1.23"
},
{
"set_name": "Quarter Century Stampede",
"set_code": "RA04-EN187",
"set_rarity": "Platinum Secret Rare",
"set_rarity_code": "(PS)",
"set_price": "0"
},
{
"set_name": "Quarter Century Stampede",
"set_code": "RA04-EN187",
"set_rarity": "Quarter Century Secret Rare",
"set_rarity_code": "",
"set_price": "0"
},
{
"set_name": "Return of the Duelist",
"set_code": "REDU-EN030",
"set_rarity": "Super Rare",
"set_rarity_code": "(SR)",
"set_price": "0"
}
],
"card_images": [
{
"id": 923596,
"image_url": "https://images.ygoprodeck.com/images/cards/923596.jpg",
"image_url_small": "https://images.ygoprodeck.com/images/cards_small/923596.jpg",
"image_url_cropped": "https://images.ygoprodeck.com/images/cards_cropped/923596.jpg"
}
],
"card_prices": [
{
"cardmarket_price": "0.02",
"tcgplayer_price": "0.43",
"ebay_price": "0.99",
"amazon_price": "0.99",
"coolstuffinc_price": "0.39"
}
]
}
    create_card_images(9,Stampede_obj)
    create_card_images(9,Structure_deck_obj)
    create_card_images(9,redu_obj)