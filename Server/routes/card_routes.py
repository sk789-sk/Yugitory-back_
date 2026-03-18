from flask import Blueprint, make_response , jsonify , request
from sqlalchemy.exc import SQLAlchemyError

#local imports
from Server.models import Card
from Server.utils.flaskutils import get_filter_params
from Server.utils.server_responseutils import paginate , server_error_response , item_not_found_response
from Server.repo.card_repo import CardRepository

cards_bp = Blueprint('cards', __name__)


@cards_bp.route('/getAllCards')
def get_all_cards():
    #1. Extract the info from URL and create the filters
    #2. Create the query
    #3. Execute the query
    #4. Return the results
    filters = get_filter_params(CardRepository,request.args)
    page = request.args.get('page',default=1,type=int)
    per_page = request.args.get('per_page',default=20,type=int)

    repo = CardRepository()
    query = repo.filter(*filters)

    try:
        filters = get_filter_params(CardRepository,request.args)
        page = request.args.get('page',default=1,type=int)
        per_page = request.args.get('per_page',default=20,type=int)

        repo = CardRepository()
        query = repo.filter(*filters).order_by(Card.name)

        print(query)
        #Adding in the orderby right here
        #query.order_by(Card.name)

        # repo = CardRepository()
        # query = repo.filter(*filters)
        paginated_results = repo.paginate(query, page=page, per_page=per_page)
        
        card_list = [card.to_dict(rules=('-card_in_deck','-card_in_inventory','-card_on_banlist','-releaseSet','-card_in_set')) for card in paginated_results.items]

        response_data = {
            'cards' : card_list,
            'page' : page,
            'per_page' : per_page,
            'total_pages' : paginated_results.pages,
            'total_items' : paginated_results.total
        }
        response = make_response(jsonify(response_data), 200)        
    except SQLAlchemyError as se:
        error_message = f'Error w/ SQLAlchemy {se}'
        print(error_message)
        return server_error_response()
    except Exception as e:
        error_message = f'Error {e}'
        print(error_message)
        return make_response(jsonify({'error': error_message}), 500)
    return response

@cards_bp.route('/getSingleCard/<int:card_id>')
def get_single_card_id(card_id):
    repo = CardRepository()
    card_info = repo.get_item_by_id(card_id)    
    if card_info:
        response = make_response(jsonify(card_info.to_dict(rules=('-card_in_deck','-card_in_set.card_in_inventory','-card_on_banlist'))),200) #'-card_in_deck'
    else:
        response = item_not_found_response()
    return response    
    
@cards_bp.route('/getSingleCardsAltArt/<int:card_id>')
def get_single_cards_AltArts(card_id):
    repo = CardRepository()
    alt_art_info = repo.get_cards_AltArts(card_id)
    alt_art_list = [item.to_dict() for item in alt_art_info]
    response = make_response(jsonify(alt_art_list))
    return response
