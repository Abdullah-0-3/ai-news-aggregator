# AI News Aggregator

## What Is This?

**AI News Aggregator** is an automated system that gathers AI and tech news from multiple sources, intelligently ranks them using AI, and sends you a curated digest email with the most relevant content.

Think of it as your personal AI journalist—it monitors multiple blogs and YouTube channels 24/7, reads everything, scores each item for relevance, and delivers only the best stuff to your inbox.

---

## Why Does This Exist?

- **Stay informed**: Follow AI news from Anthropic, OpenAI, and industry content creators without manually checking each source
- **AI-powered curation**: Google Gemini AI scores every article/video so you get relevance-ranked content, not just the newest
- **Automated digests**: Get a daily email with only the top stories—no noise, just signal
- **Mix of formats**: Combine blog posts, YouTube videos, and transcripts in one unified view

---

## How It Works

```
┌─────────────────────────────────────────────────────────────────┐
│                      AI NEWS AGGREGATOR PIPELINE                │
└─────────────────────────────────────────────────────────────────┘

1. FETCH SOURCES (Multi-Source Collection)
   ├─ Anthropic Blog → Web Scraper → Articles
   ├─ OpenAI Blog → Web Scraper → Articles
   └─ YouTube Channels → RSS + Transcript API → Videos + Transcripts

2. STORE (Deduplication & Persistence)
   └─ SQLite Database → Avoids duplicate processing

3. RANK (AI Intelligence Layer)
   └─ Google Gemini 1.5 Flash → Scores each item:
      • Relevance to AI/ML/Tech topics
      • User preferences / interests
      • Recency boost for fresh news

4. CURATE (Digest Creation)
   └─ Takes Top-K ranked items → Creates digest summary

5. SEND (Email Delivery)
   └─ GMail SMTP → Sends HTML/Text email with:
      • Title, summary, source, relevance score
      • Direct links to full content
      • Formatted for easy reading

6. RESULT
   └─ One beautiful email with your personalized AI news digest
```

---

## System Architecture

```mermaid
graph LR
    subgraph Sources["📰 Data Sources"]
        A["Anthropic Blog"]
        O["OpenAI Blog"]
        Y["YouTube Channels"]
    end

    subgraph Scrapers["🕷️ Scrapers"]
        SA["AnthropicScraper"]
        SO["OpenAIScraper"]
        SY["YouTubeScraper"]
    end

    subgraph Services["🔧 Services"]
        ArtS["ArticleService<br/>BaseSourceService"]
    end

    subgraph Storage["💾 Persistence"]
        DB["SQLite Database<br/>AnthropicArticle,<br/>OpenAIArticle,<br/>YouTubeVideo"]
        Repo["Repository<br/>Deduplication"]
    end

    subgraph AI["🤖 AI Intelligence"]
        Ranker["RankingAgent<br/>Google Gemini 1.5"]
        Scoring["Score by:<br/>Relevance<br/>Preferences<br/>Recency"]
    end

    subgraph Output["📧 Distribution"]
        Digest["Digest Creator<br/>Top-K Items"]
        Email["EmailAgent<br/>Format Email"]
        SMTP["SMTP Delivery<br/>Gmail"]
    end

    A --> SA
    O --> SO
    Y --> SY

    SA --> ArtS
    SO --> ArtS
    SY --> ArtS

    ArtS --> DB
    DB --> Repo

    Repo --> Ranker
    Ranker --> Scoring
    Scoring --> Digest

    Digest --> Email
    Email --> SMTP

    style Sources fill:#e1f5ff
    style Scrapers fill:#fff3e0
    style Services fill:#f3e5f5
    style Storage fill:#e8f5e9
    style AI fill:#ffe0b2
    style Output fill:#f1f8e9
```

---

## Core Components

| Component | Purpose | Technology |
|-----------|---------|-----------|
| **Scrapers** | Extract articles & videos from web sources | BeautifulSoup, youtube-transcript-api |
| **Services** | Unified interface for all sources | Python classes, inheritance (BaseSourceService) |
| **Repository** | Database access layer with deduplication | SQLAlchemy 2.0 ORM |
| **RankingAgent** | AI-powered scoring and ranking | Google Gemini 1.5 Flash API |
| **EmailAgent** | Formats digests into emails | Python email + HTML templates |
| **PipelineRunner** | Orchestrates the entire flow | Object-oriented orchestration |
| **AppSettings** | Typed configuration management | Pydantic BaseSettings |

---

## Data Models

- **ArticleContent**: Unified model for articles/videos (title, URL, content, publish date)
- **RankedDigestItem**: Scored output with relevance score, summary, and reasoning
- **PipelineResult**: Final output containing all sources, digests, and email status
- **Database Models**: AnthropicArticle, OpenAIArticle, YouTubeVideo, Digest

---

## Key Features

✅ **Multi-source aggregation**: Blend blogs + YouTube in one view  
✅ **AI curation**: Gemini scores all content for relevance  
✅ **Deduplication**: Never see the same story twice  
✅ **Email delivery**: Automated digest emails via Gmail  
✅ **Transcript extraction**: YouTube videos get automatic transcripts  
✅ **Preferences**: Configure what topics matter to you  
✅ **SQLite persistence**: Fast, no external database needed  
✅ **Typed Python**: Pydantic models for data safety  

---

## Why This Architecture?

- **Scalable**: Easy to add new sources—just inherit `BaseSourceService`
- **Type-safe**: Pydantic ensures all data flows through validated models
- **Maintainable**: Clean separation of concerns (scrapers → services → ranking → email)
- **Extensible**: Swap Gemini for other LLMs, or change email providers
- **Production-grade**: Uses ORM, dependency injection, configuration management