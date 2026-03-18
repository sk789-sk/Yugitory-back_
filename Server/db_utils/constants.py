#API Endpoints

ALL_CARD_ENDPOINT = 'https://db.ygoprodeck.com/api/v7/cardinfo.php'
ALL_SET_ENDPOINT = 'https://db.ygoprodeck.com/api/v7/cardsets.php'
SINGLE_SET_ENDPOINT = 'https://db.ygoprodeck.com/api/v7/cardinfo.php?cardset='
SINGLE_CARD_ENDPOINT_NAME = 'https://db.ygoprodeck.com/api/v7/cardinfo.php?name='
SINGLE_CARD_ENDPOINT_ID = 'https://db.ygoprodeck.com/api/v7/cardinfo.php?id='
CARD_FLAG_ENDPOINT = 'https://db.ygoprodeck.com/api/v7/cardinfo.php?type='

# S3 configurations
S3_BUCKET_NAME = 'yugitorycardimages'
S3_TEST_BUCKET_NAME = 'yugitorytestbucket'


# API Retry configurations
MAX_RETRIES = 3
RETRY_DELAY = 5  # seconds

# Card Toggles 

TYPE_ENDPOINT_DICT = {
    "Effect Monster" : ['isEffect'],
    "Flip Effect Monster" : ['isFlip', 'isEffect'],
    "Gemini Monster" : ['isGemini'], 
    "Normal Tuner Monster" : ['isTuner'],
    "Pendulum Effect Monster" : ['isEffect','isPendulum'], 
    "Pendulum Flip Effect Monster" : ['isEffect','isFlip','isPendulum'], 
    "Pendulum Normal Monster" : ['isPendulum'], 
    "Pendulum Tuner Effect Monster" : ['isPendulum','isTuner','isEffect'], 
    "Ritual Effect Monster" : ['isRitual', 'isEffect'],
    "Ritual Monster" : ['isRitual'],
    "Spirit Monster" : ['isSpirit'],
    "Toon Monster" : ['isToon'],
    "Tuner Monster" : ['isTuner'],
    "Union Effect Monster" : ['isUnion'], 
    "Fusion Monster" : ['isFusion'],
    "Link Monster" : ['isLink'],
    "Pendulum Effect Fusion Monster" : ['isPendulum','isFusion','isEffect'],
    "Synchro Monster" : ['isSynchro'], 
    "Synchro Pendulum Effect Monster" : ['isSynchro','isPendulum','isEffect'],
    "Synchro Tuner Monster" : ['isSynchro','isTuner'],
    "XYZ Monster" : ['isXYZ'],
    "XYZ Pendulum Effect Monster" : ['isXYZ','isPendulum','isEffect']
}

SINGLE_TOGGLES_DICT = {
    "Effect":'isEffect',
    "Flip": 'isFlip',
    "Tuner":'isTuner',
    "Spirit":'isSpirit',
    "Union": 'isUnion',
    "Gemini": 'isGemini',
    "Pendulum" : 'isPendulum',
    "Ritual": 'isRitual',
    "Toon": 'isToon',
    "Fusion": 'isFusion',
    "Synchro": 'isSynchro',
    "Xyz": 'isXYZ',
    "Link": 'isLink'

}