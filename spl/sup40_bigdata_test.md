# DEEPER SUPREME-40: more training data (174 dpboss charts) – fair test

Train: 138 dpboss charts (51056 rounds, every 3rd round); removed 27 charts of the same markets as Sets 01-24. Judged on 54709 rounds of Sets 01-24 (never trained on them; SUPREME = out-of-fold).

| List (40 numbers) | early | **late** | **last year** | late v SUPREME (rounds) |
|---|---|---|---|---|
| SUPREME-40 (now) | 44.19% | 44.62% | 45.42% | +0 |
| chart model, Sets 01-24 only | 44.30% | 44.56% | 45.18% | -16 |
| chart model, 174 big charts | 44.02% | 44.16% | 44.92% | -127 |
| SUPREME + big chart model (b=0.75, chosen early) | 45.13% | 45.06% | 45.50% | +121 |
| SUPREME + small chart model (b=1.0, chosen early) | 45.23% | 45.30% | 45.97% | +187 |

| blend b | early | late | last year |
|---|---|---|---|
| 0 | 44.19% | 44.62% | 45.42% |
| 0.1 | 44.55% | 44.70% | 45.42% |
| 0.2 | 45.01% | 45.08% | 45.89% |
| 0.35 | 45.09% | 45.10% | 45.81% |
| 0.5 | 44.97% | 45.04% | 45.65% |
| 0.75 | 45.13% | 45.06% | 45.50% |
| 1.0 | 45.02% | 44.94% | 45.28% |

Late half, blend v SUPREME: only blend passes 3034, only SUPREME passes 2913, z = +1.57 (|z| ≥ 2 needed).
Dropped charts: balaji, gowa, kalyan-night, kalyan, madhur-day, madhur-night, maharani-day, maharani-night, maharani, main-bazar, maya-bazar, milan-day, milan-night, night-time-bazar, rajdhani-day, rajdhani-night, rakhi-morning, sridevi-night, sridevi, srilakshmi, super-time, supreme-day, supreme-night, teen-patti, time-bazar-morning, time-bazar, vaishnavi-day
Time 862s
