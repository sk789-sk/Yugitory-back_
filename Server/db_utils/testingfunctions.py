from sqlalchemy import text
from sqlalchemy.sql.expression import func
from Server.config import app , db
from Server.models import ReleaseSet, Card , CardinSet , AltArt
import random

def testUpdatefunction():
    #We similulate and update as missing releaesSets
    #Some of the CardsintheSet are new, some of them are reprints

    #Lets randomly select 5 releaseSets from the database and delete them
    #We need to delete the associated CardsinSets as well
    #From each releaseSet lets select 1 card
    #Lets delete all things associated with that Card (CardsinSets, AltArts)


    #1. Get the id of the Release_Sets and delete cardsinSets associated with that, keep a tally of the card_ids associated with that as well.
    #2. Delete the releaseSets

    #1. Getting 5 random ReleaseSets

    randomSets = ReleaseSet.query.order_by(func.random()).limit(5).all()
    print(f'Selected Sets are: {[s.name for s in randomSets]}')
    randomCardids = set()

    for release_set in randomSets:
        cards_in_set = CardinSet.query.filter(CardinSet.set_id==release_set.id).all()
        random_cis = random.choice(cards_in_set)
        random_card_id = random_cis.card_id
        randomCardids.add(random_card_id)
        for card in cards_in_set:
            db.session.delete(card)
    
    print(f'Deleting random cards')
    for card_id in randomCardids:
        card_in_set_references = CardinSet.query.filter(CardinSet.card_id==card_id).all()
        for cis in card_in_set_references:
            db.session.delete(cis)

        #Delete AltArts if applicable
        alt_arts = AltArt.query.filter(AltArt.card_id==card_id).all()
        for alt_art in alt_arts:
            db.session.delete(alt_art)

        card_to_delete = Card.query.get(card_id)
        print(f'deleting {card_to_delete.name}')
        db.session.delete(card_to_delete)
        

    for release_set in randomSets:
        db.session.delete(release_set)

    db.session.commit()

def delete_set_and_Cards(set_name):
    pass

def delete_set(set_name):
    release_set = ReleaseSet.query.filter(ReleaseSet.name==set_name).first()
    if release_set:
        print(f'Deleting set {release_set.name}')
        release_set_id = release_set.id
        cards_in_releaseSet = CardinSet.query.filter(CardinSet.set_id==release_set_id).all()
        for card in cards_in_releaseSet:
            db.session.delete(card)
        db.session.delete(release_set)
    db.session.commit()
def deleteSet(set_name):


    #https://db.ygoprodeck.com/api/v7/cardinfo.php?cardset=Abyss%20Rising
    try:        
        result = db.session.execute(text('SELECT * FROM "ReleaseSets" WHERE name=:set_name'), {'set_name' : set_name})
        #print(f'Simple query result: {result.fetchone()}')
        print(result)
        if result:
            id = result.fetchone()[0]
            delete_query = 'DELETE FROM "CardsinSets" WHERE set_id=:set_id'
            print(f'currently deleting {set_name} which has id {id}')
            db.session.execute(text('DELETE FROM "CardsinSets" WHERE set_id=:id'), {'id' : id})

            db.session.execute(text('DELETE FROM "ReleaseSets" WHERE id=:id'), {'id':id})


        db.session.commit()
    except Exception as e:
        db.session.rollback()
        print(f'{e}')

def deleteCard(card_name):
    pass

def deleteCardinSet(card_code, set_code):
    pass

def deleteAltArt(card_id, alt_ygopro_id):
    pass

if __name__ == "__main__":

    with app.app_context():
        # deleteSet('Absolute Powerforce')
        # deleteSet('The Duelist Genesis')
        # deleteSet('Abyss Rising')
        # deleteSet('Quarter Century Stampede')
        # deleteSet('Alliance Insight')
        # db.session.execute(text('DELETE FROM "Cards" WHERE "LegalDate"=:id'), {'id':'2008-09-02'})
        testUpdatefunction()
        # delete_set('Primal Origin')