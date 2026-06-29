<div align="center">

# 🌍 Tour Recommender

### *AI-Powered Travel Recommendations via Collaborative Filtering*

[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![Flask](https://img.shields.io/badge/Flask-2.3+-000000?style=for-the-badge&logo=flask&logoColor=white)](https://flask.palletsprojects.com)
[![SQLite](https://img.shields.io/badge/SQLite-3-003B57?style=for-the-badge&logo=sqlite&logoColor=white)](https://sqlite.org)
[![scikit-learn](https://img.shields.io/badge/scikit--learn-1.3+-F7931E?style=for-the-badge&logo=scikit-learn&logoColor=white)](https://scikit-learn.org)
[![License](https://img.shields.io/badge/License-MIT-22c55e?style=for-the-badge)](LICENSE)

<br>

<img src="https://readme-typing-svg.demolab.com?font=Fira+Code&size=22&duration=3000&pause=1000&color=3B82F6&center=true&vCenter=true&width=600&lines=Discover+Your+Next+Adventure;Collaborative+Filtering+Powered;Personalized+Travel+Recommendations;Rate%2C+Review+%26+Get+AI+Suggestions" alt="Typing Animation" />

</div>

---

## 📋 Table of Contents

- [Overview](#-overview)
- [System Architecture](#-system-architecture)
- [Recommendation Engine Flow](#-recommendation-engine-flow)
- [User Journey Flow](#-user-journey-flow)
- [Database Schema](#-database-schema)
- [Features](#-features)
- [Tech Stack](#-tech-stack)
- [Installation](#-installation)
- [Project Structure](#-project-structure)
- [API Endpoints](#-api-endpoints)
- [Screenshots](#-screenshots)
- [Contributing](#-contributing)
- [License](#-license)
- [Contact](#-contact)

---

## 🎯 Overview

**Tour Recommender** is an intelligent web application that helps travelers discover their next destination using **collaborative filtering** — a machine learning technique that analyzes user behavior patterns to make personalized recommendations. The system learns from the collective wisdom of all users to suggest places you are most likely to enjoy.

> **Core Principle:** *If two users agree on one issue, they are likely to agree on others as well.*

---

## 🏗️ System Architecture

```mermaid
flowchart TB
    subgraph Client["🖥️ Client Layer"]
        A[Browser]
        B[Mobile Device]
    end

    subgraph Server["⚙️ Flask Server Layer"]
        C[Flask App]
        D[Jinja2 Templates]
        E[Static Assets<br/>CSS / JS / Images]
    end

    subgraph Logic["🧠 Business Logic Layer"]
        F[Auth Controller]
        G[Place Controller]
        H[Rating Controller]
        I[Recommendation Engine]
    end

    subgraph ML["🤖 ML Engine Layer"]
        J[User-Item Matrix]
        K[Cosine Similarity]
        L[Collaborative Filtering]
        M[Content-Based Filtering]
    end

    subgraph Data["💾 Data Layer"]
        N[(SQLite DB)]
        O[Users Table]
        P[Places Table]
        Q[Ratings Table]
        R[Preferences Table]
    end

    A -->|HTTP Request| C
    B -->|HTTP Request| C
    C --> D
    C --> E
    C --> F
    C --> G
    C --> H
    C --> I
    F --> N
    G --> N
    H --> N
    I --> J
    J --> K
    K --> L
    K --> M
    L --> C
    M --> C
    N --> O
    N --> P
    N --> Q
    N --> R

    style Client fill:#e0f2fe,stroke:#3b82f6,stroke-width:2px
    style Server fill:#fef3c7,stroke:#f59e0b,stroke-width:2px
    style Logic fill:#dcfce7,stroke:#22c55e,stroke-width:2px
    style ML fill:#f3e8ff,stroke:#8b5cf6,stroke-width:2px
    style Data fill:#ffe4e6,stroke:#ec4899,stroke-width:2px
```

---

## 🤖 Recommendation Engine Flow

```mermaid
flowchart LR
    A["👤 User Logs In"] --> B{"Has Ratings?"}
    B -->|No| C["🎯 Show Content-Based<br/>Recommendations"]
    B -->|Yes| D["📊 Build User-Item<br/>Rating Matrix"]
    D --> E["🔍 Compute Cosine<br/>Similarity Between Users"]
    E --> F["📋 Find Top-N<br/>Similar Users"]
    F --> G["⭐ Predict Ratings for<br/>Unrated Places"]
    G --> H["🔢 Sort by Predicted<br/>Rating Score"]
    H --> I["🎁 Return Top<br/>CF Recommendations"]
    C --> J["📦 Combine Results"]
    I --> J
    J --> K["🖥️ Render<br/>Recommendations Page"]

    style A fill:#3b82f6,color:#fff
    style B fill:#f59e0b,color:#fff
    style C fill:#ec4899,color:#fff
    style D fill:#8b5cf6,color:#fff
    style E fill:#06b6d4,color:#fff
    style F fill:#22c55e,color:#fff
    style G fill:#f97316,color:#fff
    style H fill:#ef4444,color:#fff
    style I fill:#10b981,color:#fff
    style J fill:#6366f1,color:#fff
    style K fill:#3b82f6,color:#fff
```

### Collaborative Filtering Algorithm Detail

```mermaid
flowchart TD
    subgraph Input["📥 Input Data"]
        A1[User ID: 5]
        A2[All User Ratings Matrix]
    end

    subgraph Step1["Step 1: Vectorize"]
        B1[User 5 Vector:<br/>[4, 0, 5, 3, 0, 2]]
        B2[User 12 Vector:<br/>[4, 5, 5, 0, 3, 2]]
        B3[User 8 Vector:<br/>[3, 0, 4, 3, 0, 0]]
    end

    subgraph Step2["Step 2: Cosine Similarity"]
        C1[simUser5,User12 =<br/>cosθ = 0.89]
        C2[simUser5,User8 =<br/>cosθ = 0.95]
        C3[... other users ...]
    end

    subgraph Step3["Step 3: Weighted Prediction"]
        D1[Place 2: Not rated by User 5]
        D2[User 12 rated 5 ⭐]<br/>Weight: 0.89
        D3[Predicted =<br/>Σ(sim × rating) / Σ(sim)]
        D4[Predicted Rating ≈ 4.5 ⭐]
    end

    subgraph Output["📤 Output"]
        E1[Recommend Place 2<br/>with confidence 4.5/5]
    end

    A1 --> B1
    A2 --> B2
    A2 --> B3
    B1 --> C1
    B1 --> C2
    B2 --> C1
    B3 --> C2
    C1 --> D2
    D1 --> D3
    D2 --> D3
    D3 --> D4
    D4 --> E1

    style Input fill:#e0f2fe,stroke:#3b82f6
    style Step1 fill:#fef3c7,stroke:#f59e0b
    style Step2 fill:#dcfce7,stroke:#22c55e
    style Step3 fill:#f3e8ff,stroke:#8b5cf6
    style Output fill:#ffe4e6,stroke:#ec4899
```

---

## 🧑‍💻 User Journey Flow

```mermaid
journey
    title User Journey - From Visitor to Engaged Traveler
    section Discovery
      Visit Homepage: 5: Visitor
      Browse Places: 4: Visitor
      Search/Filter: 4: Visitor
    section Onboarding
      Register Account: 5: New User
      Set Preferences: 4: New User
      Explore Recommendations: 3: New User
    section Engagement
      Rate a Place: 5: Active User
      Write Review: 4: Active User
      View CF Recommendations: 5: Active User
    section Retention
      Update Profile: 3: Returning User
      Rate More Places: 5: Returning User
      Share Recommendations: 4: Returning User
```

```mermaid
flowchart TD
    subgraph Landing["🌐 Landing"]
        A1[Homepage]
        A2[Featured Destinations]
        A3[Explore by Country/Category]
    end

    subgraph Auth["🔐 Authentication"]
        B1[Login]
        B2[Register]
        B3[Session Management]
    end

    subgraph Explore["🔍 Exploration"]
        C1[Places Grid]
        C2[Filters<br/>Country/Category/Sort]
        C3[Search]
        C4[Place Detail]
    end

    subgraph Interact["💬 Interaction"]
        D1[Rate 1-5 Stars]
        D2[Write Review]
        D3[View Similar Places]
    end

    subgraph Personalize["⚙️ Personalization"]
        E1[Profile Settings]
        E2[Set Preferences<br/>Category/Country/Budget]
        E3[View My Ratings]
    end

    subgraph Recommend["🎯 Recommendations"]
        F1[AI-Powered CF Suggestions]
        F2[Content-Based Matches]
        F3[Your Rated Places]
    end

    A1 --> B1
    A1 --> B2
    B1 --> C1
    B2 --> E1
    C1 --> C2
    C2 --> C4
    C3 --> C4
    C4 --> D1
    C4 --> D2
    D1 --> F1
    E1 --> E2
    E2 --> F2
    F1 --> C4
    F2 --> C4

    style Landing fill:#e0f2fe,stroke:#3b82f6
    style Auth fill:#fef3c7,stroke:#f59e0b
    style Explore fill:#dcfce7,stroke:#22c55e
    style Interact fill:#f3e8ff,stroke:#8b5cf6
    style Personalize fill:#ffe4e6,stroke:#ec4899
    style Recommend fill:#fff7ed,stroke:#f97316
```

---

## 🗄️ Database Schema

```mermaid
erDiagram
    USER ||--o{ RATING : "gives"
    USER ||--o{ PREFERENCE : "has"
    PLACE ||--o{ RATING : "receives"
    PLACE ||--o{ REVIEW : "has"

    USER {
        int id PK
        string username UK
        string email UK
        string password_hash
        string full_name
        datetime created_at
    }

    PLACE {
        int id PK
        string name
        string country
        string city
        string category
        text description
        string image
        float rating
        string price_range
        string best_season
    }

    RATING {
        int id PK
        int user_id FK
        int place_id FK
        int rating "1-5"
        text review
        datetime created_at
    }

    PREFERENCE {
        int id PK
        int user_id FK
        string preferred_category
        string preferred_country
        string budget
    }
```

---

## ✨ Features

| Feature | Description | Status |
|---------|-------------|--------|
| 🔐 **Secure Authentication** | Password hashing with Werkzeug, session-based auth | ✅ |
| 🤖 **Collaborative Filtering** | User-user CF with cosine similarity (scikit-learn) | ✅ |
| 🎯 **Content-Based Filtering** | Preference-based recommendations | ✅ |
| ⭐ **Rating & Reviews** | 1-5 star ratings with text reviews | ✅ |
| 🔍 **Smart Search** | Search across names, cities, countries, descriptions | ✅ |
| 🎛️ **Advanced Filters** | Filter by country, category, sort by rating/name | ✅ |
| 🌓 **Dark/Light Theme** | Full theme toggle with glassmorphism UI | ✅ |
| 📱 **Responsive Design** | Mobile-first, works on all devices | ✅ |
| 🗺️ **30+ Destinations** | Curated places from 11 countries | ✅ |
| 📊 **Real-Time CF** | Similarity matrix rebuilds on every new rating | ✅ |
| 🎨 **Modern UI** | Glassmorphism + Claymorphism design | ✅ |
| 🌍 **Country/Category Browse** | Emoji-flag country cards + category icons | ✅ |

---

## 🛠️ Tech Stack

```mermaid
flowchart LR
    subgraph Frontend["🎨 Frontend"]
        A1[HTML5]
        A2[Jinja2 Templates]
        A3[CSS3 Glassmorphism]
        A4[Vanilla JS]
        A5[Font Awesome 6]
    end

    subgraph Backend["⚙️ Backend"]
        B1[Python 3.10+]
        B2[Flask 2.3+]
        B3[Werkzeug]
        B4[Jinja2]
    end

    subgraph ML["🧠 ML/Data"]
        C1[scikit-learn]
        C2[NumPy]
        C3[Pandas]
        C4[Cosine Similarity]
    end

    subgraph Database["💾 Database"]
        D1[SQLite3]
        D2[Flask-SQLAlchemy]
    end

    A1 --> A2
    A2 --> B2
    A3 --> A1
    A4 --> A1
    A5 --> A1
    B2 --> B1
    B2 --> B3
    B2 --> B4
    B2 --> C1
    C1 --> C2
    C1 --> C3
    C1 --> C4
    B2 --> D1
    D1 --> D2

    style Frontend fill:#e0f2fe,stroke:#3b82f6
    style Backend fill:#fef3c7,stroke:#f59e0b
    style ML fill:#dcfce7,stroke:#22c55e
    style Database fill:#f3e8ff,stroke:#8b5cf6
```

| Layer | Technology | Purpose |
|-------|------------|---------|
| **Language** | Python 3.10+ | Backend logic |
| **Framework** | Flask 2.3+ | Web framework |
| **ORM** | Flask-SQLAlchemy | Database abstraction |
| **Database** | SQLite3 | Lightweight data storage |
| **ML Engine** | scikit-learn | Cosine similarity, CF algorithms |
| **Data Processing** | NumPy, Pandas | Matrix operations |
| **Templating** | Jinja2 | HTML rendering |
| **Security** | Werkzeug | Password hashing, sessions |
| **Styling** | CSS3 (Glass/Claymorphism) | Modern UI design |
| **Icons** | Font Awesome 6.5.1 | UI icons |
| **Fonts** | Fira Code, System UI | Typography |

---

## 📦 Installation

### Prerequisites

- Python 3.10 or higher
- pip (Python package manager)
- Git (optional)

### Step-by-Step Setup

```bash
# 1. Clone the repository
git clone https://github.com/issu321/tour-recommender.git
cd tour-recommender

# 2. Create virtual environment (recommended)
python -m venv venv

# 3. Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# 4. Install dependencies
pip install -r requirements.txt

# 5. Initialize database
python init_db.py

# 6. Run the application
python app.py

# 7. Open in browser
# http://localhost:5000
```

### Requirements

```text
Flask>=2.3.0
Flask-SQLAlchemy>=3.0.0
Werkzeug>=2.3.0
Jinja2>=3.1.0
scikit-learn>=1.3.0
numpy>=1.24.0
pandas>=2.0.0
```

---

## 📁 Project Structure

```mermaid
flowchart TD
    A["📁 tour-recommender/"] --> B["📄 app.py"]
    A --> C["📄 init_db.py"]
    A --> D["📄 requirements.txt"]
    A --> E["📄 README.md"]
    A --> F["📁 templates/"]
    A --> G["📁 static/"]
    A --> H["📁 data/"]

    F --> F1["📄 base.html"]
    F --> F2["📄 index.html"]
    F --> F3["📄 places.html"]
    F --> F4["📄 place_detail.html"]
    F --> F5["📄 login.html"]
    F --> F6["📄 register.html"]
    F --> F7["📄 profile.html"]
    F --> F8["📄 recommendations.html"]
    F --> F9["📄 features.html"]
    F --> F10["📄 about.html"]
    F --> F11["📄 contact.html"]

    G --> G1["📁 css/"]
    G --> G2["📁 js/"]
    G --> G3["📁 images/"]

    G1 --> G1a["📄 style.css"]
    G2 --> G2a["📄 main.js"]
    G3 --> G3a["🖼️ *.png / *.jpg"]

    H --> H1["📄 tour_recommender.db"]

    style A fill:#3b82f6,color:#fff
    style B fill:#f59e0b,color:#fff
    style C fill:#22c55e,color:#fff
    style D fill:#ec4899,color:#fff
    style F fill:#8b5cf6,color:#fff
    style G fill:#06b6d4,color:#fff
    style H fill:#10b981,color:#fff
```

```
tour-recommender/
├── app.py                 # Main Flask application
├── init_db.py             # Database initialization script
├── requirements.txt       # Python dependencies
├── README.md             # This file
├── LICENSE               # MIT License
│
├── templates/            # Jinja2 HTML templates
│   ├── base.html         # Base layout template
│   ├── index.html        # Homepage with hero & featured
│   ├── places.html       # Explore destinations grid
│   ├── place_detail.html # Individual place page
│   ├── login.html        # Login form
│   ├── register.html     # Registration form
│   ├── profile.html      # User profile & preferences
│   ├── recommendations.html # AI recommendations page
│   ├── features.html     # Features & tech stack
│   ├── about.html        # About the project
│   └── contact.html      # Contact form
│
├── static/               # Static assets
│   ├── css/
│   │   └── style.css     # Main stylesheet (glassmorphism)
│   ├── js/
│   │   └── main.js       # Main JavaScript (theme, mobile menu)
│   └── images/           # Destination images
│       ├── hero_travel.png
│       ├── destinations.png
│       └── ... (30+ place images)
│
└── data/
    └── tour_recommender.db # SQLite database
```

---

## 🔌 API Endpoints

```mermaid
flowchart LR
    subgraph Public["🌐 Public Routes"]
        A1[GET /<br/>Homepage]
        A2[GET /places<br/>Explore]
        A3[GET /place/\<id\><br/>Detail]
        A4[GET /about<br/>About]
        A5[GET /features<br/>Features]
        A6[GET /contact<br/>Contact]
    end

    subgraph Auth["🔐 Auth Routes"]
        B1[GET/POST /login]
        B2[GET/POST /register]
        B3[GET /logout]
    end

    subgraph Protected["🛡️ Protected Routes"]
        C1[GET /recommendations<br/>AI Suggestions]
        C2[GET /profile<br/>User Profile]
        C3[POST /update_preferences]
        C4[POST /rate_place]
    end

    A1 --> A2
    A2 --> A3
    B1 --> B2
    B2 --> B3
    C1 --> C2
    C2 --> C3
    C3 --> C4

    style Public fill:#e0f2fe,stroke:#3b82f6
    style Auth fill:#fef3c7,stroke:#f59e0b
    style Protected fill:#dcfce7,stroke:#22c55e
```

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| `GET` | `/` | Homepage with featured destinations | No |
| `GET` | `/places` | Browse all destinations with filters | No |
| `GET` | `/place/<id>` | Place detail with reviews & rating form | No |
| `GET/POST` | `/login` | User login | No |
| `GET/POST` | `/register` | User registration | No |
| `GET` | `/logout` | Logout user | Yes |
| `GET` | `/recommendations` | AI-powered recommendations | Yes |
| `GET` | `/profile` | User profile & preferences | Yes |
| `POST` | `/update_preferences` | Update travel preferences | Yes |
| `POST` | `/rate_place` | Submit rating & review | Yes |
| `GET` | `/about` | About the project | No |
| `GET` | `/features` | Features & how it works | No |
| `GET/POST` | `/contact` | Contact form | No |

---

## 📸 Screenshots

> *Screenshots will be added here. Below are placeholder descriptions of each page.*

```mermaid
flowchart TD
    subgraph Screens["📱 App Screenshots"]
        A1["🏠 Homepage<br/>Hero + Featured + Countries + Categories"]
        A2["🔍 Explore<br/>Filterable Grid of 30+ Destinations"]
        A3["📍 Place Detail<br/>Hero Image + Info + Rating Form + Reviews"]
        A4["🤖 Recommendations<br/>CF Suggestions + Content-Based + Your Ratings"]
        A5["👤 Profile<br/>Avatar + Preferences + Rated Places"]
        A6["🔐 Login/Register<br/>Glassmorphism Forms"]
    end

    style Screens fill:#f3e8ff,stroke:#8b5cf6
```

| Page | Description |
|------|-------------|
| **Homepage** | Animated hero with search bar, featured destinations grid, country/category browsing |
| **Explore** | Filterable grid with country, category, sort dropdowns, search bar, results count |
| **Place Detail** | Full-width hero image, rating cards, review section, similar places, rating form |
| **Recommendations** | AI-powered CF recommendations, content-based matches, your rated places history |
| **Profile** | User avatar, travel preferences form (category/country/budget), rated places grid |
| **Auth** | Glassmorphism login/register forms with validation |

---

## 🤝 Contributing

Contributions are welcome! Please follow these steps:

```mermaid
flowchart LR
    A["🍴 Fork Repo"] --> B["🌿 Create Branch"]
    B --> C["✏️ Make Changes"]
    C --> D["✅ Test Locally"]
    D --> E["📤 Push & PR"]

    style A fill:#3b82f6,color:#fff
    style B fill:#f59e0b,color:#fff
    style C fill:#22c55e,color:#fff
    style D fill:#ec4899,color:#fff
    style E fill:#8b5cf6,color:#fff
```

1. **Fork** the repository
2. **Create** a feature branch (`git checkout -b feature/amazing-feature`)
3. **Commit** your changes (`git commit -m 'Add amazing feature'`)
4. **Push** to the branch (`git push origin feature/amazing-feature`)
5. **Open** a Pull Request

### Development Guidelines

- Follow PEP 8 style guide for Python code
- Maintain template inheritance structure (base.html)
- Test CF algorithm with new ratings before committing
- Update README for any new features

---

## 📄 License

This project is licensed under the **MIT License** — see the [LICENSE](LICENSE) file for details.

```
MIT License

Copyright (c) 2024 Mohammed Usman (issu321)

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.
```

---

## 📬 Contact

<div align="center">

### Crafted with ❤️ by **Mohammed Usman**

[![Portfolio](https://img.shields.io/badge/Portfolio-issu321.github.io/issu321-3b82f6?style=for-the-badge&logo=github&logoColor=white)](https://issu321.github.io/issu321/)
[![Email](https://img.shields.io/badge/Email-jaafreeusman@gmail.com-ec4899?style=for-the-badge&logo=gmail&logoColor=white)](mailto:jaafreeusman@gmail.com)
[![Phone](https://img.shields.io/badge/Phone-%2B91%208884294749-22c55e?style=for-the-badge&logo=whatsapp&logoColor=white)](tel:+918884294749)

<br>

[![WhatsApp](https://img.shields.io/badge/WhatsApp-Chat-25D366?style=for-the-badge&logo=whatsapp&logoColor=white)](https://wa.me/918884294749)
[![Telegram](https://img.shields.io/badge/Telegram-Chat-2CA5E0?style=for-the-badge&logo=telegram&logoColor=white)](https://t.me/+918884294749)
[![GitHub](https://img.shields.io/badge/GitHub-issu321-181717?style=for-the-badge&logo=github&logoColor=white)](https://github.com/issu321)

<br>

<img src="https://readme-typing-svg.demolab.com?font=Fira+Code&size=18&duration=4000&pause=1000&color=8B5CF6&center=true&vCenter=true&width=500&lines=Thanks+for+visiting!;Star+⭐+this+repo+if+you+like+it!;Happy+Travels!+✈️🌍" alt="Closing Animation" />

</div>

---

<div align="center">
  <sub>Built with Flask, scikit-learn, and lots of ☕ | Tour Recommender v1.0</sub>
</div>
