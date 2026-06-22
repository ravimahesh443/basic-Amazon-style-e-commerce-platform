"""
SmartReco AI — Recommendation Engine
Implements:
  1. Collaborative Filtering (SVD Matrix Factorization)
  2. Content-Based Filtering (TF-IDF + Cosine Similarity)
  3. Hybrid Model (weighted ensemble)
  4. Trending / Popularity Model
  5. "Frequently Bought Together" (Association-style)
"""
import json
import numpy as np
import pandas as pd
from sklearn.decomposition import TruncatedSVD
from sklearn.preprocessing import MinMaxScaler
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.feature_extraction.text import TfidfVectorizer
from scipy.sparse import csr_matrix
import warnings
warnings.filterwarnings("ignore")


class SmartRecoEngine:
    def __init__(self):
        self.products_df = None
        self.users_df = None
        self.interactions_df = None
        self.user_item_matrix = None
        self.svd_model = None
        self.user_factors = None
        self.item_factors = None
        self.content_sim_matrix = None
        self.tfidf_vectorizer = None
        self.product_id_to_idx = {}
        self.idx_to_product_id = {}
        self.user_id_to_idx = {}
        self.is_trained = False

    # ── Data Loading ──────────────────────────────────────────────────────────

    def load_data(self, products_path, users_path, interactions_path):
        with open(products_path) as f:
            self.products_df = pd.DataFrame(json.load(f))
        with open(users_path) as f:
            self.users_df = pd.DataFrame(json.load(f))
        with open(interactions_path) as f:
            self.interactions_df = pd.DataFrame(json.load(f))

        self.product_id_to_idx = {pid: idx for idx, pid in enumerate(self.products_df["id"])}
        self.idx_to_product_id = {v: k for k, v in self.product_id_to_idx.items()}
        self.user_id_to_idx = {uid: idx for idx, uid in enumerate(self.users_df["id"])}
        print(f"  Loaded {len(self.products_df)} products, {len(self.users_df)} users, {len(self.interactions_df)} interactions")

    # ── Model Training ────────────────────────────────────────────────────────

    def train(self):
        print("  Training collaborative filtering (SVD)…")
        self._build_user_item_matrix()
        self._train_svd()
        print("  Training content-based filtering (TF-IDF)…")
        self._train_content_based()
        self.is_trained = True
        print("  ✅ All models trained")

    def _build_user_item_matrix(self):
        # Aggregate interactions: purchase=5, cart=3, view=1
        type_weights = {"purchase": 5, "cart": 3, "view": 1}
        df = self.interactions_df.copy()
        df["weight"] = df["interaction_type"].map(type_weights).fillna(1)
        df["weighted_rating"] = df["rating"] * df["weight"] / 5.0

        # Group by user/product → mean weighted rating
        agg = (df.groupby(["user_id", "product_id"])["weighted_rating"]
               .mean().reset_index())

        n_users = len(self.users_df)
        n_products = len(self.products_df)

        rows, cols, vals = [], [], []
        for _, row in agg.iterrows():
            uid = self.user_id_to_idx.get(int(row["user_id"]))
            pid = self.product_id_to_idx.get(int(row["product_id"]))
            if uid is not None and pid is not None:
                rows.append(uid)
                cols.append(pid)
                vals.append(row["weighted_rating"])

        self.user_item_matrix = csr_matrix((vals, (rows, cols)), shape=(n_users, n_products))

    def _train_svd(self, n_components=30):
        self.svd_model = TruncatedSVD(n_components=n_components, random_state=42)
        self.user_factors = self.svd_model.fit_transform(self.user_item_matrix)
        self.item_factors = self.svd_model.components_.T

        # Normalize
        scaler = MinMaxScaler()
        self.user_factors = scaler.fit_transform(self.user_factors)

    def _train_content_based(self):
        df = self.products_df.copy()
        # Build rich text feature per product
        df["feature_text"] = (
            df["name"].fillna("") + " " +
            df["brand"].fillna("") + " " +
            df["category"].fillna("") + " " +
            df["category"].fillna("") + " " +   # double weight category
            df["tags"].apply(lambda x: " ".join(x) if isinstance(x, list) else "")
        )
        self.tfidf_vectorizer = TfidfVectorizer(ngram_range=(1, 2), max_features=500)
        tfidf_matrix = self.tfidf_vectorizer.fit_transform(df["feature_text"])

        # Also include price similarity (normalized)
        prices = df["price"].values.reshape(-1, 1)
        price_norm = MinMaxScaler().fit_transform(prices)

        # Combine: 80% text, 20% price proximity
        from scipy.sparse import hstack
        price_sparse = csr_matrix(price_norm * 0.2)
        combined = hstack([tfidf_matrix * 0.8, price_sparse])
        self.content_sim_matrix = cosine_similarity(combined, dense_output=True)

    # ── Recommendation Methods ────────────────────────────────────────────────

    def collaborative_recs(self, user_id, n=10, exclude_seen=True):
        """SVD-based collaborative filtering recommendations."""
        if not self.is_trained:
            return []
        uid = self.user_id_to_idx.get(user_id)
        if uid is None:
            return self.trending_recs(n)

        # Predict scores: user_vector · item_factors.T
        user_vec = self.user_factors[uid]
        scores = self.item_factors @ user_vec

        if exclude_seen:
            seen_indices = self.user_item_matrix[uid].nonzero()[1]
            scores[seen_indices] = -np.inf

        top_indices = np.argsort(scores)[::-1][:n]
        return [self.idx_to_product_id[i] for i in top_indices if i in self.idx_to_product_id]

    def content_based_recs(self, product_id, n=8):
        """TF-IDF + price cosine similarity recommendations."""
        if not self.is_trained or product_id not in self.product_id_to_idx:
            return []
        idx = self.product_id_to_idx[product_id]
        sim_scores = list(enumerate(self.content_sim_matrix[idx]))
        sim_scores = sorted(sim_scores, key=lambda x: x[1], reverse=True)
        # Exclude self
        sim_scores = [(i, s) for i, s in sim_scores if i != idx][:n]
        return [self.idx_to_product_id[i] for i, _ in sim_scores if i in self.idx_to_product_id]

    def hybrid_recs(self, user_id, n=12):
        """Weighted hybrid: 60% collaborative + 40% content-based."""
        if not self.is_trained:
            return self.trending_recs(n)

        # Get user's recently interacted products
        user_history = (self.interactions_df[self.interactions_df["user_id"] == user_id]
                        .sort_values("timestamp", ascending=False)
                        .head(5)["product_id"].tolist())

        # Score map
        score_map = {}

        # Collaborative scores
        uid = self.user_id_to_idx.get(user_id)
        if uid is not None:
            user_vec = self.user_factors[uid]
            cf_scores = self.item_factors @ user_vec
            for pid, score in zip(self.products_df["id"], cf_scores):
                score_map[pid] = score_map.get(pid, 0) + 0.6 * float(score)

        # Content-based from recent history
        if user_history:
            for hist_pid in user_history[:3]:
                cb_pids = self.content_based_recs(hist_pid, n=20)
                for rank, pid in enumerate(cb_pids):
                    score_map[pid] = score_map.get(pid, 0) + 0.4 * (1.0 / (rank + 1))

        # Exclude seen products
        seen_ids = set(self.interactions_df[self.interactions_df["user_id"] == user_id]["product_id"].tolist())
        filtered = {pid: s for pid, s in score_map.items() if pid not in seen_ids}

        top = sorted(filtered, key=filtered.get, reverse=True)[:n]
        if len(top) < n:
            top += self.trending_recs(n - len(top))
        return top[:n]

    def trending_recs(self, n=10):
        """Popularity-based: rank by (reviews * rating) with recency boost."""
        df = self.products_df.copy()
        df["pop_score"] = df["rating"] * np.log1p(df["review_count"])

        # Boost bestseller/trending tagged
        df["tag_boost"] = df["tags"].apply(
            lambda tags: 1.3 if "bestseller" in tags or "trending" in tags else 1.0
        )
        df["final_score"] = df["pop_score"] * df["tag_boost"]
        top = df.nlargest(n, "final_score")["id"].tolist()
        return top

    def frequently_bought_together(self, product_id, n=4):
        """Products commonly purchased together (same user, purchase type)."""
        purchases = self.interactions_df[self.interactions_df["interaction_type"] == "purchase"]
        users_who_bought = set(purchases[purchases["product_id"] == product_id]["user_id"])

        if not users_who_bought:
            return self.content_based_recs(product_id, n)

        co_purchases = purchases[
            (purchases["user_id"].isin(users_who_bought)) &
            (purchases["product_id"] != product_id)
        ]
        top = co_purchases["product_id"].value_counts().head(n).index.tolist()
        if len(top) < n:
            top += self.content_based_recs(product_id, n - len(top))
        return top[:n]

    def category_recs(self, category, n=8, exclude_id=None):
        """Top products within a category."""
        df = self.products_df[self.products_df["category"] == category].copy()
        if exclude_id:
            df = df[df["id"] != exclude_id]
        df["score"] = df["rating"] * np.log1p(df["review_count"])
        return df.nlargest(n, "score")["id"].tolist()

    def search_products(self, query, n=20):
        """Simple text search over product names and brands."""
        q = query.lower()
        df = self.products_df.copy()
        df["match"] = (
            df["name"].str.lower().str.contains(q, na=False).astype(int) * 3 +
            df["brand"].str.lower().str.contains(q, na=False).astype(int) * 2 +
            df["category"].str.lower().str.contains(q, na=False).astype(int)
        )
        matched = df[df["match"] > 0].copy()
        if matched.empty:
            return []
        matched["score"] = matched["match"] * matched["rating"] * np.log1p(matched["review_count"])
        return matched.nlargest(n, "score")["id"].tolist()

    # ── Utilities ─────────────────────────────────────────────────────────────

    def get_product(self, product_id):
        row = self.products_df[self.products_df["id"] == product_id]
        if row.empty:
            return None
        return row.iloc[0].to_dict()

    def get_products_by_ids(self, ids):
        return [self.get_product(pid) for pid in ids if self.get_product(pid) is not None]

    def get_user(self, user_id):
        row = self.users_df[self.users_df["id"] == user_id]
        if row.empty:
            return None
        return row.iloc[0].to_dict()

    def get_all_categories(self):
        return self.products_df[["category", "category_icon"]].drop_duplicates().to_dict("records")

    def get_stats(self):
        return {
            "total_products": len(self.products_df),
            "total_users": len(self.users_df),
            "total_interactions": len(self.interactions_df),
            "categories": len(self.products_df["category"].unique()),
            "avg_rating": round(float(self.products_df["rating"].mean()), 2),
            "svd_components": self.svd_model.n_components if self.svd_model else 0,
        }


# Global engine singleton
engine = SmartRecoEngine()

def init_engine():
    print("🚀 Initializing SmartReco AI Engine…")
    engine.load_data("data/products.json", "data/users.json", "data/interactions.json")
    engine.train()
    print("✅ Engine ready")
