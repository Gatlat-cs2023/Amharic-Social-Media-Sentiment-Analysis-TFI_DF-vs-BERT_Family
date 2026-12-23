# Local-Language Social Media Sentiment Analysis for Amharic: TF-IDF vs. BERT-Family Transformers, from Tweets to Comments

Three-class sentiment analysis (positive, neutral, negative) comparing character n-gram TF-IDF + logistic regression with AfroXLMR-base, trained on AfriSenti tweets and evaluated on tweets and YouTube comments.

Assignment 2 capstone (Project 6), Dept. of Artificial Intelligence and Robotics, AASTU. Author: Gatlat Both Dol (GSR0068/19).

## Results (macro-F1)

| Setting | TF-IDF | AfroXLMR |
|---|---|---|
| E1: AfriSenti → AfriSenti test | 0.492 | 0.535 |
| E2: AfriSenti → YouTube (zero-shot) | 0.511 | 0.558 |
| E3: YouTube only, 5-fold by video | 0.624 | 0.678 |
| E4: AfriSenti + YouTube folds | 0.586 | 0.636 |

- AfroXLMR beats TF-IDF by about 0.05 in every setting on YouTube comments.
- In-domain labels help: E3 is about 0.11–0.12 above E2.
- Latin-script comments are the hardest for both models.

E2–E4 are scored on 1,564 labeled comments. Paired differences, calibration, subgroup results and toxic-comment recall are in `results/`; per-model confidence intervals are in the report.

## Figures

![TF-IDF learning curve](figures/learning_curve_tfidf.png)

*Learning curve for the TF-IDF model.*

![Reliability diagram for E3](figures/reliability_e3.png)

*Reliability diagram for E3 (YouTube only): predicted confidence compared with observed accuracy.*

## Data

- **AfriSenti (Amharic):** 5,984 train, 1,497 dev, 1,999 test tweets, from the [shared-task repository](https://github.com/afrisenti-semeval/afrisent-semeval-2023).
- **YouTube:** top-level comments from 32 videos (8 topics), collected 19 December 2026 with the YouTube Data API v3. 2,030 sampled, 1,564 labeled by one annotator.

**No comment text is included in this repository.** URLs, e-mail addresses, handles, phone numbers and private names were replaced before analysis.

## Layout

| Path | Contents |
|---|---|
| `notebooks/` | 01 collection, 02 baselines (E1/E2), 03 E3/E4, 04 analysis, 05 quality checks, 06 demo |
| `src/amhsent/` | helper code, including text scrubbing |
| `config/` | video list and fold assignments |
| `docs/` | labeling guide |
| `results/` | aggregate JSON results |
| `figures/` | learning curve and reliability plots |
| `scripts/` | secret scan |
| `report/` | project report |

## How to run

1. Open the notebooks in Google Colab, in order. Use a T4 GPU for AfroXLMR.
2. Collection needs your own YouTube Data API key. Never commit it.
3. `06_demo.ipynb` trains on AfriSenti and opens a small demo.

The labeled YouTube comments are not released, so E2–E4 cannot be reproduced exactly from this repository. Recollected comments may differ.

## Limitations

- One annotator. Blind retest kappa is 0.75, but agreement with AfriSenti's labeling on 99 tweets is only 0.42.
- One platform, one collection day, 32 videos.
- One seed for E3 and E4.

## Intended use

Course research only. Not for content moderation or profiling people.

## License

Code is released under the MIT License (see `LICENSE`). This does not cover third-party data or models:
- AfriSenti dataset (Muhammad et al., 2023): CC BY 4.0
- AfroXLMR-base (Davlan/afro-xlmr-base): MIT
- YouTube comments are not included in this repository.