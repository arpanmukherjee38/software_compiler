from app.pipeline.stage5_healer import Stage5Healer

# Intentional out-of-order execution script: 
# 'orders' references 'users', but 'users' table hasn't been created yet!
broken_sql_payload = """
CREATE TABLE orders (
    order_id INTEGER PRIMARY KEY,
    user_id INTEGER,
    total_amount REAL,
    FOREIGN KEY(user_id) REFERENCES users(user_id)
);

CREATE TABLE users (
    user_id INTEGER PRIMARY KEY,
    username TEXT NOT NULL
);
"""

if __name__ == "__main__":
    healer = Stage5Healer()
    # Running the simulation engine
    result = healer.execute_in_memory_proof(broken_sql_payload)