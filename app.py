"""
SmartReco AI — Flask Application
"""
import os
import json
from flask import Flask, render_template, jsonify, request, abort
from generate_data import build_product_catalog, build_users, build_interactions
from recommender import engine, init_engine

app = Flask(__name__)

# ── Bootstrap data + engine on first run ─────────────────────────────────────

def bootstrap():
    os.makedirs("data", exist_ok=True)
    if not os.path.exists("data/products.json"):
        print("📦 Generating dataset…")
        products = build_product_catalog()
        users = build_users(120)
        interactions = build_interactions(users, products)
        for name, data in [("products", products), ("users", users), ("interactions", interactions)]:
            with open(f"data/{name}.json", "w") as f:
                json.dump(data, f, indent=2)
        print("✅ Dataset ready")
    init_engine()

# ── Helper ────────────────────────────────────────────────────────────────────

def product_to_dict(p):
    if p is None:
        return None
    d = dict(p)
    # Ensure JSON-serialisable types
    for k, v in d.items():
        if hasattr(v, "item"):        # numpy scalar
            d[k] = v.item()
        elif isinstance(v, float) and (v != v):  # NaN
            d[k] = None
    return d

# ── Page Routes ───────────────────────────────────────────────────────────────

@app.route("/")
def index():
    return render_template("index.html")

# ── API: Products ─────────────────────────────────────────────────────────────

@app.route("/api/products/trending")
def api_trending():
    n = int(request.args.get("n", 12))
    ids = engine.trending_recs(n)
    return jsonify({"products": [product_to_dict(engine.get_product(i)) for i in ids]})

@app.route("/api/products/<int:pid>")
def api_product(pid):
    p = engine.get_product(pid)
    if not p:
        abort(404)
    return jsonify(product_to_dict(p))

@app.route("/api/products/<int:pid>/similar")
def api_similar(pid):
    n = int(request.args.get("n", 6))
    ids = engine.content_based_recs(pid, n)
    return jsonify({"products": [product_to_dict(engine.get_product(i)) for i in ids]})

@app.route("/api/products/<int:pid>/bought-together")
def api_bought_together(pid):
    ids = engine.frequently_bought_together(pid, n=4)
    return jsonify({"products": [product_to_dict(engine.get_product(i)) for i in ids]})

@app.route("/api/products/search")
def api_search():
    q = request.args.get("q", "").strip()
    if not q:
        return jsonify({"products": [], "query": q})
    ids = engine.search_products(q, n=20)
    return jsonify({"products": [product_to_dict(engine.get_product(i)) for i in ids], "query": q})

@app.route("/api/products/category/<cat>")
def api_category(cat):
    n = int(request.args.get("n", 12))
    ids = engine.category_recs(cat, n)
    return jsonify({"products": [product_to_dict(engine.get_product(i)) for i in ids], "category": cat})

@app.route("/api/categories")
def api_categories():
    return jsonify({"categories": engine.get_all_categories()})

# ── API: Recommendations ──────────────────────────────────────────────────────

@app.route("/api/recommendations/<int:user_id>")
def api_user_recs(user_id):
    mode = request.args.get("mode", "hybrid")
    n = int(request.args.get("n", 12))
    if mode == "collaborative":
        ids = engine.collaborative_recs(user_id, n)
    elif mode == "content":
        # Use user's last viewed product as seed
        history = engine.interactions_df[engine.interactions_df["user_id"] == user_id]
        if history.empty:
            ids = engine.trending_recs(n)
        else:
            seed = int(history.sort_values("timestamp", ascending=False).iloc[0]["product_id"])
            ids = engine.content_based_recs(seed, n)
    else:
        ids = engine.hybrid_recs(user_id, n)
    return jsonify({
        "products": [product_to_dict(engine.get_product(i)) for i in ids],
        "user_id": user_id,
        "mode": mode
    })

# ── API: Users ────────────────────────────────────────────────────────────────

@app.route("/api/users")
def api_users():
    users = engine.users_df.head(20).to_dict("records")
    return jsonify({"users": users})

@app.route("/api/users/<int:user_id>")
def api_user(user_id):
    u = engine.get_user(user_id)
    if not u:
        abort(404)
    # attach recent interactions
    hist = (engine.interactions_df[engine.interactions_df["user_id"] == user_id]
            .sort_values("timestamp", ascending=False).head(8).to_dict("records"))
    u["history"] = hist
    return jsonify(u)

# ── API: Stats ────────────────────────────────────────────────────────────────

@app.route("/api/stats")
def api_stats():
    return jsonify(engine.get_stats())

# ── API: Record interaction ───────────────────────────────────────────────────

@app.route("/api/interact", methods=["POST"])
def api_interact():
    data = request.get_json(silent=True) or {}
    # In production, this would update the matrix and retrain incrementally.
    # Here we acknowledge it for demo purposes.
    return jsonify({"status": "ok", "message": "Interaction recorded", "data": data})


if __name__ == "__main__":
    bootstrap()
    app.run(debug=False, host="0.0.0.0", port=5000)
