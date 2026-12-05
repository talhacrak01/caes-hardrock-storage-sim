# Artificial Hard-Rock AA-CAES & Underground Air Storage Simulator (Devlog #13)

Teori veya kapalı kutu simülasyon yazılımları değil; doğrudan indirip kendi bilgisayarında çalıştırabileceğin açık kaynaklı **Python** termodinamik, kaya mekaniği ve maliyet duyarlılığı modeli. Çin'de **16 Kasım 2026**'da şebekeye bağlanan **Yuanchu No. 1** (`300 MW / 1.800 MWh`, Yumen / Gansu) yapay sert kaya mağaralı AA-CAES tesisini **Peng-Robinson gerçek gaz denklemi**, **315 / 315 °C** 2 kademeli türbin genleşmesi, termal enerji deposu (`~1,91 GWh_th`) ve **BOTAŞ Tuz Gölü** yeraltı kavernaları kıyasıyla doğrular.

---

## Doğrulanan Mühendislik Bulguları

| Başlık | Parametreler | Python Çıktısı | Kaynak / Referans |
|---|---|---|---|
| **Termodinamik Tutarlılık** | `200.000 m³`, `170 -> 110 bar` (`42 °C`) | `12,84 kt` hava, **`1.791,7 MWh`** (2 kademeli) | SEWPG (`315/315 °C`), CEEC (`1.800 MWh` beyanı) |
| **İkinci Depo (TES)** | Basınçlı sıcak su + üçlü ergimiş tuz | `534,8 kJ/kg`, **`1,91 GWh_th`** (`1,06x` elektrik) | CEEC EPC / SEWPG; günlük `%0,5–1` ısıl kayıp |
| **Kaya Örtü Yükü (`110 m`)** | `180 bar` (`18 MPa`) vs litostatik `2,86 MPa` | **`6,29x` örtü yükü** (yükü kaya kütlesi taşır) | LRC kaya mekaniği (`> %70` yük kayada), ön-test `126,3 bar` |
| **LFP Maliyet & Verim Kıyası** | Yuanchu `~204 $/kWh` vs Ember `2025` `~125 $/kWh` | `%72` vs `%85–88` LFP (~yarı yarıya az kayıp) | Ember (`2025` all-in), BNEF (`Ara 2026` paket `+%23 -> 89 $/kWh`) |
| **BOTAŞ Tuz Gölü Kıyas** | Tek kaverna `630.000–750.000 m³`, `1.100–1.500 m` | Yuanchu 4 tünelin **`3,15x–3,75x`** hacmi | AIIB (`2018`), Merey (`2019`), BOTAŞ (`52` kaverna hedefi) |

---

## Simülasyon Grafikleri

### 1. Peng-Robinson Deşarj Eğrisi (`170 -> 110 bar`)
![Peng-Robinson AA-CAES Discharge](docs/peng_robinson_discharge.png)

### 2. Depolama Süresi & Birim CAPEX Duyarlılığı (`4h -> 24h`)
![Duration CAPEX Sensitivity](docs/duration_capex_sensitivity.png)

---

## Kurulum ve Çalıştırma

```bash
git clone https://github.com/talhacrak01/caes-hardrock-storage-sim.git
cd caes-hardrock-storage-sim
pip install -r requirements.txt
python -m caes_sim.simulate
```

---

### English Summary

Open-source Python thermodynamic and techno-economic verifier for artificial hard-rock lined cavern AA-CAES, anchored on China's Yuanchu No. 1 (`300 MW / 1,800 MWh`, `110 m` depth, `200,000 m3`, `18 MPa` design, `72%` claimed RTE). Using the Peng-Robinson equation of state (`17 -> 11 MPa`, `315 / 315 C` two-stage expansion), the model reproduces `1,791.7 MWh` output alongside `1.91 GWh_th` thermal storage sizing and rock overburden stress ratio (`~6.3x` at `110 m`), demonstrating why hard-rock CAES loses to `~$125/kWh` (`2025` all-in) LFP at `6h` duration and relies on long-duration (`>10h`) low-cost surplus electricity.
