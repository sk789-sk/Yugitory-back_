from Server.models import Card
from Server.db_utils.constants import S3_BUCKET_NAME , SINGLE_CARD_ENDPOINT_ID
from Server.config import db , app
from Server.db_utils.s3_image_upload import upload_image_to_S3
from Server.utils.returnclasses import OperationResult
import requests
## Testing the DB functinos


def update_image_locations():
    #we get all of the cards
    #We set the card_location_to the correct items
    db_cards = Card.query.all()
    print(len(db_cards))
    update_list = []

    #https://yugitorycardimages.s3.us-east-2.amazonaws.com/93221206.jpg 
    for single_card in db_cards:
        ygo_pro_id = single_card.yg_pro_id
        single_card.card_image = f'https://{S3_BUCKET_NAME}.s3.us-east-2.amazonaws.com/{ygo_pro_id}.jpg' 
        update_list.append(single_card)
    return update_list 

# First update the databse

def upload_missing_db_images():
    #uploads the missing images to s3
    db_cards = Card.query.all()
    update_list = []
    fail_list = []
    for single_card in db_cards:
        card_name = single_card.name
        card_ygpro_id = single_card.yg_pro_id
        print(card_name)
        card_link = SINGLE_CARD_ENDPOINT_ID + card_ygpro_id
        request = requests.get(card_link)
        request_data = request.json()
        card_data = request_data['data'][0]
        for card_image_obj in card_data['card_images']:
            url_small = card_image_obj["image_url_small"]
            card_id = card_image_obj["id"]
            result = upload_image_to_S3(url_small,card_id)
            if not result.is_success():
                fail_list.append(result.metadata['image_id'])
    return update_list

if __name__ == '__main__':
    with app.app_context():
        print('updating locations')
        updated_cards = update_image_locations()
        print('uploading images')
        upload_missing_db_images()
        db.session.add_all(updated_cards)
        db.session.commit()
        print('update successful')