from .repository_interface import ReadOnlyRepositoryInterface
from Server.models import Card , AltArt , CardinSet
from flask_sqlalchemy import SQLAlchemy


class CardRepository(ReadOnlyRepositoryInterface):
    
    search_filters = {
        'name_partial' : lambda value: Card.name.ilike(f'%{value}%'),
        'name_exact' : lambda value: Card.name==value,
        'card_type' : lambda value: Card.card_type.ilike(f'%{value}%'), #Monster spell trap
        'card_attribute' : lambda value: Card.card_attribute.ilike(f'%{value}%'), #this is dark, light etc
        'card_race' : lambda value: Card.card_race.ilike(f'%{value}%'), #winged beast or continous and stuff for s/t
        'ygo_pro_id' : lambda value: Card.yg_pro_id==value,
        'atk_is_less' : lambda value : Card.attack < value,
        'atk_is_greater' : lambda value: Card.attack > value,
        'atk_is_equal' : lambda value : Card.attack == value,
        'release_date_less' : lambda value : Card.LegalDate <= value,
    }

    # Search as start with name. So rn when i search for BW its not assault blackwing first. etc

    def get_cards_AltArts(self, card_id):
        return AltArt.query.filter(AltArt.card_id == card_id).all()
    
    def get_cards_printings(self, card_id):
        return CardinSet.query.filter(CardinSet.card_id==card_id).all()

    def __init__(self):
        super().__init__(Card)

    
