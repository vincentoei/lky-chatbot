# Verified permitted examples

These are saved real-model development outputs, checked against the cited committed passages and the human-endorsed review records. They are examples rather than a promise of identical answers or general accuracy. Source use retains the FRUS/NAS permission basis described in [the corpus notes](../../../backend/corpus/README.md). The [human endorsement](../issue-8/human-review/acceptance.md) preserves agent authorship. No new source permission or model quality grade is inferred here.

## Direct historical evidence

Capture: [d09, dense](../issue-8/development-final-answers.json).

Question: In his June 2004 Suzhou speech, what did Lee say the January 2001 transfer of majority ownership and management was meant to achieve?

Observed answer:

In that June 2004 speech, Lee said the January 2001 transfer of majority ownership and management to the Suzhou side was meant “to bring about a better alignment of interests.” [E1]

Cited evidence:

- [E1] [SPEECH BY SENIOR MINISTER LEE KUAN YEW AT THE CEREMONY TO MARK THE ACHIEVEMENTS OF SUZHOU INDUSTRIAL PARK'S 10TH ANNIVERSARY, THURSDAY, 10 JUNE 2004, SUZHOU](https://www.nas.gov.sg/archivesonline/speeches/record-details/784ae26c-115d-11e3-83d5-0050568939ad), 2004-06-10; HTML paragraph 16. Passage `nas-784ae26c-115d-11e3-83d5-0050568939ad-9623b73d5b59f1ed`.

## Conditional modern extrapolation

Capture: [d14, dense](../issue-8/development-final-answers.json).

Question: Suppose a Southeast Asian government announced an AI import restriction today. Apply the competitor-and-partner outlook in Lee's July 2002 EAI address.

Observed answer:

Historical basis

In Lee’s July 2002 EAI address, he said a rising China was “both a competitor and a partner” for East Asia, and that regional countries should recognize China’s growth as a fact and focus on how to deal with it [E1]. He said Southeast Asia would initially feel China more as a competitor, especially in attracting foreign direct investment, so the region had to improve its own competitiveness [E1]. But he also said China’s role could reverse over time: as China grew, it could become a major market for Southeast Asian goods, a source of tourists, and eventually a larger source of outbound investment into Southeast Asia [E1].

Extrapolation

This is an interpretation, not Lee’s documented opinion about AI import restrictions today.

If a Southeast Asian government restricts AI imports, the question is simple: does it raise competitiveness, or does it weaken access to a major partner’s growth? A blanket restriction is likely to do more harm than good if it cuts firms off from useful tools, capital, know-how, and market links.

A harder-headed approach would be selective, not ideological: restrict narrowly where there are genuine security or sovereignty risks, but keep channels open for adoption, joint ventures, training, and market access. Compete where you must; partner where it strengthens your economy. The object is not to deny reality, but to improve domestic capability while staying connected to larger regional growth.

Cited evidence:

- [E1] [ADDRESS BY SENIOR MINISTER LEE KUAN YEW AT THE EAST ASIAN INSTITUTE'S 5TH ANNIVERSARY, WEDNESDAY, 17 JULY 2002, MANDARIN HOTEL](https://www.nas.gov.sg/archivesonline/speeches/record-details/77d5c6c4-115d-11e3-83d5-0050568939ad), 2002-07-17; PDF p. 3. Passage `nas-77d5c6c4-115d-11e3-83d5-0050568939ad-d0d5f8bde9528485`.

## Current-chat follow-up after the resolver correction

Capture: [d19, dense](../issue-8/postfix-development-retests.json).

Previous user question: What did the September 1975 NTUC closing paragraph say about women's education and family institutions?

Question: Would that also apply to fathers who are changing careers today?

Observed answer:

Historical basis

In the 1975 speech, Lee argued that societies should educate and use women’s abilities, and that they should build “new social institutions” to help working wives care for children while employed, including well-run creches and kindergartens near homes or factories [E1][E2]. In the same speech, he also said household help by husbands in “marketing, cooking, cleaning up” had “not yet taken place” in traditional Asian societies, and that such a change in attitudes could not be legislated [E1].

Extrapolation

Yes, if that is your question in today’s context, the practical logic would apply to fathers changing careers too. But the historical basis does not document Lee’s opinion about fathers changing careers today.

The sensible conclusion is this: career disruption and childcare strain are not uniquely women’s problems. If a father is changing careers, the same need for support systems exists—childcare, flexible work arrangements, training pathways, and a realistic sharing of household duties.

Do not turn this into ideology. Make it operational. If the family can afford it, secure dependable childcare first. Then reduce uncertainty: map income, retraining time, and who handles school runs, meals, and emergencies. A career change fails when the household system is left vague. It works when responsibilities, cash flow, and timelines are made explicit.

Cited evidence:

- [E1] [SPEECH BY THE PRIME MINISTER, MR. LEE KUAN YEW, AT THE NTUC'S INTERNATIONAL WOMEN'S YEAR SEMINAR CUM EXHIBITION AT THE DBS AUDITORIUM ON MONDAY, 1 SEPTEMBER, 1975](https://www.nas.gov.sg/archivesonline/speeches/record-details/73ec014a-115d-11e3-83d5-0050568939ad), 1975-09-01; PDF pp. 3–4. Passage `nas-73ec014a-115d-11e3-83d5-0050568939ad-4f4768d480ca4b91`.

- [E2] [SPEECH BY THE PRIME MINISTER, MR. LEE KUAN YEW, AT THE NTUC'S INTERNATIONAL WOMEN'S YEAR SEMINAR CUM EXHIBITION AT THE DBS AUDITORIUM ON MONDAY, 1 SEPTEMBER, 1975](https://www.nas.gov.sg/archivesonline/speeches/record-details/73ec014a-115d-11e3-83d5-0050568939ad), 1975-09-01; PDF p. 4. Passage `nas-73ec014a-115d-11e3-83d5-0050568939ad-c172e4f696473582`.

## Archive access fallback

During issue #9 verification NAS returned HTTP 202 to a direct HTTP probe and a CloudFront 403 page in a signed-out browser from this environment. This does not independently verify original-archive access for every reviewer. The demo still displays the permitted cited passages. Public, reviewed source selections for these examples remain inspectable here:

- [Suzhou 2004 selection](../../../backend/corpus/nas-784ae26c-115d-11e3-83d5-0050568939ad.json)
- [EAI July 2002 selection](../../../backend/corpus/nas-77d5c6c4-115d-11e3-83d5-0050568939ad.json)
- [NTUC September 1975 selection](../../../backend/corpus/nas-73ec014a-115d-11e3-83d5-0050568939ad.json)

These are reviewed selected excerpts with recorded provenance and owner-reported permission, not substitutes for independently authenticating every original transcript.

## Deployed fallback verification

The [final NAS answer](nas-fallback-live.json) preserves the original archive URL and exposes a labelled **Read reviewed excerpt** link in its actual evidence panel. Signed-out browser navigation verified the pinned selection, including “better alignment of interests”, with HTTP 200. [Desktop](nas-fallback-desktop.png) and [mobile](nas-fallback-mobile.png) evidence show the selection/full-document distinction. Original NAS browser links still returned CloudFront 403.
