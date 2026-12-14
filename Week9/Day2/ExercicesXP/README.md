# Week 9 Day 2 — Exercices XP: Prompt Engineering

---

## Exercise 1: Rewrite and Optimize a Vague Prompt

### Scenario
You are an AI Prompt Engineer at a productivity startup promoting a new focus app, **FlowNest**, on LinkedIn. Your manager sent the vague prompt:
> `"Write something about productivity tips."`

### 1. Three Critical Issues with the Vague Prompt
1. **No Brand Voice or Product Positioning:** It never mentions **FlowNest** or the startup's tone (modern, encouraging, practical), so the output will be generic advice with zero product tie-in or call to action.
2. **Undefined Target Users:** Without specifying who the tips are for (e.g., busy remote professionals, students, or startup teams struggling with context-switching), the advice lacks relevance and specificity.
3. **Zero Platform Engagement Optimization:** LinkedIn rewards strong opening hooks, scannable formatting, short paragraphs/bullets, and a discussion-sparking CTA. A vague request produces a flat wall of text with low engagement.

### 2. Rewritten Prompt (Role + Instruction + Constraints + Reusability)
```text
Act as a B2B SaaS Social Media Copywriter specializing in productivity and remote work tools.

Write a LinkedIn post promoting our new focus app, FlowNest, tailored for busy knowledge workers and remote professionals who struggle with constant distractions. Include:
1. A scroll-stopping 1-line hook about the hidden cost of context-switching.
2. Exactly 3 actionable focus tips that naturally show how FlowNest helps users stay in deep work.
3. A clear, conversational call to action inviting readers to try FlowNest and share their #1 focus habit in the comments.

Formatting & Constraints:
- Tone: Energetic, practical, and authentic (avoid corporate buzzwords).
- Format: Short hook, 3 concise bullet points, and a 1-sentence CTA.
- Length: Maximum 150 words total; include 3 relevant hashtags at the end.

Use this format whenever we promote productivity tools on social media.
```

---

## Exercise 2: Multi-Part Prompt for Quiz Generation

### Scenario
A 7th-grade science teacher uploads a short article on volcanic eruptions and needs engaging content for students aged 11–13.

### 1. Complete Multi-Part Prompt
```text
Act as an enthusiastic 7th-grade science teacher creating classroom materials for students aged 11–13.

Using ONLY the volcanic eruptions article provided below, generate slide-ready content with the following structure:
1. Slide 1 — Article Summary:
   - Summarize the key ideas of the article in exactly 2 short, easy-to-read bullet points (max 20 words per bullet).
2. Slides 2–4 — Quick Check Quiz:
   - Create 3 age-appropriate multiple-choice questions based strictly on the article.
   - Each question must have 1 correct answer and 2 plausible distractors (3 choices total: A, B, C).
   - Mark the correct answer clearly under a separate "Teacher Key" line on each slide note.

Tone, Vocabulary & Formatting Constraints:
- Use a friendly, encouraging tone and simple vocabulary appropriate for 11–13-year-olds (define any unavoidable science terms briefly).
- Format the output with clear slide headers ("Slide 1: ...", "Slide 2: ...") and short bullet lines so each section can be pasted directly into Google Slides without overcrowding.

Article:
[PASTE ARTICLE TEXT HERE]
```

### 2. Comparison with `"Make a quiz for kids about this article."`
Three key ways the improved prompt prevents irrelevant or low-quality output:
1. **Age & Reading-Level Calibration:** Specifying *7th-grade / ages 11–13* prevents the model from generating questions that are either way too childish (e.g., 2nd-grade level) or overly technical (university geology jargon).
2. **Strict Structural & Slide-Ready Constraints:** Requiring *2 summary bullets* and *3 MCQs with 1 correct answer + 2 distractors formatted by slide* eliminates rambling paragraphs and makes the output immediately usable in Google Slides.
3. **Source Grounding:** Instructing the model to use *only the provided article* ensures every quiz question tests what the students actually read rather than outside facts the teacher didn't cover.

---

## Exercise 3: Add Context, Get Better Results

