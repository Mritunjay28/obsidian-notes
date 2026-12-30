---
share: true
---

# Financial Risk Engine

[[07 Projects/02 Projects|All projects]] · [[07 Projects/07 Practical interview exercises|Whiteboard exercises]] · [GitHub snapshot](https://github.com/Mritunjay28/iiit-bhubaneswar-mritunjay-senapati-hackathon/tree/cc3d543eec7938baefebd661e67442f7af55a1f7)

**Headline → sentiment and event type → impact score → scenario → portfolio change**

[[#Basic interview questions|20 basic questions]] · [[#Detailed follow-up questions|Detailed follow-ups]]

## Basic interview questions

Start here. Answer each question in two or three sentences, then open the answer. For questions about your contribution, use a real example from your work. The follow-up links are optional.

### Project overview

- [ ] **01** What problem does your project solve? ^basicr01

> [!answer]- Short answer
> It helps an analyst quickly see which financial headlines might deserve attention. The system reads a headline, gives it an impact score and can show what a related market change would do to a sample portfolio.
>
> [[#^r01|Follow-up · R01]]

- [ ] **02** Can you explain it with a simple example? ^basicr02

> [!answer]- Short answer
> Suppose a headline says a company’s credit rating was downgraded. The system can classify it as a credit event. If the score is high enough, it applies a preset credit scenario and shows which holdings would gain or lose value.
>
> [[#^r02|Follow-up · R02]]

- [ ] **03** What did you personally contribute during the hackathon? ^basicr03

> [!answer]- How to frame your answer
> Name the component you actually owned and the part your teammates handled. Give one concrete example of data entering your component, a decision you made and what came out. Be specific about who built the model integration and who wrote the calculation logic.
>
> [[#^r05|Follow-up · R05]]

- [ ] **04** What technologies did you use and why? ^basicr04

> [!answer]- Short answer
> React displays the dashboard. Spring Boot runs the main workflow and portfolio calculations. Python with FastAPI handles text analysis. PostgreSQL stores the data, and Docker Compose starts the services together.
>
> [[#^r65|Follow-up · R65]]

### AI and text analysis

- [ ] **05** What is NLP? Where did you use it? ^basicr05

> [!answer]- Short answer
> Natural language processing helps software work with human language. Here the system takes text from a financial headline or post and produces structured information such as sentiment and event type.
>
> [[#^r07|Follow-up · R07]]

- [ ] **06** What is FinBERT? Did you train it yourself? ^basicr06

> [!answer]- Short answer
> FinBERT is a pretrained language model for financial text. This project uses it to estimate positive, negative and neutral sentiment. The reviewed project uses an existing model and contains no training step.
>
> [[#^r09|Follow-up · R09]]

- [ ] **07** What is the difference between sentiment and event type? ^basicr07

> [!answer]- Short answer
> Sentiment describes the tone of a headline. Event type describes what happened. A report of falling profits can sound negative and belong to the earnings category. Those are separate outputs.
>
> [[#^r08|Follow-up · R08]]

- [ ] **08** How do you identify the type of financial event? ^basicr08

> [!answer]- Short answer
> The Python classifier checks for keywords and phrases in seven categories. A phrase such as “central bank” gives points to the macroeconomic category. The category with the most points wins. FinBERT handles sentiment separately.
>
> [[#^r12|Follow-up · R12]]

- [ ] **09** How do you calculate the impact score? ^basicr09

> [!answer]- Short answer
> The score combines how strong the sentiment is, the severity assigned to the event type and the weight assigned to the source. Their weights are 35%, 35% and 30%. The code also adjusts for classification confidence and returns a number from 1 to 10.
>
> [[#^r18|Follow-up · R18]]

- [ ] **10** Why did you choose 7 as the cutoff? ^basicr10

> [!answer]- Short answer
> Seven is a configurable starting point for the prototype. It keeps lower-scoring stories from triggering every time. To justify that number, I would compare several cutoffs on labeled headlines and count important stories missed and unnecessary alerts.
>
> [[#^r20|Follow-up · R20]]

### Portfolio and stress testing

- [ ] **11** What is a portfolio? Did you use real money? ^basicr11

> [!answer]- Short answer
> A portfolio is a collection of holdings. This demo uses 15 synthetic holdings across bonds, loans, equities and derivatives. Their example values add up to $585 million. No real funds are managed by the project.
>
> [[#^r36|Follow-up · R36]]

- [ ] **12** What is a stress test? Can you explain it without a formula? ^basicr12

> [!answer]- Short answer
> It asks a “what if” question. For example, what would happen to these holdings if share prices fell and interest rates rose? The engine applies the chosen scenario and compares the portfolio before and after.
>
> [[#^r37|Follow-up · R37]]

- [ ] **13** What happens when a headline scores exactly 7? ^basicr13

> [!answer]- Short answer
> At the default cutoff, an ordinary news signal qualifies because the check includes seven. Spring saves the signal and attempts the stress test. Signals labeled SYSTEM are excluded. A qualifying score alone does not prove that calculation finished.
>
> [[#^r21|Follow-up · R21]]

- [ ] **14** What is P&L? How do you calculate it? ^basicr14

> [!answer]- Short answer
> P&L means profit and loss. Subtract the starting value from the value after the shock. If a holding falls from 100 to 92, its P&L is −8. Adding the changes across holdings gives the portfolio’s total change.
>
> [[#^r42|Follow-up · R42]]

- [ ] **15** Does your project predict how much money someone will lose tomorrow? ^basicr15

> [!answer]- Short answer
> It shows what would happen under the assumptions in a selected scenario. The figures depend on preset shocks and simplified formulas. The risk estimates would need separate testing against real outcomes before anyone could rely on them as forecasts.
>
> [[#^r43|Follow-up · R43]]

### Spring Boot, APIs and database

- [ ] **16** Why use both Java and Python? ^basicr16

> [!answer]- Short answer
> Python provides the libraries used to load the sentiment model. Java handles the API, database work and stress calculations. The two parts can be developed separately, although the extra network call can add delays or fail.
>
> [[#^r04|Follow-up · R04]]

- [ ] **17** How does Spring Boot communicate with FastAPI? ^basicr17

> [!answer]- Short answer
> Spring uses WebClient to send an HTTP POST to `/analyze` with the text and source. FastAPI returns JSON containing the sentiment, event type and score. Java reads the response into a DTO and decides what to do next.
>
> [[#^r32|Follow-up · R32]]

- [ ] **18** What data do you store in PostgreSQL? ^basicr18

> [!answer]- Short answer
> The database stores the holdings, the analyzed headlines, a summary of each stress test and results for individual holdings. This lets the dashboard open a previous run and show what changed.
>
> [[#^r47|Follow-up · R47]]

### Failures and testing

- [ ] **19** What happens if the AI service stops working? ^basicr19

> [!answer]- Short answer
> If FinBERT cannot run, Python can use a list of financial words to estimate sentiment. If Python itself is unreachable, Java has a separate rule-based fallback. I would show which method produced each result because the scores can differ.
>
> [[#^r23|Follow-up · R23]]

- [ ] **20** How would you check whether your project works correctly? ^basicr20

> [!answer]- Short answer
> First use fixed inputs with known scores of 6 and 7 to check the trigger. Then calculate one holding by hand and compare it with the saved result. To test the model’s quality, compare predictions with headlines labeled by people.
>
> [[#^r71|Follow-up · R71]]

[[#Basic interview questions|Repeat the basics]] · [[07 Projects/02 Projects|Choose another project]]

## Detailed follow-up questions


Explain which decisions use a model, which use rules, and which results an analyst could reproduce from the saved records. All numerical examples describe this synthetic prototype.

73 follow-ups · 25 marked ★ for deeper revision. Say your answer aloud, then open the fold. Tick only after you can explain the trade-off and a test. Changes suggested with *would*, *add* or *proposed* are design exercises.

- [[#Pitch and architecture| > Pitch and architecture]] · R01–R06
- [[#Python, FinBERT and classification| > Python, FinBERT and classification]] · R07–R17
- [[#Impact score, triggers and fallbacks| > Impact score, triggers and fallbacks]] · R18–R27
- [[#Java, Spring Boot and API design| > Java, Spring Boot and API design]] · R28–R35
- [[#Portfolio math and model limits| > Portfolio math and model limits]] · R36–R46
- [[#PostgreSQL, JPA and transaction boundaries| > PostgreSQL, JPA and transaction boundaries]] · R47–R57
- [[#React and service integration| > React and service integration]] · R58–R64
- [[#Docker, security, testing and operations| > Docker, security, testing and operations]] · R65–R73

## Pitch and architecture

The hackathon slides explain the architecture and the example result. Use the actual call graph to explain the words on the résumé.

**Code** · [RiskSignalController.java](https://github.com/Mritunjay28/iiit-bhubaneswar-mritunjay-senapati-hackathon/blob/cc3d543eec7938baefebd661e67442f7af55a1f7/src/backend/src/main/java/com/hackathon/riskengine/controller/RiskSignalController.java) · [StressTestController.java](https://github.com/Mritunjay28/iiit-bhubaneswar-mritunjay-senapati-hackathon/blob/cc3d543eec7938baefebd661e67442f7af55a1f7/src/backend/src/main/java/com/hackathon/riskengine/controller/StressTestController.java) · [NlpServiceClient.java](https://github.com/Mritunjay28/iiit-bhubaneswar-mritunjay-senapati-hackathon/blob/cc3d543eec7938baefebd661e67442f7af55a1f7/src/backend/src/main/java/com/hackathon/riskengine/service/NlpServiceClient.java) · [RiskOrchestrationService.java](https://github.com/Mritunjay28/iiit-bhubaneswar-mritunjay-senapati-hackathon/blob/cc3d543eec7938baefebd661e67442f7af55a1f7/src/backend/src/main/java/com/hackathon/riskengine/service/RiskOrchestrationService.java) · [StressTestEngineService.java](https://github.com/Mritunjay28/iiit-bhubaneswar-mritunjay-senapati-hackathon/blob/cc3d543eec7938baefebd661e67442f7af55a1f7/src/backend/src/main/java/com/hackathon/riskengine/service/StressTestEngineService.java) · [docker-compose.yml](https://github.com/Mritunjay28/iiit-bhubaneswar-mritunjay-senapati-hackathon/blob/cc3d543eec7938baefebd661e67442f7af55a1f7/docker-compose.yml)

- [ ] **R01 ★** Give a 45-second demo explanation without jargon. ^r01

> [!answer]- Compare your answer
> The prototype takes a financial headline and asks two separate questions. How positive or negative is it, and what kind of event does it describe? A scoring rule decides whether to run a preset shock against 15 synthetic holdings. The dashboard shows total change, which assets drove it and the saved analysis. The goal is faster triage for an analyst. It does not predict tomorrow's market.

- [ ] **R02 ★** Trace one headline through all four services. ^r02

> [!answer]- Compare your answer
> React submits POST `/api/signals/ingest`. RiskSignalController calls ingestAndEvaluate. NlpServiceClient calls FastAPI `/analyze`. Python returns sentiment, event type, entities and impact. Java saves a RiskSignal in PostgreSQL and conditionally runs executeStressTest. The response can include the signal and result. The UI also reads history through separate GETs.

- [ ] **R03 ★** What is event-driven here? Where is the message broker? ^r03

> [!answer]- Compare your answer
> A high-scoring input conditionally triggers work. The implementation calls the scorer and stress service synchronously in the ingestion flow and blocks on HTTP. There is no broker in the four-service Compose deployment. I would call this event-triggered synchronous orchestration. A queue would change delivery and completion semantics.

- [ ] **R04** Why split Python and Java? Why not one service? ^r04

> [!answer]- Compare your answer
> Python isolates model libraries and inference dependencies. Spring owns the public workflow, persistence and scenario calculations. This introduces HTTP latency, schema coordination and a second failure domain. For a smaller demo, a single Python service could simplify operations. Separate scaling matters only once measurement justifies it.

- [ ] **R05** Which parts did you personally build during the hackathon? ^r05

> [!answer]- Compare your answer
> Choose one verified change from your own commits. Explain what the team agreed on, your inputs and outputs, a disagreement or failed edge case and how you verified the result. Separate pretrained models, synthetic data, team work and your changes. Do not infer authorship from the repository name.

- [ ] **R06** What would you show a skeptical judge in two minutes? ^r06

> [!answer]- Compare your answer
> Use one low-impact and one high-impact example with the scorer mode visible. Open the saved result, reconcile one holding, and show a manual override. Label live, sample and synthetic inputs. State the unmeasured areas such as calibration, tail latency and behavior on unseen headlines.


## Python, FinBERT and classification

Presentation pages 2–4 describe the components. The distinctions between the model, keyword rules and fallback paths are the core interview material.

**Code** · [main.py](https://github.com/Mritunjay28/iiit-bhubaneswar-mritunjay-senapati-hackathon/blob/cc3d543eec7938baefebd661e67442f7af55a1f7/src/nlp-service/app/main.py) · [schemas.py](https://github.com/Mritunjay28/iiit-bhubaneswar-mritunjay-senapati-hackathon/blob/cc3d543eec7938baefebd661e67442f7af55a1f7/src/nlp-service/app/models/schemas.py) · [classifier.py](https://github.com/Mritunjay28/iiit-bhubaneswar-mritunjay-senapati-hackathon/blob/cc3d543eec7938baefebd661e67442f7af55a1f7/src/nlp-service/app/nlp/classifier.py) · [sentiment.py](https://github.com/Mritunjay28/iiit-bhubaneswar-mritunjay-senapati-hackathon/blob/cc3d543eec7938baefebd661e67442f7af55a1f7/src/nlp-service/app/nlp/sentiment.py) · [analysis.py](https://github.com/Mritunjay28/iiit-bhubaneswar-mritunjay-senapati-hackathon/blob/cc3d543eec7938baefebd661e67442f7af55a1f7/src/nlp-service/app/routers/analysis.py) · [test_nlp.py](https://github.com/Mritunjay28/iiit-bhubaneswar-mritunjay-senapati-hackathon/blob/cc3d543eec7938baefebd661e67442f7af55a1f7/src/nlp-service/test_nlp.py)

- [ ] **R07 ★** Did you train a seven-class model? ^r07

> [!answer]- Compare your answer
> The model path loads pretrained ProsusAI/finbert for financial sentiment. A separate deterministic EventClassifier scores seven keyword categories. ImpactCalculator combines explicit features. I see no project training loop here. Measuring the value of a fine-tuned classifier would require labeled event data and held-out evaluation.

- [ ] **R08** What does a sentiment of −0.6 mean? ^r08

> [!answer]- Compare your answer
> For the model branch, probabilities 0.10 positive, 0.70 negative and 0.20 neutral give 0.10 − 0.70 = −0.60. The label comes from the largest probability. A near-zero net score could mean neutral or balanced opposing probabilities. Preserve the distribution to tell those cases apart.

- [ ] **R09** Why a financial model instead of general sentiment or an LLM? ^r09

> [!answer]- Compare your answer
> Domain words can carry unusual meanings, and a fixed classifier produces a compact distribution. The cost is startup, inference and possible mismatch with short informal posts. Compare with the existing lexicon and a general baseline on identical labeled examples. A larger generator would need a reason to justify its cost and output variability.

- [ ] **R10** What happens between a sentence and three model scores? ^r10

> [!answer]- Compare your answer
> A tokenizer converts text into token IDs with an attention mask. A transformer builds context-sensitive representations and a classification head produces label scores. The pipeline supplies a distribution. The application reads named labels, computes the difference and takes the dominant label. Validate label names when changing the checkpoint.

- [ ] **R11 ★** Is the input truncated to 512 characters or 512 tokens? ^r11

> [!answer]- Compare your answer
> Both limits appear. The analyzer slices text to the first 512 characters before calling a pipeline configured for truncation with max_length 512 tokens. The classifier sees the request text, so the two stages can see different evidence. Put a reversal after character 512 to demonstrate the issue and compare chunk aggregation.

- [ ] **R12 ★** Explain how a category wins using a worked example. ^r12

> [!answer]- Compare your answer
> The seven labels cover geopolitical, macroeconomic, credit, merger and acquisition, product launch, regulatory and earnings events. Whole-word single terms earn 1 per hit and multiword phrases earn 2.5. In “central bank signals default”, central bank contributes 2.5 to macro and default contributes 1 to credit. Macro wins.

- [ ] **R13** Is confidence the probability that the category is correct? ^r13

> [!answer]- Compare your answer
> For positive matches it computes 0.5 + 0.5 × best score / total score, bounded to 0.60–0.98. With 2.5 versus 1 it gives about 0.8571. A lone weak hit can reach 0.98. Compare empirical correctness in confidence bands before describing it as calibrated.

- [ ] **R14** What about ties, no keywords, overlapping phrases and negation? ^r14

> [!answer]- Compare your answer
> With no match it returns MACROECONOMIC at 0.5. A tie follows the first maximum encountered. Multiple overlapping patterns can add weight twice. “No default expected” can still match default. Add contrastive tests, an explicit unknown category and separate handling of multi-event inputs.

- [ ] **R15** How are companies extracted? Which entity is kept? ^r15

> [!answer]- Compare your answer
> The Python rules combine a known ticker set, dollar-prefixed tickers and alias matching into a sorted deduplicated collection. An explicit entity can be supplied. Java preserves that override or uses the first extracted value. Alphabetical order is weak evidence of importance. Preserve all mentions with spans and confidence if entity-specific exposure matters.

- [ ] **R16** How would you evaluate without leaking near-duplicates? ^r16

> [!answer]- Compare your answer
> Label sentiment, event type and escalation decisions separately. Group syndicated stories by event and split chronologically. Compare macro-F1 and per-class confusion, high-impact precision and recall, and mode-specific latency. On 8 true alerts, 2 false alerts and 4 missed events, precision is 80% and recall is 66.7%. These are illustrative counts.

- [ ] **R17** Does `async def` make inference nonblocking? ^r17

> [!answer]- Compare your answer
> The async route calls synchronous analysis directly. CPU work or blocking fetches can occupy the event-loop thread. Use a bounded inference worker, measure batch size and queue delay, and account for a model copy per process. A Python batch helper exists, but the analyze/batch route loops over individual analyses.


## Impact score, triggers and fallbacks

The slides show 35%, 35%, 30% and a threshold. Be able to calculate the result and name the exceptions.

**Code** · [config.py](https://github.com/Mritunjay28/iiit-bhubaneswar-mritunjay-senapati-hackathon/blob/cc3d543eec7938baefebd661e67442f7af55a1f7/src/nlp-service/app/config.py) · [gdelt.py](https://github.com/Mritunjay28/iiit-bhubaneswar-mritunjay-senapati-hackathon/blob/cc3d543eec7938baefebd661e67442f7af55a1f7/src/nlp-service/app/nlp/gdelt.py) · [impact.py](https://github.com/Mritunjay28/iiit-bhubaneswar-mritunjay-senapati-hackathon/blob/cc3d543eec7938baefebd661e67442f7af55a1f7/src/nlp-service/app/nlp/impact.py) · [sentiment.py](https://github.com/Mritunjay28/iiit-bhubaneswar-mritunjay-senapati-hackathon/blob/cc3d543eec7938baefebd661e67442f7af55a1f7/src/nlp-service/app/nlp/sentiment.py) · [tweet_loader.py](https://github.com/Mritunjay28/iiit-bhubaneswar-mritunjay-senapati-hackathon/blob/cc3d543eec7938baefebd661e67442f7af55a1f7/src/nlp-service/app/nlp/tweet_loader.py) · [NlpServiceClient.java](https://github.com/Mritunjay28/iiit-bhubaneswar-mritunjay-senapati-hackathon/blob/cc3d543eec7938baefebd661e67442f7af55a1f7/src/backend/src/main/java/com/hackathon/riskengine/service/NlpServiceClient.java) · [RiskOrchestrationService.java](https://github.com/Mritunjay28/iiit-bhubaneswar-mritunjay-senapati-hackathon/blob/cc3d543eec7938baefebd661e67442f7af55a1f7/src/backend/src/main/java/com/hackathon/riskengine/service/RiskOrchestrationService.java)

- [ ] **R18 ★** Compute impact for sentiment −0.8, CREDIT_EVENT, NEWS and confidence 0.8. ^r18

> [!answer]- Compare your answer
> Python takes absolute sentiment, severity 0.85 and source weight 1.0. The base is 10 × (0.35 × 0.8 + 0.35 × 0.85 + 0.30 × 1) = 8.775. The confidence factor is 0.85 + 0.15 × 0.8 = 0.97. The product 8.51175 rounds to 9, bounded to 1–10. A normal NEWS signal qualifies at the default threshold.

- [ ] **R19 ★** What if sentiment changes from −0.8 to +0.8? ^r19

> [!answer]- Compare your answer
> Magnitude is unchanged. With identical event, confidence and source the score stays 9. The event type selects the preset shock. Neither the sentiment sign nor a higher impact automatically scales that shock. A positive headline could therefore lead to an adverse scenario. Frame this as a sensitivity exercise and evaluate directional variants separately.

- [ ] **R20** Why those weights and why seven? ^r20

> [!answer]- Compare your answer
> These are prototype parameters. Choose a labeled escalation set, price the cost of missed events against analyst workload, sweep the threshold, compare source groups and validate on later events. Record the chosen configuration and changes. A high score is a prioritization signal, not a loss probability.

- [ ] **R21 ★** What happens at 6, 7 and 8 for NEWS and SYSTEM? ^r21

> [!answer]- Compare your answer
> Spring applies impact at least the configured threshold and excludes SYSTEM case-insensitively. At seven, NEWS 6 skips while 7 and 8 qualify. SYSTEM skips all three. A blank source becomes CUSTOM. Java makes this decision independently of Python's stress_test_suggested field. Verify configuration drift explicitly.

- [ ] **R22** Why can a source label change the result? ^r22

> [!answer]- Compare your answer
> Python weights NEWS and GDELT at 1.0, CUSTOM at 0.8, TWITTER at 0.7 and unrecognized labels at 0.75. The UI helper defaults to MANUAL. Java also uses source for the SYSTEM exception. Resolve trusted provenance from the ingestion channel and reserve internal labels for server-generated records.

- [ ] **R23 ★** Name three ways a plausible result could appear without live FinBERT analysis. ^r23

> [!answer]- Compare your answer
> Python can fall back to a weighted financial lexicon on load or inference failure. Java can supply its own local rules if the NLP call fails or returns no result. The seeder creates historical signals with Java fallback directly. Separately, GDELT or tweet ingestion may use sample inputs. Record both data origin and scoring mode.

- [ ] **R24** Will Python and Java fallback produce the same impact? ^r24

> [!answer]- Compare your answer
> No equivalence is guaranteed. Python's lexical mode scores weighted tokens, then its classifier and confidence modifier apply. Java counts matching terms, uses ordered category checks, simpler source weights and no confidence multiplier in the impact calculation. Its fallback DTO sets confidence to 0.85. Compare exact cases around the threshold.

- [ ] **R25** What if the Python response contains an unknown event or missing impact? ^r25

> [!answer]- Compare your answer
> The orchestrator catches event conversion failure and substitutes MACROECONOMIC. A missing boxed impact can fail on unboxing. Distinguish an upstream contract error from a real macro event. Validate required fields, score ranges and known labels before persistence and decide when to quarantine an input.

- [ ] **R26 ★** Why could ten fetched headlines lead to eleven Java-to-Python calls? ^r26

> [!answer]- Compare your answer
> The fetch endpoint returns analyzed records. ingestGdeltNews then loops over them and calls ingestAndEvaluate, which calls analyzeText again for each. With ten successful records that is one fetch and ten further analyses. Tweet ingestion has a similar pattern. Split scoring from persistence and reuse validated analysis results.

- [ ] **R27** What does “live data” mean here? ^r27

> [!answer]- Compare your answer
> GDELT fetches articles and can fall back to sample news. TweetLoader reads a CSV and can synthesize examples. A CSV upload is different from a live social stream. Tag each record with origin, provider ID, capture time, scorer and whether any fallback ran. Exclude sample records from live KPIs.


## Java, Spring Boot and API design

Connect [[01 OOPs/20 Streams|Streams]], [[05 SpringBoot/01 My Learning SpringBoot/01 Phase 1 Introduction And Spring MVC/08 Exception Handling|Spring MVC exception handling]] and [[SOLID for bookings and payments|SOLID for bookings and payments]] to implementation choices.

**Code** · [RiskSignalController.java](https://github.com/Mritunjay28/iiit-bhubaneswar-mritunjay-senapati-hackathon/blob/cc3d543eec7938baefebd661e67442f7af55a1f7/src/backend/src/main/java/com/hackathon/riskengine/controller/RiskSignalController.java) · [StressTestController.java](https://github.com/Mritunjay28/iiit-bhubaneswar-mritunjay-senapati-hackathon/blob/cc3d543eec7938baefebd661e67442f7af55a1f7/src/backend/src/main/java/com/hackathon/riskengine/controller/StressTestController.java) · [AnalysisResponseDto.java](https://github.com/Mritunjay28/iiit-bhubaneswar-mritunjay-senapati-hackathon/blob/cc3d543eec7938baefebd661e67442f7af55a1f7/src/backend/src/main/java/com/hackathon/riskengine/dto/AnalysisResponseDto.java) · [GlobalExceptionHandler.java](https://github.com/Mritunjay28/iiit-bhubaneswar-mritunjay-senapati-hackathon/blob/cc3d543eec7938baefebd661e67442f7af55a1f7/src/backend/src/main/java/com/hackathon/riskengine/exception/GlobalExceptionHandler.java) · [PortfolioService.java](https://github.com/Mritunjay28/iiit-bhubaneswar-mritunjay-senapati-hackathon/blob/cc3d543eec7938baefebd661e67442f7af55a1f7/src/backend/src/main/java/com/hackathon/riskengine/service/PortfolioService.java) · [RiskOrchestrationService.java](https://github.com/Mritunjay28/iiit-bhubaneswar-mritunjay-senapati-hackathon/blob/cc3d543eec7938baefebd661e67442f7af55a1f7/src/backend/src/main/java/com/hackathon/riskengine/service/RiskOrchestrationService.java) · [StressTestEngineService.java](https://github.com/Mritunjay28/iiit-bhubaneswar-mritunjay-senapati-hackathon/blob/cc3d543eec7938baefebd661e67442f7af55a1f7/src/backend/src/main/java/com/hackathon/riskengine/service/StressTestEngineService.java)

- [ ] **R28** Why use EnumMap, LinkedHashMap and ConcurrentHashMap in one project? ^r28

> [!answer]- Compare your answer
> PortfolioService keys its asset-class totals by a fixed enum and uses linked maps for ordered sector or currency accumulation. The scenario registry supports concurrent access. These maps serve different requirements. A linked map preserves encounter order, which depends on the input ordering. Sort explicitly for a stable UI.

- [ ] **R29** Does a synchronized scenario loader make a whole reload atomic? ^r29

> [!answer]- Compare your answer
> It serializes writers entering that method. Concurrent readers can still observe a partial sequence of puts in the shared map. Parse and validate all seven scenarios in a new map, make the snapshot immutable and publish one reference atomically. Store its version with each run.

- [ ] **R30** What are the time and space costs of one stress test? ^r30

> [!answer]- Compare your answer
> For n assets, the service loads the collection, visits each asset, updates grouped totals and appends a detail. Expected CPU time is O(n) with ordinary map access. Detail memory is O(n), and persistence also grows with n. Batch or stream a consistent snapshot if portfolios become large.

- [ ] **R31** How would you add a fifth asset type? ^r31

> [!answer]- Compare your answer
> Today a switch selects each formula. For a growing model set introduce a ShockCalculator strategy per AssetType and validate a complete registry at startup. Share unit conversion and result validation. Keep the switch while four compact formulas are easier to inspect. Add one reference calculation per strategy.

- [ ] **R32 ★** How does Python snake_case become Java camelCase? ^r32

> [!answer]- Compare your answer
> The response DTO uses JsonProperty names such as impact_score and event_type and ignores unknown fields. Extra fields may be harmless. Missing required fields can remain null. A contract test should deserialize actual representative payloads, verify types and ranges, and distinguish an added field from a renamed one.

- [ ] **R33** What is the difference between manual and automatic stress tests? ^r33

> [!answer]- Compare your answer
> POST `/api/stress-tests/run` accepts a scenario request with overrides. Automatic evaluation sets triggerSignalId, event type and a generated name on a request to the same engine. Check that supplied IDs refer to authorized signals if accepting manual associations. Separate provenance from a free-form scenario name.

- [ ] **R34** How are errors exposed to the UI? ^r34

> [!answer]- Compare your answer
> The advice maps missing resources to 404, unsupported methods to 405, unsupported media to 415 and invalid scenarios or malformed requests to 400. A handler for NLP failures uses 502, but the client often converts failures into fallback data before that handler can run. Track degraded success independently of HTTP status.

- [ ] **R35** How would you validate the batch endpoint? ^r35

> [!answer]- Compare your answer
> The controller delegates texts and source. The service skips blank items and returns an empty collection for null or empty input. Define a maximum count and text length, reject or report invalid rows with original positions and document all-or-nothing versus partial success. Test duplicates, blanks and an outage halfway through.


## Portfolio math and model limits

Use presentation pp. 5–6 for the demo figures. Every number below describes code or a worked example on synthetic data.

**Code** · [synthetic_portfolio.json](https://github.com/Mritunjay28/iiit-bhubaneswar-mritunjay-senapati-hackathon/blob/cc3d543eec7938baefebd661e67442f7af55a1f7/data/synthetic_portfolio.json) · [shock_scenarios.json](https://github.com/Mritunjay28/iiit-bhubaneswar-mritunjay-senapati-hackathon/blob/cc3d543eec7938baefebd661e67442f7af55a1f7/data/shock_scenarios.json) · [PortfolioAsset.java](https://github.com/Mritunjay28/iiit-bhubaneswar-mritunjay-senapati-hackathon/blob/cc3d543eec7938baefebd661e67442f7af55a1f7/src/backend/src/main/java/com/hackathon/riskengine/model/PortfolioAsset.java) · [PortfolioService.java](https://github.com/Mritunjay28/iiit-bhubaneswar-mritunjay-senapati-hackathon/blob/cc3d543eec7938baefebd661e67442f7af55a1f7/src/backend/src/main/java/com/hackathon/riskengine/service/PortfolioService.java) · [StressTestEngineService.java](https://github.com/Mritunjay28/iiit-bhubaneswar-mritunjay-senapati-hackathon/blob/cc3d543eec7938baefebd661e67442f7af55a1f7/src/backend/src/main/java/com/hackathon/riskengine/service/StressTestEngineService.java) · [StressTestEngineServiceTest.java](https://github.com/Mritunjay28/iiit-bhubaneswar-mritunjay-senapati-hackathon/blob/cc3d543eec7938baefebd661e67442f7af55a1f7/src/backend/src/test/java/com/hackathon/riskengine/StressTestEngineServiceTest.java)

- [ ] **R36 ★** Prove the $585M claim without quoting a slide. ^r36

> [!answer]- Compare your answer
> The JSON contains 15 holdings. In millions the five bonds total 220, two loans 110, four equities 75 and four derivatives 180. Sum = 585. PortfolioServiceTest checks total and count. These values are synthetic notionals. The calculation sums them on a common scale and does not perform full multi-currency repricing.

- [ ] **R37** What is a scenario and where do its shocks come from? ^r37

> [!answer]- Compare your answer
> The registry reads shock_scenarios.json and can populate hardcoded defaults. For GEOPOLITICAL the factors are equity −12%, rate +0.005, credit spread +150 basis points, FX −5% and commodity +15%. The manual request can override each independently. A null means use the base value, whereas zero means explicitly remove that shock.

- [ ] **R38 ★** Work out the US Treasury 10Y loss by hand. ^r38

> [!answer]- Compare your answer
> In millions, value = 100, duration D = 8.2, rate change r = 0.005 and spread s = 150/10000 = 0.015. Code uses −D(r+s) + 0.25D²r². That gives −0.164 + 0.00042025 = −0.16357975. P&L ≈ −16.36 and value ≈ 83.64. The convexity term is a simplified proxy.
>
> **Follow-up** · Applying the same spread shock to a government bond and corporate debt is a modeling assumption. Validate issuer-specific sensitivities before treating it as realistic.

- [ ] **R39** What happens to the $50M loan? ^r39

> [!answer]- Compare your answer
> At 150 bps the loan rule is −3.2 × 0.015 − 0.015 × 1.5 = −0.0705. A 50 million holding loses 3.525 million before rounding. The 3.2 tenor and migration buffer are constants. They do not encode individual borrower probabilities.

- [ ] **R40** Calculate the equity loss for Tesla and explain the beta. ^r40

> [!answer]- Compare your answer
> Tesla is classified as Auto with a rule-based beta of 1.40. At −12% equity shock the return is −16.8%. On 20 million the loss is 3.36 million. The technology beta is 1.30 and the real estate beta varies with rate shock. These coefficients are assigned assumptions.

- [ ] **R41 ★** Why might the Deutsche Bank CDS follow FX instead of the CDS rule? ^r41

> [!answer]- Compare your answer
> The derivative switch checks FX sector or EUR or GBP currency before checking banking or a CDS name. The sample CDS is denominated in EUR. It therefore receives −5% on 30 million, a loss of 1.5 million. The later spread branch would produce +6% at 150 bps. Define explicit instrument types, direction and exposures before changing the order.

- [ ] **R42** Can you reconcile the waterfall with the total loss? ^r42

> [!answer]- Compare your answer
> Unrounded class changes in millions are about −28.55829 bonds, −7.755 loans, −11.874 equities and −7.25 derivatives. Total ≈ −55.43729 and ending value ≈ 529.56271. Divide by 585 for about −9.48%. Aggregate before rounding. The class and sector breakdowns describe the same loss and must not be added together.

- [ ] **R43 ★** What exactly are VaR 95 and VaR 99 in your implementation? ^r43

> [!answer]- Compare your answer
> The code constructs a volatility proxy from rounded percentage change. At −9.48%, σ = 0.0948 × 0.40 + 0.015 = 0.05292. It multiplies 585 × σ by 1.645 and 2.326, giving about 50.93 and 72.01 million. These are illustrative estimates from one scenario. The slide's one-day label does not establish a calibrated daily return distribution.

- [ ] **R44** What evidence would make the risk estimates more credible? ^r44

> [!answer]- Compare your answer
> Define the horizon and loss convention. Compare held-out realized losses with estimates made using information available at the time. Check exceedance frequency and clustering across regimes. Compare historical simulation and a transparent baseline. With no such study available, present the formula and limitations.

- [ ] **R45** What happens with zero shocks, extreme losses or an all-positive portfolio? ^r45

> [!answer]- Compare your answer
> With all factors zero, P&L is zero, but the volatility floor still produces positive estimates. Bond, loan and equity shocks have a −95% lower bound. Final values are floored at zero. The worst-loss tracker starts at zero so a portfolio with no losses can have no worst asset. Handle that in the UI.

- [ ] **R46** Why can totals differ by a cent? Would you replace every double? ^r46

> [!answer]- Compare your answer
> Detail rows are rounded separately from aggregate calculations. Binary floating point also introduces representation error. Keep full internal precision for the chosen model, define units and rounding explicitly, use tolerances on analytical tests and consider decimal arithmetic where exact monetary reconciliation is required.


## PostgreSQL, JPA and transaction boundaries

Review [[05 SpringBoot/01 My Learning SpringBoot/02 Phase 2 Spring JPA/02 JPA Mapping|JPA Mapping]] and [[05 SpringBoot/01 My Learning SpringBoot/02 Phase 2 Spring JPA/03 JPQL And Query Method|JPQL And Query Method]]. Focus on what survives a failure or a later reload.

**Code** · [RiskSignal.java](https://github.com/Mritunjay28/iiit-bhubaneswar-mritunjay-senapati-hackathon/blob/cc3d543eec7938baefebd661e67442f7af55a1f7/src/backend/src/main/java/com/hackathon/riskengine/model/RiskSignal.java) · [StressTestAssetDetail.java](https://github.com/Mritunjay28/iiit-bhubaneswar-mritunjay-senapati-hackathon/blob/cc3d543eec7938baefebd661e67442f7af55a1f7/src/backend/src/main/java/com/hackathon/riskengine/model/StressTestAssetDetail.java) · [StressTestResult.java](https://github.com/Mritunjay28/iiit-bhubaneswar-mritunjay-senapati-hackathon/blob/cc3d543eec7938baefebd661e67442f7af55a1f7/src/backend/src/main/java/com/hackathon/riskengine/model/StressTestResult.java) · [RiskSignalRepository.java](https://github.com/Mritunjay28/iiit-bhubaneswar-mritunjay-senapati-hackathon/blob/cc3d543eec7938baefebd661e67442f7af55a1f7/src/backend/src/main/java/com/hackathon/riskengine/repository/RiskSignalRepository.java) · [DataSeeder.java](https://github.com/Mritunjay28/iiit-bhubaneswar-mritunjay-senapati-hackathon/blob/cc3d543eec7938baefebd661e67442f7af55a1f7/src/backend/src/main/java/com/hackathon/riskengine/service/DataSeeder.java) · [RiskOrchestrationService.java](https://github.com/Mritunjay28/iiit-bhubaneswar-mritunjay-senapati-hackathon/blob/cc3d543eec7938baefebd661e67442f7af55a1f7/src/backend/src/main/java/com/hackathon/riskengine/service/RiskOrchestrationService.java) · [StressTestEngineService.java](https://github.com/Mritunjay28/iiit-bhubaneswar-mritunjay-senapati-hackathon/blob/cc3d543eec7938baefebd661e67442f7af55a1f7/src/backend/src/main/java/com/hackathon/riskengine/service/StressTestEngineService.java)

- [ ] **R47 ★** Draw the persistence model. Is every relationship a foreign key? ^r47

> [!answer]- Compare your answer
> RiskSignal stores raw text and selected analysis fields. StressTestResult holds a scalar triggerSignalId and aggregate values. It exposes the inverse collection through mappedBy, while the detail contains the join column and references the parent. The holding ID is also scalar. Verify actual constraints before claiming referential integrity on scalar IDs.

- [ ] **R48** What do cascade, orphan removal and JsonIgnore do here? ^r48

> [!answer]- Compare your answer
> Adding a detail sets its parent link and the result cascades persistence to children. Orphan removal means removing a managed detail from the relationship can delete it. JsonIgnore on the child back-reference prevents a serialization loop. An audit system should restrict mutation and deletion separately.

- [ ] **R49 ★** The response says the signal was recorded after stress execution failed. Was it committed? ^r49

> [!answer]- Compare your answer
> Both public service methods are transactional. A runtime exception escaping the inner proxied call can mark the shared REQUIRED transaction rollback-only. The outer catch may build a reassuring message but commit can still fail with UnexpectedRollbackException. Force an empty portfolio and inspect both tables from a fresh transaction after completion.

- [ ] **R50** How would you preserve the signal if stress execution must be retried? ^r50

> [!answer]- Compare your answer
> Commit the signal and a pending work record atomically. A worker claims it, runs an idempotent calculation for a unique signal and scenario version, and stores results plus final status in another transaction. Recover abandoned claims and expose attempt counts. This design permits delayed completion and needs monitoring.

- [ ] **R51 ★** Does stressTestTriggered mean a successful result exists? ^r51

> [!answer]- Compare your answer
> It stores the decision before calculation. The response also carries a result that can be absent. The seeder sets flags based on a score and seeds a baseline result separately. The stats query counts true flags. Count completed results separately and model skipped, pending, failed and completed states.

- [ ] **R52** Why does the latest report lose sector attribution? ^r52

> [!answer]- Compare your answer
> The immediate DTO receives sector totals computed from PortfolioAsset. Saved details lack sector. The later controller passes null maps to mapToDto, which rebuilds asset-class totals but leaves the sector map empty. Persist sector snapshots or a versioned aggregate. Reopening the same run should preserve the original breakdown.

- [ ] **R53** Can an auditor reproduce a historical result after a portfolio reset? ^r53

> [!answer]- Compare your answer
> Rows keep names, types, before/after values, changes and some IDs. They do not capture every sensitivity, raw shock override, classifier version or fallback mode. Snapshot input holdings, scenario factors and units, scorer configuration, source provenance and code revision. Recompute from that snapshot and compare within a defined tolerance.

- [ ] **R54 ★** Why can a filter for source plus event plus minimum impact return the wrong page? ^r54

> [!answer]- Compare your answer
> getSignals returns on the first applicable branch in event, source, minimum-impact order. Filtered branches wrap entire lists in PageImpl without slicing. The unfiltered path passes Pageable to the repository. Combine predicates in one database query, cap page size and order by timestamp plus ID. Test page two and duplicate timestamps.

- [ ] **R55** What happens when history grows to a million runs? ^r55

> [!answer]- Compare your answer
> Historical results use a pageable query but eagerly load detail collections. This can add queries and payload even for a list view. Return summary projections, fetch details by ID on demand, inspect generated SQL and consider an executed_at plus ID index. Measure query count and payload, not just response time.

- [ ] **R56** How do you avoid repeated stories and duplicate results? ^r56

> [!answer]- Compare your answer
> Use provider plus stable article ID when available. For syndication consider normalized content and a time window, while retaining corrections as versions. Enforce uniqueness on the chosen identity. Separate automatic runs from intentional manual reruns. Retries of one operation should reuse its original result.

- [ ] **R57** Why might the dashboard counters disagree during ingestion? ^r57

> [!answer]- Compare your answer
> The stats path issues separate count, average and group queries. Concurrent changes can become visible between statements. If one snapshot matters, use an appropriate read transaction or one aggregate query and record the observation time. Otherwise document a delay and avoid implying exact simultaneity.


## React and service integration

Use the UI as evidence of which API behavior a user actually sees.

**Code** · [App.jsx](https://github.com/Mritunjay28/iiit-bhubaneswar-mritunjay-senapati-hackathon/blob/cc3d543eec7938baefebd661e67442f7af55a1f7/src/frontend/src/App.jsx) · [ErrorBoundary.jsx](https://github.com/Mritunjay28/iiit-bhubaneswar-mritunjay-senapati-hackathon/blob/cc3d543eec7938baefebd661e67442f7af55a1f7/src/frontend/src/components/common/ErrorBoundary.jsx) · [Dashboard.jsx](https://github.com/Mritunjay28/iiit-bhubaneswar-mritunjay-senapati-hackathon/blob/cc3d543eec7938baefebd661e67442f7af55a1f7/src/frontend/src/pages/Dashboard.jsx) · [History.jsx](https://github.com/Mritunjay28/iiit-bhubaneswar-mritunjay-senapati-hackathon/blob/cc3d543eec7938baefebd661e67442f7af55a1f7/src/frontend/src/pages/History.jsx) · [RiskSignals.jsx](https://github.com/Mritunjay28/iiit-bhubaneswar-mritunjay-senapati-hackathon/blob/cc3d543eec7938baefebd661e67442f7af55a1f7/src/frontend/src/pages/RiskSignals.jsx) · [StressTest.jsx](https://github.com/Mritunjay28/iiit-bhubaneswar-mritunjay-senapati-hackathon/blob/cc3d543eec7938baefebd661e67442f7af55a1f7/src/frontend/src/pages/StressTest.jsx) · [api.js](https://github.com/Mritunjay28/iiit-bhubaneswar-mritunjay-senapati-hackathon/blob/cc3d543eec7938baefebd661e67442f7af55a1f7/src/frontend/src/services/api.js) · [vite.config.js](https://github.com/Mritunjay28/iiit-bhubaneswar-mritunjay-senapati-hackathon/blob/cc3d543eec7938baefebd661e67442f7af55a1f7/src/frontend/vite.config.js) · [nginx.conf](https://github.com/Mritunjay28/iiit-bhubaneswar-mritunjay-senapati-hackathon/blob/cc3d543eec7938baefebd661e67442f7af55a1f7/src/frontend/nginx.conf)

- [ ] **R58 ★** How does the browser reach Spring locally and in Docker? ^r58

> [!answer]- Compare your answer
> Axios uses a relative /api base. Vite proxies it to localhost port 8080 in development. In Compose, Nginx serves the React build and proxies /api/ to backend port 8080 using the service name. Its fallback to index.html supports client-side route refreshes. The browser need not resolve container hostnames.

- [ ] **R59** Why use state and effects? Where could stale data appear? ^r59

> [!answer]- Compare your answer
> Use state for records, loading, error and filter choices. An effect loads data after render. Derive filtered rows from state. If two requests overlap, an older result can overwrite a new selection. Use cancellation or a request sequence and ignore completions after unmount.

- [ ] **R60** Why might a front-end filter miss a signal that exists? ^r60

> [!answer]- Compare your answer
> RiskSignals calls getSignals with defaults of page zero and 20 rows, then filters its in-memory records. History similarly loads a default page. A filter over one loaded page cannot establish global absence. Send filters to a corrected backend, reset the page on change and return matching totals.

- [ ] **R61** How does the dashboard behave if only one request fails? ^r61

> [!answer]- Compare your answer
> Dashboard loads multiple datasets with Promise.all. The latest-test request catches an error to null. Other unhandled rejections can reject the group. Render independent errors or use allSettled where partial data is useful. Distinguish no prior run from failure to fetch one.

- [ ] **R62 ★** The user sees a timeout but a new signal later appears. Why? ^r62

> [!answer]- Compare your answer
> Axios has a 10-second timeout and the configured Java NLP wait is 30 seconds per call. The browser can give up while the server continues and commits. A retry can duplicate work. Use an operation ID, status lookup and aligned deadlines or return a job receipt for long operations.

- [ ] **R63** How can a slider turn 50 basis points into an incorrect result? ^r63

> [!answer]- Compare your answer
> The rate input divides basis points by 10,000 while equity, FX and commodity percent inputs divide by 100. Credit spread is sent in basis points. The frontend favors the legacy spread name when both exist, while Java prefers the Bps field. Reject contradictory fields and contract-test each unit including zero.

- [ ] **R64** Does a React error boundary replace API error handling? ^r64

> [!answer]- Compare your answer
> App wraps routes in error boundaries that can show fallback UI for rendering failures. Asynchronous request errors and event-handler failures still need explicit handling. Keep previously loaded values clearly dated and provide a retry action instead of silently displaying zeros.


## Docker, security, testing and operations

The résumé and slides give a test count and deployment diagram. Trace failure paths through the actual configuration.

**Code** · [docker-compose.yml](https://github.com/Mritunjay28/iiit-bhubaneswar-mritunjay-senapati-hackathon/blob/cc3d543eec7938baefebd661e67442f7af55a1f7/docker-compose.yml) · [application.properties](https://github.com/Mritunjay28/iiit-bhubaneswar-mritunjay-senapati-hackathon/blob/cc3d543eec7938baefebd661e67442f7af55a1f7/src/backend/src/main/resources/application.properties) · [Dockerfile](https://github.com/Mritunjay28/iiit-bhubaneswar-mritunjay-senapati-hackathon/blob/cc3d543eec7938baefebd661e67442f7af55a1f7/src/nlp-service/Dockerfile) · [CorsConfig.java](https://github.com/Mritunjay28/iiit-bhubaneswar-mritunjay-senapati-hackathon/blob/cc3d543eec7938baefebd661e67442f7af55a1f7/src/backend/src/main/java/com/hackathon/riskengine/config/CorsConfig.java) · [SystemController.java](https://github.com/Mritunjay28/iiit-bhubaneswar-mritunjay-senapati-hackathon/blob/cc3d543eec7938baefebd661e67442f7af55a1f7/src/backend/src/main/java/com/hackathon/riskengine/controller/SystemController.java) · [EndToEndPipelineSmokeTest.java](https://github.com/Mritunjay28/iiit-bhubaneswar-mritunjay-senapati-hackathon/blob/cc3d543eec7938baefebd661e67442f7af55a1f7/src/backend/src/test/java/com/hackathon/riskengine/EndToEndPipelineSmokeTest.java) · [PortfolioServiceTest.java](https://github.com/Mritunjay28/iiit-bhubaneswar-mritunjay-senapati-hackathon/blob/cc3d543eec7938baefebd661e67442f7af55a1f7/src/backend/src/test/java/com/hackathon/riskengine/PortfolioServiceTest.java) · [RiskEngineIntegrationTest.java](https://github.com/Mritunjay28/iiit-bhubaneswar-mritunjay-senapati-hackathon/blob/cc3d543eec7938baefebd661e67442f7af55a1f7/src/backend/src/test/java/com/hackathon/riskengine/RiskEngineIntegrationTest.java) · [RiskOrchestrationServiceTest.java](https://github.com/Mritunjay28/iiit-bhubaneswar-mritunjay-senapati-hackathon/blob/cc3d543eec7938baefebd661e67442f7af55a1f7/src/backend/src/test/java/com/hackathon/riskengine/RiskOrchestrationServiceTest.java) · [StressTestEngineServiceTest.java](https://github.com/Mritunjay28/iiit-bhubaneswar-mritunjay-senapati-hackathon/blob/cc3d543eec7938baefebd661e67442f7af55a1f7/src/backend/src/test/java/com/hackathon/riskengine/StressTestEngineServiceTest.java) · [test_nlp.py](https://github.com/Mritunjay28/iiit-bhubaneswar-mritunjay-senapati-hackathon/blob/cc3d543eec7938baefebd661e67442f7af55a1f7/src/nlp-service/test_nlp.py) · [test_e2e_pipeline.py](https://github.com/Mritunjay28/iiit-bhubaneswar-mritunjay-senapati-hackathon/blob/cc3d543eec7938baefebd661e67442f7af55a1f7/test_e2e_pipeline.py)

- [ ] **R65 ★** Describe Compose startup and persistence. ^r65

> [!answer]- Compare your answer
> PostgreSQL 16 uses a named data volume. Python and the backend receive a read-only data mount. The backend waits for database and NLP health checks. The frontend waits for the backend. Containers use service DNS names. Restarting a process is different from restoring the database. A persistent volume still needs a tested backup.

- [ ] **R66 ★** Can all health checks pass while the model is unavailable? ^r66

> [!answer]- Compare your answer
> The image tolerates model download failure. FastAPI health reports status ok and a separate model_loaded value. The Java availability check looks for ok in the body. A working lexicon path can therefore coexist with a green service check. Track readiness, model availability and per-request fallback separately.

- [ ] **R67** What would you restrict before exposing this dashboard beyond a demo? ^r67

> [!answer]- Compare your answer
> The reviewed MVC config allows broadly matched origins with credentials. Portfolio creation, deletion and reset are powerful operations. Require authentication, enforce role and portfolio ownership on the server, narrow origins, apply quotas and audit changes. Restrict detailed health output and keep database and model ports private.

- [ ] **R68** How should the tweet import boundary work? ^r68

> [!answer]- Compare your answer
> Prefer a dataset ID resolved by the service inside an approved directory or a bounded upload. Validate required columns, file size, row count and encoding. The current loader accepts a file path and can fall back to samples. A failed import should be distinguishable from successful live ingestion.

- [ ] **R69 ★** Can you account for the 21 JUnit tests? ^r69

> [!answer]- Compare your answer
> The five backend classes contain 1 pipeline smoke test, 1 portfolio service test, 12 integration tests, 3 orchestration tests and 4 stress-engine tests. All five use SpringBootTest. Some check individual formulas, but these are not all isolated unit tests. The Python checks are separate. Test method counts establish neither passing status nor coverage percentage.

- [ ] **R70** Why can a green integration test miss a broken NLP server? ^r70

> [!answer]- Compare your answer
> The test configuration uses H2 in PostgreSQL mode and points at localhost NLP with a shorter timeout. A fallback may still produce a high score. Stub a known contract for deterministic Java tests, run a separate real-model test that asserts the mode, and use PostgreSQL for dialect, constraints and rollback checks.

- [ ] **R71** Which tests would you add before the next demo? ^r71

> [!answer]- Compare your answer
> Stub scores 6, 7 and 8 and repeat with SYSTEM. Compare immediate and reloaded sector totals. Run two identical ingests concurrently, simulate a timeout, then force a stress failure. Test empty portfolio and all-zero shocks. Assert stored rows and status in addition to the response.

- [ ] **R72** How would you handle a burst of 1,000 stories? ^r72

> [!answer]- Compare your answer
> Measure inference throughput, queue age and memory before scaling. Deduplicate, use bounded batches, isolate the model behind a worker pool and apply backpressure. Store a stable event ID, retry transient failures with limits and quarantine malformed records. Model copies can exhaust memory before application CPU is saturated.

- [ ] **R73** What metrics would reveal a quiet quality failure? ^r73

> [!answer]- Compare your answer
> Break down latency, fallback frequency, unknown events, duplicate ratio, score distribution, threshold crossings and completed runs by version and source. Compare labeled precision and recall over time. A drop in runtime with a rise in fallback is a reason to investigate even if HTTP success stays high.

## Technical references

[Transaction propagation](https://docs.spring.io/spring-framework/reference/data-access/transaction/declarative/tx-propagation.html) · [PostgreSQL conflict handling](https://www.postgresql.org/docs/16/sql-insert.html)

[[07 Projects/03 Project coverage and sources|PDF and code comparison]] · [[07 Projects/02 Projects|Choose another project]]
