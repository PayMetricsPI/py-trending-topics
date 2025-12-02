import pandas as pd
import statsmodels.formula.api as smf
import json
from s3.service.S3SendService import upload_files

hardware_termos = pd.read_csv(
    "/home/guilherme/py-trending-topics/hardware_termos.csv",
    encoding="UTF-8"
)
hardware_termos["date"] = pd.to_datetime(hardware_termos["date"])

hardware_termos_diario = hardware_termos.groupby("date").agg({
    "cpu": "max",
    "ram": "max",
    "disco": "max",
    "valor": "max"
}).reset_index()

hardware_termos_diario["month"] = hardware_termos_diario["date"].dt.month
hardware_termos_diario["day"] = hardware_termos_diario["date"].dt.day

hardware_by_md = hardware_termos_diario.groupby(["month", "day"]).agg({
    "valor": "max",
    "cpu": "max",
    "ram": "max",
    "disco": "max"
}).reset_index()

print("CORRELAÇÕES")
print("Corr valor vs ram:", hardware_termos_diario["valor"].corr(hardware_termos_diario["ram"]))
print("Corr valor vs cpu:", hardware_termos_diario["valor"].corr(hardware_termos_diario["cpu"]))
print("Corr valor vs disco:", hardware_termos_diario["valor"].corr(hardware_termos_diario["disco"]))

print("\nREGRESSÕES")

modelo_ram = smf.ols("ram ~ valor", data=hardware_termos_diario).fit()
modelo_cpu = smf.ols("cpu ~ valor", data=hardware_termos_diario).fit()
modelo_disco = smf.ols("disco ~ valor", data=hardware_termos_diario).fit()

print(modelo_ram.summary())
print(modelo_cpu.summary())
print(modelo_disco.summary())

previsao = pd.DataFrame({
    "date": pd.date_range(start="2026-01-01", end="2026-12-31", freq="D")
})

previsao["month"] = previsao["date"].dt.month
previsao["day"] = previsao["date"].dt.day

previsao = previsao.merge(
    hardware_by_md,
    on=["month", "day"],
    how="left"
)

previsao.loc[
    previsao["valor"].isna(),
    ["cpu", "ram", "disco"]
] = None

previsao["cpu_pred"] = modelo_cpu.predict(previsao)
previsao["ram_pred"] = modelo_ram.predict(previsao)
previsao["disco_pred"] = modelo_disco.predict(previsao)

previsoes = previsao[[
    "date",
    "valor",
    "cpu", "cpu_pred",
    "ram", "ram_pred",
    "disco", "disco_pred"
]]

previsoes = previsoes.astype(object).where(pd.notna(previsoes), None)

json_timeseries = []
json_calendar = []

previsoes["alert"] = (
    (previsoes["ram_pred"] >= 120) |
    (previsoes["cpu_pred"] >= 120) |
    (previsoes["disco_pred"] >= 120)
)

for _, row in previsoes.iterrows():
    date_str = row["date"].strftime("%Y-%m-%d")

    json_timeseries.append({
        "date": date_str,
        "valor": row["valor"],
        "cpu_real": row["cpu"],
        "cpu_pred": row["cpu_pred"],
        "ram_real": row["ram"],
        "ram_pred": row["ram_pred"],
        "disco_real": row["disco"],
        "disco_pred": row["disco_pred"],
    })

    json_calendar.append({
        "date": date_str,
        "value": row["valor"],
        "alert": bool(row["alert"])
    })

json_final = {
    "timeseries": json_timeseries,
    "calendar": json_calendar
}

with open("hardware_previsoes.json", "w", encoding="utf-8") as f:
    json.dump(json_final, f, indent=4, ensure_ascii=False)

bucket_name = "bucket-guigo-client"
upload_files("hardware_previsoes.json", bucket_name, "pred/")