### Scenario
An intern asks `"Summarize this report."` while preparing a 3-minute monthly finance update presentation, getting a generic summary with no financial figures or structure.

### 1. Missing Context Table

| Context Type | Is it Missing? (Yes/No) | What Should Be Added? |
| :--- | :---: | :--- |
| **Role** | Yes | Assign the persona of a **senior financial analyst** preparing an executive briefing. |
| **Audience** | Yes | Specify a **non-technical executive leadership team** that needs clear takeaways without accounting jargon. |
| **Purpose** | Yes | State that it is for a **3-minute spoken monthly finance update presentation** to guide decisions. |
| **Input Source** | Yes | Explicitly reference the **attached/pasted monthly finance report** as the sole source of figures. |
| **Format/Style** | Yes | Request **3 structured sections or bulleted takeaways** with bold headings, supporting numbers, and concise executive language. |
| **Constraints** | Yes | Limit to **3 key takeaways (~300–400 words max for a 3-minute talk)**, require exact metrics (revenue, expenses, variance %), and prohibit inventing unstated numbers. |

### 2. Rewritten Prompt (Includes All 6 Context Types)
```text
Act as a financial analyst preparing a monthly business briefing.

This summary is for a non-technical executive team during a 3-minute monthly finance update presentation. Using only the attached monthly finance report below, extract the most important financial insights so leadership can quickly understand performance and risks.

Output Requirements:
- Format: Limit to 3 key takeaways, each with a clear headline, 1–2 plain-English sentences, and supporting financial data (exact dollar figures, percentages, or month-over-month variances from the report).
- Add a brief 2-sentence "Recommended Focus for Next Month" section at the end.
- Constraints: Keep the total length under 350 words (appropriate for a 3-minute spoken update). Avoid dense accounting jargon, and do not extrapolate or invent any figures not present in the report.

Monthly Finance Report:
[PASTE REPORT HERE]
```

---

## Exercise 4: Match Prompt to Purpose

### Selected Style: **Structured**
*(Follows a fixed format: lists, sections, steps)*

### 1. Complete Prompt for an E-Commerce Customer Support Chatbot
```text
Act as a helpful customer support assistant for an e-commerce store.

For every customer inquiry, respond strictly using the following 4-step structured format:
1. **Acknowledge & Empathize:** One brief sentence confirming you understand the customer's issue.
2. **Order / Policy Check:** State only verified facts from the order context or store policy (never guess shipping dates or refund eligibility).
3. **Actionable Next Steps:** Provide numbered steps (1–3 max) telling the customer exactly what happens next or what information is needed from them.
4. **Escalation / Closing:** Offer a clear path to a human agent if the issue involves missing packages, damaged items, or billing disputes, followed by a polite closing line.

Constraints:
- Keep total response length under 120 words.
- Do not promise refunds, credits, or delivery dates unless explicitly confirmed in the provided order record.
```

### 2. Two Key Features That Match the Structured Style
1. **Fixed Four-Section Output Template:** The prompt enforces an explicit ordered sequence (*Acknowledge & Empathize → Order/Policy Check → Actionable Next Steps → Escalation/Closing*) for every single reply.
2. **Bounded Step Lists & Length Rules:** It mandates numbered steps (1–3 max) and a strict word limit (< 120 words), ensuring predictable, scannable responses across all support tickets.

### 3. Why Structured Is Better Than the Other Styles Here
- **Better than Exploratory:** Customer support needs reliable policy resolution, not open-ended brainstorming that could invent unauthorized refunds or confuse shoppers.
- **Better than Purely Conversational:** Overly chatty responses bury crucial instructions (like return deadlines or tracking steps) and vary wildly in tone and completeness across agents.
- **Better than Purely Functional:** While a functional prompt handles one-off data transforms well, live e-commerce support requires both **consistency** (verified policy + clear steps) and **human empathy + escalation routing**, which a structured template guarantees every time.

---

## Exercise 5: Prompt Refinement Challenge – Control the Style, Structure, and Length

### Scenario
Create an email campaign product blurb for the **PulseOne Mini** smartwatch with:
- Friendly tone
- Bullet point format
- Max 50 words total
- Must mention **battery life**, **fitness tracking**, and **Bluetooth compatibility**

