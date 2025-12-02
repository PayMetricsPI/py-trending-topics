import glob
import boto3
import os

def download_files(local_dir: str, bucket_name: str):
    s3 = boto3.client("s3")
    response = s3.list_objects_v2(Bucket = bucket_name)

    if "Contents" not in response:
        print("Nenhum arquivo encontrado.")
        return

    for obj in response["Contents"]:
        key = obj["Key"]

        nome_arquivo = os.path.basename(key)
        caminho_local = os.path.join(local_dir, nome_arquivo)

        s3.download_file(bucket_name, key, caminho_local)

        print(f"Baixado")

