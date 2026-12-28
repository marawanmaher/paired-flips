# Paired Flips

Find the regressions hidden inside an accuracy gain. Compare two prompts, models or releases on the same cases with one local CSV and Python 3.9+. No install or network access required.

```sh
python3 flips.py example.csv
```

The eight fictional cases include four improvements and one regression. Two stayed correct and one stayed wrong. Accuracy rose by 37.5 percentage points. Only five pairs changed, giving a two-sided exact McNemar p-value of 0.375.

## Independent pairs

Use the header `case,before,after`. Each case ID must be unique. Both scores must be binary, with 1 meaning correct. Decide how to score missing answers in advance and keep every scheduled case. You can use arbitrary IDs without sharing prompts or responses.

## Interpretation

Change is (gains − losses) divided by the total number of cases. The exact test conditions on the number of changed pairs. Under the null, each independent change is equally likely to favour either version. The program doubles the smaller inclusive binomial tail and caps the result at one. With zero changes it reports one.

## Repeated variants of one scenario

If several prompts or images belong to one independent unit, assign them the same group. Use the header `case,before,after,group` with globally unique case IDs and nonempty group labels. Choose the grouping before looking at the results.

```sh
python3 flips.py --grouped grouped.csv
```

The eight gains in this fictional example come from two scenarios with four variants each. Swapping the two systems within whole scenarios gives a two-sided p-value of 0.5. Treating all eight as independent would give 0.0078125.

For each group, sum gains minus losses. The statistic is the absolute sum of these group differences. Under the null, signs must be independently exchangeable across groups, conditional on their magnitudes. Grouping alone cannot justify this assumption. The reported change weights each row equally, so larger groups have more influence. The program counts all sign assignments at least as extreme as observed via integer subset sums. Zero differences drop out. Equal nonzero magnitudes reduce to the binomial calculation. The procedure covers a single planned comparison without multiplicity adjustment.

### Reproduce a study result

The [Who Said No? preprint](https://marawanmaher.github.io/research/who-said-no/) used three formats per scenario. Its third study compared putting a grant rule first versus last. Recreate the primary comparison for Gemma 4 E2B using the [released episode indicators](https://github.com/marawanmaher/research/tree/study-1.0/studies/who-said-no/replication).

```sh
curl -fsSL https://raw.githubusercontent.com/marawanmaher/research/study-1.0/studies/who-said-no/replication/episodes.csv -o episodes.csv
python3 study_example.py episodes.csv > study3.csv
python3 flips.py --grouped study3.csv
```

The converter verifies the file digest and pairs 108 authorised cases in 36 scenario families. Moving the grant rule last cost ten correct completions with no gains. Each loss came from a different family, giving a two-sided p-value of 0.001953125. This rechecks the published measurements. The study controls and limitations are described in the [protocol](https://github.com/marawanmaher/research/blob/study-1.0/studies/who-said-no/protocols/03.md).

Run `python3 -m unittest -v` to compare the calculation against exhaustive enumeration of all 625 four-group vectors with entries from −2 to 2, and to check independent pairs, ties and invalid inputs.

Maintained by [Marawan Maher Youssef](https://github.com/marawanmaher). An AI assistant contributed to the grouped implementation, tests and example.

[MIT license](LICENSE) · [Cite this software](CITATION.cff)
