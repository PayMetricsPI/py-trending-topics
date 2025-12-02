from s3.service.S3SendService import upload_files
from s3.service.S3ReceivedService import download_files

bucket_raw = "trending/bucket-guigo-raw"
bucket_trusted = "output/bucket-guigo-trusted"

# Aqui eu estou trazendo os csvs 'crus' do bucket raw
upload_files("/home/guilherme/Documentos/csvs/*.csv", bucket_raw)

# Aqui eu baixo os csvs depois do tratamento da ETL
download_files(".", bucket_trusted)

