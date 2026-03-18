from .repository_interface import ReadWriteRepositoryInterface
from Server.models import Inventory , Card , CardinSet
from Server.config import db
from sqlalchemy.orm import joinedload

class InventoryRepository(ReadWriteRepositoryInterface):

    search_filters = {
#contains is case sensitive? I thought it wasn't, in that case go back to using ilike
        # 'isFirstEd' : lambda value: Inventory.isFirstEd==value,

        'name_partial' : lambda value: Card.name.contains(value),
        'card_code_partial' : lambda value: CardinSet.card_code.contains(value),
        'name_exact' : lambda value: Card.name==value,
        'rarity' : lambda value: CardinSet.rarity.ilike(f'%{value}%'),
        'card_type' : lambda value: Card.card_type.ilike(f'%{value}%'),
        'cis_id' : lambda value: Inventory.cardinSet_id==value
    }

    ALLOWED_ATTRIBUTES = {'quantity','isFirstEd'}

    mappings = {
        'resource_id': 'cardinSets'
    } #This is for the routes to repo since routes will return resource_id,location. Hold up wait a minute. 


    def __init__(self):
        super().__init__(Inventory)

    def create(self, user_id, cardinSet_id, isFirstEd , quantity):
        new_Inventory_item = Inventory(
            quantity = quantity,
            user_id = user_id,
            isFirstEd = isFirstEd,
            cardinSet_id = cardinSet_id
        )

        db.session.add(new_Inventory_item)
        return new_Inventory_item
    
    def create_and_commit(self, user_id, cardinSet_id, isFirstEd, quantity):
        new_item = self.create(user_id,cardinSet_id,isFirstEd,quantity)
        db.session.commit()
        return new_item

    def get_inventory_detailed(self, filters,user_id):
        base_query = db.session.query(Inventory).filter(Inventory.user_id==user_id).outerjoin(CardinSet,Inventory.cardinSet_id==CardinSet.id).outerjoin(Card,CardinSet.card_id==Card.id).options(joinedload(Inventory.cardinSet).joinedload(CardinSet.card))

        filtered_query = self.filter(base_query=base_query, *filters)

        print(filtered_query)

        ordered_query = filtered_query.order_by(Card.name)

        print(ordered_query)

        return ordered_query