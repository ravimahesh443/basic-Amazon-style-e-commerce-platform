# ⚡ SmartReco AI — Intelligent E-Commerce Recommendation System

A production-quality Amazon-style e-commerce platform powered by Python ML.

## Tech Stack
- **Backend:** Flask (Python)
- **ML Models:** scikit-learn (SVD), scipy (sparse matrices), TF-IDF (content-based)
- **Data:** pandas, numpy
- **Frontend:** Vanilla JS, CSS3, HTML5

## ML Models
| Model | Algorithm | Use Case |
|-------|-----------|----------|
| Collaborative Filtering | SVD (TruncatedSVD, 30 components) | "Users like you also bought" |
| Content-Based Filtering | TF-IDF + Cosine Similarity | "Similar products" |
| Hybrid | 60% CF + 40% CBF weighted ensemble | Personalised homepage |
| Popularity | Rating × log(reviews) with tag boost | Trending section |
| Association | Co-purchase frequency analysis | "Bought together" |

## Quick Start
```bash
pip install -r requirements.txt
python app.py
# Visit http://localhost:5000
```

## API Endpoints
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/products/trending` | Popularity-ranked products |
| GET | `/api/products/<id>` | Product detail |
| GET | `/api/products/<id>/similar` | Content-based similar products |
| GET | `/api/products/<id>/bought-together` | Co-purchase recommendations |
| GET | `/api/products/search?q=<query>` | Full-text product search |
| GET | `/api/products/category/<cat>` | Products by category |
| GET | `/api/recommendations/<user_id>` | Personalised recommendations |
| GET | `/api/users` | List users |
| GET | `/api/stats` | ML model stats |
| POST | `/api/interact` | Record user interaction |

## Dataset
- 45 products across 6 categories
- 120 synthetic users with 5 persona types
- 2,500+ interactions (views, cart adds, purchases)
