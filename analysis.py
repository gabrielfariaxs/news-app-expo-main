import duckdb
import pandas as pd

DB_PATH = 'warehouse/ecommerce.db'

def run_analysis():
    conn = duckdb.connect(DB_PATH)
    
    print("--- 1. Faturamento total por mês ---")
    query1 = """
    SELECT 
        strftime('%Y-%m', order_date) as logic_month,
        SUM(total_item_value) as revenue
    FROM analytical_consolidated
    GROUP BY 1
    ORDER BY 1
    """
    print(conn.execute(query1).df())
    print("\n")

    print("--- 2. Faturamento por categoria ---")
    query2 = """
    SELECT 
        category,
        SUM(total_item_value) as revenue
    FROM analytical_consolidated
    GROUP BY 1
    ORDER BY revenue DESC
    """
    print(conn.execute(query2).df())
    print("\n")

    print("--- 3. Quantidade de pedidos por estado ---")
    query3 = """
    SELECT 
        state,
        COUNT(DISTINCT order_id) as order_count
    FROM analytical_consolidated
    GROUP BY 1
    ORDER BY order_count DESC
    """
    print(conn.execute(query3).df())
    print("\n")

    print("--- 4. Ticket médio por cliente ---")
    query4 = """
    WITH customer_revenue AS (
        SELECT 
            customer_id,
            SUM(total_item_value) as total_revenue
        FROM analytical_consolidated
        GROUP BY 1
    )
    SELECT AVG(total_revenue) as avg_ticket_per_customer
    FROM customer_revenue
    """
    print(conn.execute(query4).df())
    print("\n")

    print("--- 5. Top 10 produtos mais vendidos (em quantidade) ---")
    query5 = """
    SELECT 
        product_name,
        SUM(quantity) as total_quantity
    FROM analytical_consolidated
    GROUP BY 1
    ORDER BY total_quantity DESC
    LIMIT 10
    """
    print(conn.execute(query5).df())
    print("\n")

    conn.close()

if __name__ == "__main__":
    run_analysis()
