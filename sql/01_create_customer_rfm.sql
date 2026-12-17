USE retail_analysis;

DROP TABLE IF EXISTS customer_rfm;

CREATE TABLE customer_rfm (
    customer_id INT PRIMARY KEY,
    customer_name VARCHAR(100),
    recency_days INT NOT NULL,
    frequency INT NOT NULL,
    monetary DECIMAL(12,2) NOT NULL,
    r_score INT NOT NULL,
    f_score INT NOT NULL,
    m_score INT NOT NULL,
    rfm_score INT NOT NULL,
    segmento VARCHAR(50) NOT NULL
);