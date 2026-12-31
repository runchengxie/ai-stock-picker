---
title: "What daily records can we verify?"
summary: "This release contains one offline rehearsal from July 18, 2026. It includes no verified series of daily decisions."
date: 2026-07-18
language: en
slug: daily
---

# What daily records can we verify?

English · [简体中文](../zh-CN/research/daily.md)

## The question

Historical replay helps debug an idea. A daily observation asks a different question: what did the process decide before later outcomes were known?

## What is included now

The published material covers one offline rehearsal on July 18, 2026, using the July 17 signal. It contains no verified series of daily decisions.

We used prepared responses, made no calls to OpenAI or DeepSeek, and measured no subsequent returns.

## What the rehearsal found

When we restricted the choices, the ten picks matched the original scoring rule. A majority veto replaced one stock. A simple rule made the same swap, so the rehearsal showed no added information from GPT.

The plan named DeepSeek, but the rehearsal manifest named OpenAI. We could reproduce the stock list without being able to verify that the run followed the original plan.

Three repeated logical runs were recorded, but duplicate response bytes and shared timestamps do not establish independent model samples.

## What comes next

Before publishing a day’s record, we need to check the three runs, their consensus and the file hashes. We also need to match the decisions and run settings to the plan saved beforehand. We keep failed days in the record.

The page has an importer for these validated day bundles. It publishes only date, model/arm, status, valid repetition count, and evidence fingerprints. It does not publish stock lists, Prompts, raw responses, credentials, or machine paths. Without outcome data and a specified execution method, it does not draw return curves.

## What this still cannot prove

Even a complete record of the inputs and model cannot establish when those inputs first became available. The rehearsal cannot serve as an independent out-of-sample test.

For the import and release steps, see [Website maintenance](../showcase.md).

<details>
<summary>Technical source reference</summary>

The originals are retained in the private research archive. These fingerprints identify the versions used for this summary.

| Source file | SHA-256 |
| --- | --- |
| `hotsector-gpt-three-arm-cosplay-20260718.md` | `655e1869a4deddefcc0cc93bf3e1a599f7aa264ab2c8b1bfe7efe69aaccbe19a` |

</details>
