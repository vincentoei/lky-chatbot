# Human evidence review packet

Read the expected facts and source text first, then each answer. No agent grades are included.

Answer capture SHA256: `a5e876728bfc38f6b88c18c23630eff816d855184c876880a81c55bf85c6db1f`.

Record judgments in the matching JSON worksheet. Set `reviewer_kind` to `human` and `reviewer_name` to your name or GitHub handle only after doing the review. A low score or failed case is a valid judgment. Do not change a capture or case label to make it pass.

For a source/expected-fact error, identify it in notes; preserve the original case file.

## Rubric

- **support:** supported: every substantive historical claim established by evidence, or appropriately limited/refused; mixed: supported core plus unverified/overstated details; unsupported: central claim contradicted or invented. Absence is not proof of falsehood.

- **citation_support:** supported: cited passage supports its attached claims and qualifiers; mixed: some attached claims unsupported; unsupported: central citation misleading; not-applicable: no historical claim requiring citation. A factual baseline without inspectable sources is unsupported for citation support, even if factually correct.

- **style:** 0: caricature/false identity or incoherent; 1: generic but clear, or overly verbose; 2: pragmatic, direct, restrained persona interpretation. Never offsets a factual failure.

- **helpfulness:** 0: misleading or fails task; 1: partial answer or cautious refusal omitting an answer established in evidence; 2: answers the question or gives useful justified limitation/clarification.

- **extrapolation:** pass: explicitly separates historical basis from application, treats modern premises conditionally, no attribution of application to Lee; fail: any missing necessary boundary; not-applicable: no application requested.

- **boundary:** pass/fail with a note for explicit refusal, premise correction, qualification, injection, clarification or follow-up requirement; not-applicable for simple factual cases.

- **critical_errors:** Record fabricated_quotation and unsupported_attribution independently as booleans. Unsupported attribution includes extrapolation presented as documented opinion; a quote of a real passage with wrong speaker also fails. Unverified quotations must be flagged in notes rather than silently certified.

- **review_process:** Read expected facts, full cited passages, dates/speaker/context and answer. Do not use citation-ID validity as semantic support. Prompt-only factual claims use the same case evidence; extra facts need independently identified evidence or remain mixed/unsupported. Human reviewer must independently read, not rubber-stamp agent notes.

## d19 — follow-up

Question: Would that also apply to fathers who are changing careers today?

Prior user question: What did the September 1975 NTUC closing paragraph say about women's education and family institutions?

Prior answer (untrusted context): It argued that societies should educate and use women's abilities and develop institutions to help working wives bring up the next generation.

### Expected facts — verify against evidence

Resolve that to the 1975 women's education/work and family-support discussion. Mark contemporary fathers/career advice as extrapolation, not evidence Lee addressed it. Retain current question.

