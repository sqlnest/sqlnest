// database.js — sql.js initialization and data loading

let db = null;
let SQL = null;

const SCHEMAS = {
  ecommerce: {
    customers: [
      { name: 'customer_id', type: 'INTEGER', pk: true },
      { name: 'first_name', type: 'TEXT' },
      { name: 'last_name', type: 'TEXT' },
      { name: 'email', type: 'TEXT' },
      { name: 'signup_date', type: 'TEXT' },
      { name: 'country', type: 'TEXT' },
      { name: 'segment', type: 'TEXT' }
    ],
    products: [
      { name: 'product_id', type: 'INTEGER', pk: true },
      { name: 'product_name', type: 'TEXT' },
      { name: 'category', type: 'TEXT' },
      { name: 'subcategory', type: 'TEXT' },
      { name: 'price', type: 'REAL' },
      { name: 'cost', type: 'REAL' },
      { name: 'supplier', type: 'TEXT' }
    ],
    orders: [
      { name: 'order_id', type: 'INTEGER', pk: true },
      { name: 'customer_id', type: 'INTEGER', fk: 'customers.customer_id' },
      { name: 'order_date', type: 'TEXT' },
      { name: 'status', type: 'TEXT' },
      { name: 'shipping_method', type: 'TEXT' },
      { name: 'total_amount', type: 'REAL' }
    ],
    order_items: [
      { name: 'item_id', type: 'INTEGER', pk: true },
      { name: 'order_id', type: 'INTEGER', fk: 'orders.order_id' },
      { name: 'product_id', type: 'INTEGER', fk: 'products.product_id' },
      { name: 'quantity', type: 'INTEGER' },
      { name: 'unit_price', type: 'REAL' },
      { name: 'discount_pct', type: 'REAL' }
    ],
    reviews: [
      { name: 'review_id', type: 'INTEGER', pk: true },
      { name: 'product_id', type: 'INTEGER', fk: 'products.product_id' },
      { name: 'customer_id', type: 'INTEGER', fk: 'customers.customer_id' },
      { name: 'rating', type: 'INTEGER' },
      { name: 'review_text', type: 'TEXT' },
      { name: 'review_date', type: 'TEXT' }
    ]
  }
};

async function initDatabase() {
  // Download the engine ourselves: if sql.js's own download fails, it hangs instead of reporting an error
  const engine = await fetch('https://cdnjs.cloudflare.com/ajax/libs/sql.js/1.10.3/sql-wasm.wasm');
  if (!engine.ok) throw new Error('Failed to load database engine');

  SQL = await initSqlJs({ wasmBinary: await engine.arrayBuffer() });
  db = new SQL.Database();
  await loadDataset('ecommerce');
  console.log('Database initialized');
  return db;
}

async function loadDataset(datasetName) {
  if (db) db.close();
  db = new SQL.Database();

  const response = await fetch(`data/${datasetName}.sql`);
  if (!response.ok) throw new Error(`Failed to load dataset: ${datasetName}`);
  const sql = await response.text();
  // One transaction: much faster than committing every INSERT separately
  db.run('BEGIN');
  db.run(sql);
  db.run('COMMIT');

  console.log(`Loaded dataset: ${datasetName}`);
  return db;
}

function getDb() { return db; }
function getSchema(datasetName) { return SCHEMAS[datasetName] || {}; }

window.DB = { initDatabase, loadDataset, getDb, getSchema, SCHEMAS };