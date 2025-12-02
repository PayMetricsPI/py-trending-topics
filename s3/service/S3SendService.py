import glob
import boto3
import os

def upload_files(local_path: str, bucket_name: str, s3_prefix: str = ""):
    s3 = boto3.client('s3')
    csv_files = glob.glob(local_path)

    if not csv_files:
        print("Nenhum arquivo CSV encontrado")
        return
    
    for csv_file in csv_files:
        filename = os.path.basename(csv_file)
        s3_path = f"{s3_prefix}{filename}"

        s3.upload_file(csv_file, bucket_name, s3_path)
        print(f"Enviado")
