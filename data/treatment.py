import pandas
import numpy

numpy.random.seed(123)

seasonal_terms = pandas.read_csv("/home/guilherme/Downloads/seasonal-terms.csv", encoding = "UTF-8", sep = ",")

leituras_bruno = pandas.read_csv("/home/guilherme/Downloads/csvs-grupo/CSVBruno.csv", encoding = "UTF-8", sep = ";")
leituras_gabi = pandas.read_csv("/home/guilherme/Downloads/csvs-grupo/CSVGabi.csv", encoding = "UTF-8", sep = ";")
leituras_piatto = pandas.read_csv("/home/guilherme/Downloads/csvs-grupo/CSVPiatto.csv", encoding = "UTF-8", sep = ";")
leituras_samuel = pandas.read_csv("/home/guilherme/Downloads/csvs-grupo/CSVSamuel.csv", encoding = "UTF-8", sep = ";")
leituras_guilherme = pandas.read_csv("/home/guilherme/Downloads/csvs-grupo/CSVGuilherme.csv", encoding = "UTF-8", sep = ";")

leituras_grupo = pandas.concat([
    leituras_bruno,
    leituras_gabi,
    leituras_piatto,
    leituras_samuel,
    leituras_guilherme
], ignore_index = True)

def remove_outliers_iqr(series):
    Q1 = series.quantile(0.25)
    Q3 = series.quantile(0.75)
    IQR = Q3 - Q1
    
    lim_inf = Q1 - 1.5 * IQR
    lim_sup = Q3 + 1.5 * IQR

    return series[(series >= lim_inf) & (series <= lim_sup)]

cpu = remove_outliers_iqr(leituras_grupo["cpu"])
ram = remove_outliers_iqr(leituras_grupo["ram"])
disco = remove_outliers_iqr(leituras_grupo["disco"])
mb_enviados = remove_outliers_iqr(leituras_grupo["mb_enviados"])
mb_recebidos = remove_outliers_iqr(leituras_grupo["mb_recebidos"])

maximo_cpu = cpu.max()
maximo_ram = ram.max()
maximo_disco = disco.max()
maximo_mb_enviados = mb_enviados.max()
maximo_mb_recebidos = mb_recebidos.max()

minimo_cpu = cpu.min()
minimo_ram = ram.min()
minimo_disco = disco.min()
minimo_mb_enviados = mb_enviados.min()
minimo_mb_recebidos = mb_recebidos.min()

mediana_cpu = cpu.median()
mediana_ram = ram.median()
mediana_disco = disco.median()
mediana_mb_enviados = mb_enviados.median()
mediana_mb_recebidos = mb_recebidos.median()

media_cpu = cpu.mean()
media_ram = ram.mean()
media_disco = disco.mean()
media_mb_enviados = mb_enviados.mean()
media_mb_recebidos = mb_recebidos.mean()

desvio_cpu = cpu.std()
desvio_ram = ram.std()
desvio_disco = disco.std()
desvio_mb_enviados = mb_enviados.std()
desvio_mb_recebidos = mb_recebidos.std()

date_range = pandas.date_range(start = "2020-01-01", end = "2025-01-01", freq = "D")
future_date_range = pandas.date_range(start = "2025-01-01", end = "2028-01-01", freq = "D")

leituras = pandas.DataFrame({
    "date": date_range,
    "codigo_maquina": "COD001",
    "mac_address": "ac:f2:3c:00:8f:3f",
    "cpu": numpy.random.normal(media_cpu, desvio_cpu, len(date_range)),
    "ram": numpy.random.normal(media_ram, desvio_ram, len(date_range)),
    "disco": numpy.random.normal(media_disco, desvio_disco, len(date_range)),
    "mb_enviados": numpy.random.normal(media_mb_enviados, desvio_mb_enviados, len(date_range)),
    "mb_recebidos": numpy.random.normal(media_mb_recebidos, desvio_mb_recebidos, len(date_range)),
    "processos_ativos": numpy.random.normal(350, 10, len(date_range)),
    "tempo_boot": numpy.random.normal(1.76e9, 0.1e9, len(date_range))
})

seasonal_terms["date"] = pandas.to_datetime(seasonal_terms["date"])
leituras["date"] = pandas.to_datetime(leituras["date"])

hardware_termos = leituras.merge(seasonal_terms, on = "date", how = "inner")

idx = hardware_termos["valor"] > 65 

hardware_termos.loc[idx, "cpu"] = media_cpu * 2
hardware_termos.loc[idx, "ram"] = media_ram * 2
hardware_termos.loc[idx, "disco"] = media_disco * 2

hardware_termos.to_csv(
    "/home/guilherme/py-trending-topics/hardware_termos.csv",
    index=False,
    encoding="utf-8"
)