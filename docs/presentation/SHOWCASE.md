<p align="center"><img src="images/banner-en.png" alt="HiTechCloud Models"></p>

# HiTechCloud Models: showcase

**English** · [Tiếng Việt](SHOWCASE.vi.md) · [Back to README](../../README.md)

Small Vietnamese language models that answer from your documents and run on your own machine.

Download: [PowerPoint](hitechcloud-models-ai-en.pptx) · [PDF](hitechcloud-models-ai-en.pdf)

## Why a small model of your own

| Before | With this project |
| --- | --- |
| Sending documents to an outside AI service is not always allowed | The model runs on your machine, on CPU or GPU |
| General models guess when they do not know | This one is trained to say that the document has no answer |
| Quoted prices go out of date | It points to the current price page instead of giving a number |

## What the models are trained to do

<img src="images/features-en.png" alt="Answers from documents; Says it does not know; No invented prices; Government documents">

## Screenshots

**Real answers before and after fine-tuning (Vietnamese)**

<img src="../../docs/presentation/images/shot-showcase.png" alt="Real answers before and after fine-tuning (Vietnamese)">

**Scores of the released models before and after fine-tuning**

<img src="../../docs/presentation/images/shot-scores.png" alt="Scores of the released models before and after fine-tuning">

## From website pages to a release

<img src="images/flow-en.png" alt="Collect → Prepare → Fine-tune → Measure → Release">

## Which model to pick

| Part | What it does |
| --- | --- |
| Assistant-1.7B | Default choice for laptops and small servers, from Qwen3-1.7B |
| Assistant-4B | Quality before speed, 8 GB of RAM or more, from Qwen3-4B |
| Assistant-6B, 8B | Experimental, for research, from Yi-1.5-6B-Chat and Qwen3-8B |
| Open-0.5B, 1.5B, 2B | For developers and small devices, from Dolphin 2.9.3 Qwen2 and Aurum 2B |
| Llama-Open-3B | For developers and workstations, from Dolphin 3.0 Llama 3.2 3B |
| Large 14B, 27B, 32B | For GPU servers, in preparation, from Qwen3, Qwen3.5 and Qwen3.6 |

## Try the 1.7B model

1. Download the Q4_K_M file and the Modelfile from Releases
2. Install Ollama and run the two commands above
3. Put your document in the question, as shown in docs/USAGE.md
4. Try your own questions and compare with docs/MODELS.md

```bash
# put *-Q4_K_M.gguf and Modelfile of the 1.7B release
# in one folder, install Ollama, then run there:
ollama create hitechcloud-assistant-1.7b -f Modelfile

ollama run hitechcloud-assistant-1.7b \
  "HiTechCloud cung cấp dịch vụ gì?"
```

## Read before you use it

- **Small models make mistakes.** They can be wrong or give a link that does not exist, more so without a document in the question.
- **General questions got slightly worse.** The 1.7B model fell from 100 to 92 percent on questions unrelated to HiTechCloud.
- **The Open line has no safety filter.** It comes from uncensored models and does not refuse harmful requests. Add your own moderation.
- **Not legal, medical or financial advice.** Give it the text in force when you ask about the law, and check the answer.

## Deck preview

[<img src="images/deck-en.png" alt="Deck preview">](hitechcloud-models-ai-en.pdf)
