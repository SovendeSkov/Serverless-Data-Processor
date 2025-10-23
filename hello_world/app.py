import json
import boto3
import os
import csv
import io

s3 = boto3.client('s3')
DESTINATION_BUCKET = os.environ.get('DESTINATION_BUCKET')

def lambda_handler(event, context):
    # 1. Log the entire event from S3
    print("## RECEIVED EVENT:")
    print(json.dumps(event))

    # 2. Extract bucket and key
    source_bucket = event['Records'][0]['s3']['bucket']['name']
    source_key = event['Records'][0]['s3']['object']['key']
    print(f"## PARSED: Bucket is '{source_bucket}', Key is '{source_key}'")
    
    try:
        # 3. Get the CSV file from S3
        print("## ACTION: Getting object from source bucket...")
        response = s3.get_object(Bucket=source_bucket, Key=source_key)
        csv_content = response['Body'].read().decode('utf-8')
        print("## SUCCESS: Got object from source bucket.")

        # 4. Process the CSV data
        csv_file = io.StringIO(csv_content)
        reader = csv.DictReader(csv_file)
        data = [row for row in reader]
        json_content = json.dumps(data, indent=4)
        print(f"## SUCCESS: Processed {len(data)} rows of data.")

        # 5. Save the JSON file to the destination bucket
        destination_key = os.path.splitext(source_key)[0] + '.json'
        print(f"## ACTION: Putting object into destination bucket '{DESTINATION_BUCKET}' with key '{destination_key}'...")
        
        s3.put_object(
            Bucket=DESTINATION_BUCKET,
            Key=destination_key,
            Body=json_content,
            ContentType='application/json'
        )
        print("## SUCCESS: File uploaded to destination.")

        return {
            'statusCode': 200,
            'body': json.dumps('File processed successfully!')
        }

    except Exception as e:
        print("## ERROR: An error occurred.")
        print(e)
        raise e