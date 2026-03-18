import boto3
import boto3.exceptions
import os
from botocore.exceptions import ClientError
import requests
import time
from tempfile import NamedTemporaryFile
from .constants import S3_BUCKET_NAME
from Server.utils.returnclasses import OperationResult

def upload_image_to_S3(img_url,id): #imgURL is the ygoAPI link to the image, id is the ygproid from the API
    '''Uploads an image S3 bucket using a URL and an ID for the key. If an item with the key given already exists in the bucket it will no reupload and return and ok'''
    profile = os.getenv("AWS_PROFILE")
    if profile:
        session = boto3.Session(profile_name=profile)
        s3 = session.client('s3')
    else:
        s3 = boto3.client('s3')
    
    
    s3_key = f'{id}.jpg'
    s3_url = f'https://{S3_BUCKET_NAME}.s3.amazonaws.com/{s3_key}' 
    retries = 0 

    #if exists check:

    try: 
        s3.head_object(Bucket = S3_BUCKET_NAME, Key = s3_key )
        return OperationResult.ok(data={'status':'key already exists'})
    except ClientError as e:
        if e.response['Error']['Code'] == '404':
            while retries < 3: 
                try:
                    img_bin = requests.get(img_url, timeout=30).content
                    with NamedTemporaryFile(suffix=".jpg") as temp_file:
                        temp_file.write(img_bin)
                        file_name=temp_file.name
                        s3.upload_file(file_name,S3_BUCKET_NAME,s3_key)
                    return OperationResult.ok(data = {'url': s3_url})
                
                except Exception as e:
                    retries +=1 
                    print(f'Error getting image for id {id} Attempt # {retries} Error: {e}')
                    if retries >= 3:
                        return OperationResult.fail(error_type='placeholder',error_details='str',metadata={'image_id':id})
                    time.sleep(60)
        else:
            return OperationResult.fail(error_type='someAWS', error_details={e})
    except Exception as allerror:
        print(allerror)
        return OperationResult.fail(error_type='zzz', error_details='zaza')
    

if __name__ == '__main__':
    test_url = 'https://images.ygoprodeck.com/images/cards/46986414.jpg'
    upload_image_to_S3(test_url, 9876,'shamsk')
