---
title: "Did shuffling the list change the picks?"
summary: "We shuffled and anonymized the same stock candidates to see whether input order or names changed the model picks."
date: 2026-07-16
language: en
slug: stability
---

# Did shuffling the list change the picks?

English · [简体中文](../zh-CN/research/stability.md)

## What we wanted to know

Would moving a stock to the top of the list change the model’s picks? We also tried hiding stock names and codes to see how much the model relied on them.

## What we tried

We froze candidate pools for 20 dates. For each date, we made five calls: original order, three shuffled orders, and anonymous symbols/names. That makes 100 calls, with no retries. Responses identified the actual model as `deepseek-v4-flash`.

We set a minimum of 95 passing responses before the test. Both the stock list and the reasons for each pick had to pass.

## What happened

Only **34 of 100** calls passed. The remaining 66 were rejected during selection validation. The original order passed 6/20, the shuffled setups passed 6/20, 5/20, and 11/20, and the anonymous setup passed 6/20.

We could compare two lists only if both responses passed. Just nine pairs qualified when we compared the original order with a shuffle. They shared an average of 8.89 of the ten picks. With identities hidden, only two pairs qualified, averaging nine shared picks. These samples are too small to tell us whether the model consistently makes the same choices.

Only one date met the requirement that all three shuffled setups share at least seven selections with the original; the requirement was 15 dates. The 95% interval for dependence on input position was `[-0.100067, -0.010193]`, just outside the required `[-0.10, 0.10]` interval. The first-row lift check passed, with upper bound `-0.164901` against a maximum of `0.10`. One passed check does not reverse the overall failed decision.

Most rejections involved unsupported concepts (24), risk sentences not tied to candidate fields (22), or unsupported themes (12). The remaining eight involved trading advice, external/future claims, field binding, missing schema fields, or reversed stability meaning.

## What we decided

We stopped before paying for a full 116-day replay. For the next experiment, we plan to spell out the explanation checks in the prompt and set the rules in advance. We will keep the current results on record.

## How to read it

The 34 passing responses shared an average of 9.29 stocks with the ten highest-ranked stocks under the original scoring rule. We did not measure investment returns in this test.

<details>
<summary>Technical source reference</summary>

The originals are retained in the private research archive. These fingerprints identify the versions used for this summary.

| Source file | SHA-256 |
| --- | --- |
| `hotsector-deepseek-stability-v1-receipt-20260716.json` | `fd15405d028dd988bcf53902f21a8c28c16b4e40ea7376f7ab2d44dbe6e526bb` |
| `hotsector-deepseek-challenger-v2-result-20260716.md` | `d7fb18cee8d47ebc9cd117a9f292663edc45781d797becb93353dbcac539dd76` |

</details>
