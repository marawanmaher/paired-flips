# Paired Flips

Find the regressions hidden inside an accuracy gain. Compare two prompts, models or releases on the same cases with one local CSV and Python 3.9+. No install or network access required.

```sh
python3 flips.py example.csv
```

The eight fictional cases include four improvements and one regression. Two stayed correct and one stayed wrong. Accuracy rose by 37.5 percentage points. Only five pairs changed, giving a two-sided exact McNemar p-value of 0.375.

## Data contract

Use the header `case,before,after`. Each case ID must be unique. Both scores must be binary, with 1 meaning correct. Decide how to score missing answers in advance and keep every scheduled case. You can use arbitrary IDs without sharing prompts or responses.

## Interpretation

Change is (gains − losses) divided by the total number of cases. The exact test conditions on the number of changed pairs. Under the null, each independent change is equally likely to favour either version. The program doubles the smaller inclusive binomial tail and caps the result at one. With zero changes it reports one.

Repeated variants from one scenario can be dependent. Do not enter those as independent observations. Define one binary outcome per independent family in advance or use a method that accounts for clustering. The [Who Said No? replication](https://github.com/marawanmaher/research/tree/main/studies/who-said-no/replication) illustrates how to handle multiple formats per family. This utility handles a single comparison without multiplicity adjustment.

Maintained by [Marawan Maher Youssef](https://github.com/marawanmaher). Small synthetic examples of ambiguous scoring decisions are welcome in issues.

[MIT license](LICENSE) · [Cite this software](CITATION.cff)