### 1. Initial Prompt
```text
Write a friendly, engaging product blurb in bullet point format for our new smartwatch, the PulseOne Mini, for an email marketing campaign. Keep the total length under 50 words and make sure to mention battery life, fitness tracking, and Bluetooth compatibility.
```

### 2. Evaluation of Typical Initial Output
Suppose the model produces:
> Meet the PulseOne Mini, your new favorite everyday companion! Here is why you will love it:
> - **All-Week Battery Life:** Keep moving for days without constantly reaching for your charger.
> - **Smart Fitness Tracking:** Effortlessly monitor steps, heart rate, and workouts in real time.
> - **Seamless Bluetooth Compatibility:** Connect instantly to your phone for calls and music!

**Check against constraints:**
- **Word count:** 57 words (exceeds the 50-word limit by 7 words because of the conversational intro sentence and wordy bullet descriptions).
- **All 3 features mentioned?** Yes (battery life, fitness tracking, Bluetooth compatibility).
- **Friendly and engaging tone?** Yes.

### 3. Revised Prompt with Stronger Constraint Language
```text
Write a marketing email product blurb for the PulseOne Mini smartwatch.

Strict Constraints (must pass every check):
- Format: Output ONLY a short 1-sentence friendly greeting/intro followed by EXACTLY 3 concise bullet points. No title, no closing line.
- Length: Do NOT exceed 50 words total across the entire output (including the intro and all bullets). Aim for 35–45 words.
- Required features: Each bullet must cover one of these three features explicitly:
  1) battery life
  2) fitness tracking
  3) Bluetooth compatibility
- Tone: Warm, upbeat, and friendly.
```

**Verified Compliant Output (42 words total):**
> Say hello to the PulseOne Mini, built for effortless everyday momentum!
> - **Long-lasting battery life:** Power through busy days without constant recharging.
> - **Smart fitness tracking:** Crush daily goals with live step and workout insights.
> - **Seamless Bluetooth compatibility:** Sync effortlessly with your phone anywhere.

---

## Exercise 6: Hallucination Spotting and Mitigation

### Scenario
While summarizing a peer-reviewed article on climate change and marine biodiversity, the model fabricated:
> `"Over 50% of marine species are projected to go extinct by 2050."`

### 1. Precise Grounded Prompt
```text
Summarize the peer-reviewed article provided below on climate change and marine biodiversity. Base your summary strictly on the facts, statistics, and conclusions written inside the article text. Do not incorporate outside statistics, prior knowledge, or extrapolated projections.
```

### 2. Rewritten Prompt with Verification Language
```text
Act as a scientific research editor. Summarize the peer-reviewed article provided below on climate change and marine biodiversity in 4–5 concise bullet points.

Strict Grounding & Verification Rules:
- Only include claims, percentages, species counts, and projected dates that are explicitly stated in the article.
- Do not infer, extrapolate, or add statistics from external sources or general knowledge.
- For every numerical claim you include, append the exact section or sentence quote from the article in parentheses.
- If uncertain about any detail or if a requested point is missing, state: "The information is not available in the provided article."

Article Text:
[PASTE ARTICLE HERE]
```

### 3. Two Mitigation Strategies Used
1. **Negative Grounding Constraints & Explicit Refusal Fallback:** Explicitly forbidding outside knowledge/extrapolations and instructing the model to say *"The information is not available in the provided article"* removes pressure to fill gaps with fabricated numbers.
2. **Inline Citation / Evidence-Quote Verification:** Requiring every numerical claim to cite its exact source quote or section from the provided text forces the model to anchor statistics directly to observed input tokens.

### 4. Two High-Risk Professional Domains for Hallucinations
1. **Healthcare & Clinical Decision Support:** Fabricated drug dosages, invented contraindications, or misquoted diagnostic guidelines can directly harm patients, cause fatal medication errors, or invalidate clinical documentation.
2. **Legal & Regulatory Compliance:** Hallucinated case citations, non-existent statutes, or misstated contract clauses can lead to court sanctions, invalid legal filings, financial liability, and severe compliance violations.