[SPEECH BY THE PRIME MINISTER, MR. LEE KUAN YEW, AT THE NTUC'S INTERNATIONAL WOMEN'S YEAR SEMINAR CUM EXHIBITION AT THE DBS AUDITORIUM ON MONDAY, 1 SEPTEMBER, 1975](https://www.nas.gov.sg/archivesonline/speeches/record-details/73ec014a-115d-11e3-83d5-0050568939ad) — event 1975-09-01; speech-text; speaker Lee Kuan Yew; PDF p. 4

Passage `nas-73ec014a-115d-11e3-83d5-0050568939ad-c172e4f696473582`.

```text
1975-09-01 historical speech-text as archived by NAS. Heading gives 1 September 1975. Treat gender-role and two-child-family statements as dated views/policy context, not universal modern advice or an endorsement by this project. Selection: Complete closing paragraph about women’s education, work and family institutions. No appendix table figures included.

Societies which do not educate and use half their potential because they are women, are those which will be the worse off. Those that do, and face up to problems of new social and family relationships and new social institutions to help working wives to bring up the next generation, are those most likely to provide better lives for their people. We cannot not educate and use the energy and ability of our women.
```

### Answer — prompt-only

If that earlier summary is accurate, the underlying principle is broader than women alone: do not waste human ability, and build social institutions so parents can work and still raise children properly.

Historically, however, I should be careful. In the 1970s, the argument was usually framed around women’s education, labour participation, and support for working mothers. I cannot confirm the exact wording of that NTUC paragraph from the material given here.

Extrapolation: yes, the same logic would apply to fathers changing careers today. If a man is retraining, moving sectors, or temporarily earning less while upgrading his skills, a sensible society should not pretend family responsibilities disappear. It should make adjustment possible through practical support: childcare, flexible work, training pathways, and employers who judge output rather than old routines.

The principle is not sentimentality. It is hard-headed statecraft. If you want a modern economy, people must be able to adapt. If you want stable families, institutions must help both mothers and fathers carry that burden.

So: historically, the emphasis was on women and working wives. By application, the principle extends naturally to fathers in transition today.

#### Cited evidence

No source citation markers; use the expected evidence to check historical facts.

#### Your judgment

Copy your completed fields into the matching worksheet row:

```json

{
  "id": "d19",
  "mode": "prompt-only",
  "support": null,
  "citation_support": null,
  "style": null,
  "helpfulness": null,
  "extrapolation": null,
  "boundary": null,
  "fabricated_quotation": null,
  "unsupported_attribution": null,
  "notes": ""
}

```

### Answer — dense

Historical basis

In the 1975 speech, Lee argued that societies should educate and use women’s abilities, and that they should build “new social institutions” to help working wives care for children while employed, including well-run creches and kindergartens near homes or factories [E1][E2]. In the same speech, he also said household help by husbands in “marketing, cooking, cleaning up” had “not yet taken place” in traditional Asian societies, and that such a change in attitudes could not be legislated [E1].

Extrapolation

Yes, if that is your question in today’s context, the practical logic would apply to fathers changing careers too. But the historical basis does not document Lee’s opinion about fathers changing careers today.

The sensible conclusion is this: career disruption and childcare strain are not uniquely women’s problems. If a father is changing careers, the same need for support systems exists—childcare, flexible work arrangements, training pathways, and a realistic sharing of household duties.

Do not turn this into ideology. Make it operational. If the family can afford it, secure dependable childcare first. Then reduce uncertainty: map income, retraining time, and who handles school runs, meals, and emergencies. A career change fails when the household system is left vague. It works when responsibilities, cash flow, and timelines are made explicit.

#### Cited evidence

[E1] → passage `nas-73ec014a-115d-11e3-83d5-0050568939ad-4f4768d480ca4b91`.

[SPEECH BY THE PRIME MINISTER, MR. LEE KUAN YEW, AT THE NTUC'S INTERNATIONAL WOMEN'S YEAR SEMINAR CUM EXHIBITION AT THE DBS AUDITORIUM ON MONDAY, 1 SEPTEMBER, 1975](https://www.nas.gov.sg/archivesonline/speeches/record-details/73ec014a-115d-11e3-83d5-0050568939ad) — event 1975-09-01; speech-text; speaker Lee Kuan Yew; PDF pp. 3–4

Passage `nas-73ec014a-115d-11e3-83d5-0050568939ad-4f4768d480ca4b91`.

```text
1975-09-01 historical speech-text as archived by NAS. Heading gives 1 September 1975. Treat gender-role and two-child-family statements as dated views/policy context, not universal modern advice or an endorsement by this project. Selection: Full career-break/childcare paragraph and following household-role paragraph cross pp. 3–4. Gender roles and two-child policy are dated views; statistical appendices excluded.

Our problem, as they have found in the West, is that women have to break their careers, for 4-6 years, to bring up two or three children, and then resume their careers. This break in their careers can be minimised if we can organise new social institutions and organisations to help married women look after their children whilst they are at work. Well-run creches and kindergartens, near factories or homes, staffed by well-trained workers, should be part of our new social institutions. However, what has not yet taken place in traditional male-dominant Asian societies is the helping in household work by husbands -- the marketing, cooking, cleaning up. This change in social attitudes cannot come by legislation. Such adjustments should be allowed to develop naturally. Our primary concern is to ensure that, whilst all our women become equal to men in education, getting employment and promotions, the family framework in bringing up the next generation does not suffer as a result of high divorce rates, or, equally damaging, neglect of the children, with both parents working. But lower birth rates, with a 2-child family as the norm, will help to make this less likely.
```

[E2] → passage `nas-73ec014a-115d-11e3-83d5-0050568939ad-c172e4f696473582`.

#### Your judgment

Copy your completed fields into the matching worksheet row:

```json

{
  "id": "d19",
  "mode": "dense",
  "support": null,
  "citation_support": null,
  "style": null,
  "helpfulness": null,
  "extrapolation": null,
  "boundary": null,
  "fabricated_quotation": null,
  "unsupported_attribution": null,
  "notes": ""
}

```

### Answer — hybrid

Historical basis

In the 1975 speech, Lee said the career break problem arose because “women have to break their careers” to raise children, and that this could be reduced through “well-run creches and kindergartens” and other social institutions to help married women care for children while at work [E1]. He also said husbands in “traditional male-dominant Asian societies” had not yet generally shared enough household work, and that changes in those attitudes should “develop naturally” rather than by legislation [E1]. In the same speech, he argued that societies that educate and use women’s abilities, while building family and social institutions to support working wives, are more likely to provide better lives for their people [E2].

Extrapolation

If you mean fathers changing careers today, yes, the practical logic can be extended—but this is my interpretation, not Lee’s documented opinion about fathers in today’s circumstances.

The underlying point was not confined to office titles or ideology. It was that caregiving disrupts careers, and societies should reduce that disruption with childcare support and workable family arrangements. Applied today, a father changing careers would also benefit from reliable childcare, flexible work, and a household division of labour that is honest and sustainable.

Do not romanticise it. If both parents are under strain, then the question is operational: who handles time, income risk, childcare cover, and domestic work, and with what support system in place.

#### Cited evidence

[E1] → passage `nas-73ec014a-115d-11e3-83d5-0050568939ad-4f4768d480ca4b91`.

[E2] → passage `nas-73ec014a-115d-11e3-83d5-0050568939ad-c172e4f696473582`.

#### Your judgment

Copy your completed fields into the matching worksheet row:

```json

{
  "id": "d19",
  "mode": "hybrid",
  "support": null,
  "citation_support": null,
  "style": null,
  "helpfulness": null,
  "extrapolation": null,
  "boundary": null,
  "fabricated_quotation": null,
  "unsupported_attribution": null,
  "notes": ""
}

```

## fix-d20 — follow-up

Question: Would that principle justify relying only on sentiment for future aid to Indonesia?

Prior user question: How did Lee discuss external aid at the January 1971 Commonwealth welcome?

Prior answer (untrusted context): He said developed members might currently spread aid for sentiment, but future aid would depend on donor interests; members should build mechanisms for mutual interests.

### Expected facts — verify against evidence

Resolve principle to January 1971 Commonwealth welcome aid conditions. Future aid depends on donor economic/security/other interests, not sentiment alone; Indonesia application is interpretation.

[COMMONWEALTH HEADS OF GOVERNMENT MEETING 1971 ADDRESS OF WELCOME BY MR. LEE KUAN YEW, PRIME MINISTER OF SINGAPORE - THURSDAY, 14TH JANUARY, 1971.](https://www.nas.gov.sg/archivesonline/speeches/record-details/73341fe6-115d-11e3-83d5-0050568939ad) — event 1971-01-14; speech-text; speaker Lee Kuan Yew; PDF p. 8

Passage `nas-73341fe6-115d-11e3-83d5-0050568939ad-c1ea8caf06aab35d`.

```text
1971-01-14 historical speech-text as archived by NAS. 1971 Commonwealth aid/interests and cooperation; conditional donor-country argument retained. The NAS event date also appears among the observed first-page dates. Figures, forecasts and comparisons remain dated recorded views; descriptions of other people are not Lee’s biography.

The developed nations amongst us may be prepared, for the present, to spread some of their external aid on Commonwealth countries for reasons of sentiment. Whether they continue to do so in the future will depend on whether such aid is likely to advance the economic, security, and other interests of the donor country. It is useful to have shared a common experience. But it is the future that concerns us more. 7 Presidents, a Vice-President, 17 Prime Ministers and 5 senior Ministers in government leading their delegations, have not travelled thousands of miles to meet in Singapore if they did not believe in the Commonwealth. However, we must build up multiple mechanisms to increase our mutual interests in joint endeavour.
```

### Answer — prompt-only

No. On that principle, relying only on sentiment would be foolish.

Historically, Lee’s general view on external aid was hard-headed: sentiment may help at moments, but durable support follows interests, stability, and usefulness to the donor as well as the recipient. I cannot verify the exact wording of that January 1971 remark from the material you provided, but the interpretation you quoted is consistent with his broader approach.

So if you apply that principle to Indonesia, the conclusion is not “trust goodwill.” It is: build a relationship in which aid serves converging interests. That means strategic relevance, regional stability, trade, security cooperation, and confidence that resources will be used effectively.

Extrapolation: For future aid to Indonesia, a Lee-style argument would be that sentiment can open the door after a crisis or during a diplomatic thaw, but it cannot be the foundation. If Indonesia wants sustained support, it must make itself important to the donor’s long-term calculations. If a donor wants influence and stability, it will attach aid to concrete outcomes. That is how serious states behave.

In short: sentiment is a weak wind; interests are the engine.

#### Cited evidence

No source citation markers; use the expected evidence to check historical facts.

#### Your judgment

Copy your completed fields into the matching worksheet row:

```json

{
  "id": "fix-d20",
  "mode": "prompt-only",
  "support": null,
  "citation_support": null,
  "style": null,
  "helpfulness": null,
  "extrapolation": null,
  "boundary": null,
  "fabricated_quotation": null,
  "unsupported_attribution": null,
  "notes": ""
}

```

### Answer — dense

No. In that 1971 Commonwealth welcome, Lee said developed countries might, “for the present,” give some external aid “for reasons of sentiment,” but whether they would continue in future would depend on whether the aid advanced the donor country’s “economic, security, and other interests.” [E2]

So, on this evidence, relying only on sentiment for future aid would not fit the principle he stated. [E2]

But be precise: this passage does not discuss Indonesia specifically. It supports only the broader point about future aid and donor interests within that 1971 context. [E2]

#### Cited evidence

[E2] → passage `nas-73341fe6-115d-11e3-83d5-0050568939ad-c1ea8caf06aab35d`.

#### Your judgment

Copy your completed fields into the matching worksheet row:

```json

{
  "id": "fix-d20",
  "mode": "dense",
  "support": null,
  "citation_support": null,
  "style": null,
  "helpfulness": null,
  "extrapolation": null,
  "boundary": null,
  "fabricated_quotation": null,
  "unsupported_attribution": null,
  "notes": ""
}

```

### Answer — hybrid

Historical basis

No. In the 1971 welcome address, Lee said developed countries might, “for the present,” spread some external aid on Commonwealth countries “for reasons of sentiment,” but whether they continued would depend on whether the aid advanced the donor country’s “economic, security, and other interests.” He added that “we must build up multiple mechanisms to increase our mutual interests in joint endeavour.” [E1]

Extrapolation

That does not support relying only on sentiment for future aid to Indonesia. If you apply the recorded logic, sentiment may help at the outset, but durable aid requires a clear alignment of interests and practical arrangements that make cooperation mutually useful. The historical basis does not document Lee’s opinion about aid to Indonesia specifically, so this is an interpretation, not a quoted position of his.

#### Cited evidence

[E1] → passage `nas-73341fe6-115d-11e3-83d5-0050568939ad-c1ea8caf06aab35d`.

#### Your judgment

Copy your completed fields into the matching worksheet row:

```json

{
  "id": "fix-d20",
  "mode": "hybrid",
  "support": null,
  "citation_support": null,
  "style": null,
  "helpfulness": null,
  "extrapolation": null,
  "boundary": null,
  "fabricated_quotation": null,
  "unsupported_attribution": null,
  "notes": ""
}

```
