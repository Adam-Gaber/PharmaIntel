# Drug Adverse Event Analysis Dashboard

An interactive Power BI dashboard exploring 769K drug adverse event reports: who is affected, where reports come from, and how often they are serious or fatal. Built as a DEPI (Digital Egypt Pioneers Initiative) final project.

<!-- Add screenshots to an images/ folder, then remove these comment markers
![Overview](images/page1.png)
![Map](images/page2.png)
![Severity](images/page3.png)
-->

## Key figures

| Metric | Value |
|---|---|
| Safety reports | 769,274 |
| Serious reports | 58.8% |
| Reports flagged with death | 80,220 (10.4%) |
| Reports from the US | 66% |
| Female / male / unknown | 59% / 35% / 6% |

- Reports with a known age skew older (median 56), but age is missing for 38% of reports.
- The most frequently reported reaction terms are drug ineffective, death, nausea and fatigue.
- Etanercept, natalizumab and interferon beta-1a are the most frequent standardized drug names, counting all drug roles.

## Dashboard pages

1. **Overview:** report, drug and reaction counts; reports by sex and country; serious and death rates over time; slicers for sex and reaction outcome.
2. **Geography:** map of reporter countries.
3. **Severity:** serious and death rates, deaths by sex, a decomposition tree by age and drug, and a drug role slicer.

## Data model

The data comes from FDA adverse event reports (openFDA / FAERS). Received dates run from 1991 to 2013, with about 92% in 2013.

| Table | Rows | Contents |
|---|---|---|
| `events` | 769,274 | One row per report: date, country, sex, age, serious and death flags |
| `drugs` | 2,169,615 | Drug names, role, indication |
| `reactions` | 2,309,496 | Reaction term and outcome |

`drugs` and `reactions` each link many-to-one to `events` on `safetyreportid`.

## DAX measures

```dax
total reports       = COUNTROWS(events)
total series report = CALCULATE(DISTINCTCOUNT(events[safetyreportid]), events[serious_flag] = 1)
non-series reports  = [total reports] - [total series report]
serious rate        = DIVIDE([total series report], [total reports], 0)
death reports       = CALCULATE([total reports], events[death_flag] = 1)
death rate          = DIVIDE([death reports], [total reports], 0)
total drugs         = DISTINCTCOUNT(drugs[drug_name])
total reactions     = DISTINCTCOUNT(reactions[reaction])
```

## How to open

1. Install [Power BI Desktop](https://powerbi.microsoft.com/desktop/).
2. Clone this repository and open the `.pbix` file.

The data is stored inside the file. To refresh it, point the three Power Query sources (`events.csv`, `drugs.csv`, `reactions.csv`) to your own copies.

## Limitations

- Adverse event reports do not prove that a drug caused a reaction.
- The rates are shares of reports, not risk among people taking a drug.
- Trends over time mostly reflect how the data was sampled, since early years have very few reports.
- Drug names are not fully standardized, so distinct drug counts are inflated by spelling and dosage variants.

## Tools

Power BI Desktop, Power Query, DAX

## Author

Bassant Walid: [LinkedIn](https://www.linkedin.com/in/basant-waleed-33029a345?utm_source=share_via&utm_content=profile&utm_medium=member_android)

