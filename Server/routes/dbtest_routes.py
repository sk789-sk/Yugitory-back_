from flask import Blueprint, request, jsonify , make_response
from sqlalchemy.exc import SQLAlchemyError

from Server.utils.tokenutils import token_required , authorize , is_authorized_to_create , is_authorized_to_modify
from Server.utils.server_responseutils import item_not_found_response , server_error_response , bad_request_response , unauthorized_response
from Server.utils.constants import ALLOWED_ATTRIBUTES
from Server.repo.card_in_deck_repo import CardinDeckRepository
from Server.repo.user_repo import UserRepository
from Server.repo.card_repo import CardRepository
from Server.repo.cardinSet_repo import CardinSetRepository
from Server.repo.deck_repo import DeckRepository
from Server.repo.inventory_repo import InventoryRepository
from Server.repo.Releasesets_repo import ReleaseSetsRepository

from Server.models import Card , CardinDeck , Deck
from Server.config import db

test_bp = Blueprint('test' , __name__)

@test_bp.route('/getUser/<int:id>')
def getUser(id):
    repo = UserRepository()
    data = repo.get_item_by_id(id)
    response = make_response(data.to_dict())
    return response

@test_bp.route('/getCard/<int:id>')
def getCard(id):
    repo = CardRepository()
    data = repo.get_item_by_id(id)
    response = make_response(data.to_dict())
    return response

@test_bp.route('/getCardinSet/<int:id>')
def getCardinSet(id):
    repo = CardinSetRepository()
    data = repo.get_item_by_id(id)
    response = make_response(data.to_dict())
    return response

@test_bp.route('/getDeck/<int:id>')
def getDeck(id):
    repo = DeckRepository()
    data = repo.get_item_by_id(id)
    response = make_response(data.to_dict())
    return response

@test_bp.route('/getInventory/<int:id>')
def getInventory(id):
    repo = InventoryRepository()
    data = repo.get_item_by_id(id)
    response = make_response(data.to_dict())
    return response

@test_bp.route('/getReleaseSet/<int:id>')
def getReleaseSet(id):
    repo = ReleaseSetsRepository()
    data = repo.get_item_by_id(id)
    response = make_response(data.to_dict())
    return response

@test_bp.route('/getCardinDeck/<int:id>')
def getCardinDeck(id):
    repo = CardinDeckRepository()
    data = repo.get_item_by_id(id)
    response = make_response(data.to_dict())
    return response
